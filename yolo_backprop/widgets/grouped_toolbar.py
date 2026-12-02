"""Captioned icon groups that remain accessible in narrow annotation windows."""
from PyQt5 import QtCore, QtWidgets


class GroupedToolbar(QtWidgets.QScrollArea):
    def __init__(self, groups, parent=None):
        super().__init__(parent)
        self.setObjectName("AnnotationToolbarGroups")
        self.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.setMinimumWidth(0)
        self.viewport().setAutoFillBackground(False)
        self.groups = []
        self._buttons = {}
        content = QtWidgets.QWidget()
        content.setObjectName("AnnotationToolbarContent")
        row = QtWidgets.QHBoxLayout(content)
        row.setContentsMargins(2, 2, 2, 2)
        row.setSpacing(8)
        row.setSizeConstraint(QtWidgets.QLayout.SetMinimumSize)
        for title, actions, extra_widgets in groups:
            if self.groups:
                separator = QtWidgets.QFrame(content)
                separator.setProperty("glassRole", "toolbarSeparator")
                separator.setFixedWidth(1)
                row.addWidget(separator)
            section = QtWidgets.QWidget(content)
            section.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
            column = QtWidgets.QVBoxLayout(section)
            column.setContentsMargins(2, 0, 2, 0)
            column.setSpacing(2)
            caption = QtWidgets.QLabel(title, section)
            caption.setProperty("glassRole", "muted")
            caption.setAlignment(QtCore.Qt.AlignCenter)
            column.addWidget(caption)
            buttons = QtWidgets.QWidget(section)
            icons = QtWidgets.QHBoxLayout(buttons)
            icons.setContentsMargins(0, 0, 0, 0)
            icons.setSpacing(1)
            for action in actions:
                button = QtWidgets.QToolButton(buttons)
                button.setDefaultAction(action)
                button.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
                button.setIconSize(QtCore.QSize(24, 24))
                button.setFixedSize(32, 32)
                button.setFocusPolicy(QtCore.Qt.StrongFocus)
                icons.addWidget(button)
                self._buttons[action] = button
            for widget in extra_widgets:
                icons.addWidget(widget)
            column.addWidget(buttons)
            row.addWidget(section)
            self.groups.append((caption, title, actions))
        row.addStretch(1)
        self.setWidget(content)
        content.setAutoFillBackground(False)
        self.horizontalScrollBar().setSingleStep(32)
        self.horizontalScrollBar().rangeChanged.connect(self._update_height)
        self._update_height()

    def button_for_action(self, action):
        return self._buttons[action]

    def retranslate(self):
        for caption, title, _ in self.groups:
            caption.setText(QtCore.QCoreApplication.translate("MainWindow", title))
        self._update_height()

    def _update_height(self, *_):
        height = self.widget().sizeHint().height()
        bar = self.horizontalScrollBar()
        if bar.maximum() > bar.minimum():
            height += bar.sizeHint().height()
        self.setFixedHeight(height)

    def showEvent(self, event):
        super().showEvent(event)
        self._update_height()

    def wheelEvent(self, event):
        bar = self.horizontalScrollBar()
        if bar.maximum() == bar.minimum():
            event.ignore()
            return
        delta = event.pixelDelta().x() or event.pixelDelta().y()
        if not delta:
            delta = (event.angleDelta().x() or event.angleDelta().y()) / 120 * bar.singleStep() * 3
        bar.setValue(bar.value() - round(delta))
        event.accept()
