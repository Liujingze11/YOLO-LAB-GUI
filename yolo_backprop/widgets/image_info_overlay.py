"""Display-only image details shared by annotation and screening canvases."""
from PyQt5 import QtCore, QtWidgets


class ImageInfoOverlay(QtWidgets.QWidget):
    positioned = QtCore.pyqtSignal()

    def __init__(self):
        super().__init__()
        self._view = None
        self._summary = ''
        self.setObjectName('ImageInfoOverlay')
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
        self.setSizePolicy(QtWidgets.QSizePolicy.Maximum, QtWidgets.QSizePolicy.Fixed)
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.summary_label = QtWidgets.QLabel()
        self.summary_label.setTextFormat(QtCore.Qt.PlainText)
        self.summary_label.setProperty('glassRole', 'muted')
        self.summary_label.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self.summary_label.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        layout.addWidget(self.summary_label)
        self.hide()

    def attach_to_view(self, view):
        # Viewport children scroll with the image; keep the overlay on the view.
        self._view = view
        self.setParent(view)
        view.viewport().installEventFilter(self)
        self._position_overlay()

    def eventFilter(self, watched, event):
        if event.type() in (QtCore.QEvent.Resize, QtCore.QEvent.Move, QtCore.QEvent.Show):
            self._position_overlay()
        return super().eventFilter(watched, event)

    def _position_overlay(self):
        if self._view is None:
            return
        area = self._view.viewport().geometry().adjusted(12, 12, -12, -12)
        metrics = self.summary_label.fontMetrics()
        # Allow for fractional glyph widths rounded down by QFontMetrics.
        width = min(metrics.horizontalAdvance(self._summary) + 1, max(0, area.width()))
        self.summary_label.setText(metrics.elidedText(self._summary, QtCore.Qt.ElideMiddle, width))
        self.resize(width, metrics.height())
        self.move(area.right() - self.width() + 1, area.top())
        self.raise_()
        self.positioned.emit()

    def set_image_info(self, filename='', width=0, height=0):
        self._summary = f'{filename} · {width} × {height}' if filename else ''
        self.summary_label.setText(self._summary)
        self.summary_label.setAccessibleName(self._summary)
        self._position_overlay()
        self.setVisible(bool(filename))
