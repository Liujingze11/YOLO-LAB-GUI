"""Inline image counts, cancellation and a short completion acknowledgement."""
from PyQt5 import QtCore, QtGui, QtWidgets


class TaskIndicator(QtWidgets.QAbstractButton):
    active_changed = QtCore.pyqtSignal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(36, 24)
        self.setAccessibleName('取消任务')
        self.setFocusPolicy(QtCore.Qt.TabFocus)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self._phase = 'idle'
        self._current = self._total = 0
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._advance)
        self.hide()

    def set_busy(self, busy, completed=False):
        self.timer.stop()
        if busy:
            self._phase = 'loading'
            self._current = self._total = 0
            self.setText('图片 (…)')
            self.setFixedWidth(self.fontMetrics().horizontalAdvance('图片 (100%)') + 2)
            self.setEnabled(True)
            self.setFocusPolicy(QtCore.Qt.TabFocus)
            self.setAccessibleName('取消任务')
            self.show()
            self.active_changed.emit(True)
        elif completed:
            self._phase = 'final' if self._total else 'complete'
            self.setText(f'图片 ({self._total}/{self._total})' if self._total else '图片 (100%)')
            self.setEnabled(False)
            self.setFocusPolicy(QtCore.Qt.NoFocus)
            self.setAccessibleName('加载完成')
            self.show()
            self.active_changed.emit(True)
            self.timer.start(180 if self._total else 800)
        else:
            self._reset()
        self.update()

    def set_progress(self, current, total):
        if self._phase != 'loading' or total <= 0: return
        self._total = total
        self._current = min(total, max(self._current, current))
        width = max(self.fontMetrics().horizontalAdvance(f'图片 ({total}/{total})'),
                    self.fontMetrics().horizontalAdvance('图片 (100%)')) + 2
        self.setFixedWidth(width)
        self.setText(f'图片 ({self._current}/{total})')
        self.update()

    def _advance(self):
        if self._phase == 'final':
            self._phase = 'complete'
            self.setText('图片 (100%)')
            self.update()
            self.timer.start(800)
        elif self._phase == 'complete':
            self._reset()

    def _reset(self):
        self.timer.stop()
        self._phase = 'idle'
        self.setText('')
        self.setEnabled(False)
        self.setFocusPolicy(QtCore.Qt.NoFocus)
        self.hide()
        self.active_changed.emit(False)

    def enterEvent(self, event):
        super().enterEvent(event)
        self.update()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.update()

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        cancel = self.isEnabled() and (self.underMouse() or self.hasFocus())
        painter.setPen(self.palette().color(QtGui.QPalette.Active, QtGui.QPalette.WindowText))
        painter.setFont(self.font())
        painter.drawText(self.rect(), QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter,
                         '图片 (×)' if cancel else self.text())
