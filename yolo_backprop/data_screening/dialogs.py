"""Qt dialogs for choosing import sources and restoring screening trash."""
from pathlib import Path
from PyQt5 import QtCore, QtWidgets

from .session import IMAGE_SUFFIXES


class ImportDialog(QtWidgets.QFileDialog):
    """One file browser accepting either image files or one selected folder."""
    def __init__(self, parent=None):
        super().__init__(parent, '导入图片或文件夹')
        self.setOption(self.DontUseNativeDialog)
        self.setFileMode(self.ExistingFiles)
        self.setAcceptMode(self.AcceptOpen)
        self.setNameFilter('图片 (' + ' '.join('*' + suffix for suffix in sorted(IMAGE_SUFFIXES)) + ')')
        self.setLabelText(self.Accept, '导入')

    def accept(self):
        paths = self.selectedFiles()
        if len(paths) == 1 and Path(paths[0]).is_dir():
            QtWidgets.QDialog.accept(self)
        else:
            super().accept()

    @classmethod
    def get_sources(cls, parent=None):
        dialog = cls(parent)
        try:
            return dialog.selectedFiles() if dialog.exec_() == QtWidgets.QDialog.Accepted else []
        finally:
            dialog.deleteLater()


class TrashDialog(QtWidgets.QDialog):
    def __init__(self, session, restore, parent=None):
        super().__init__(parent)
        self.session, self.restore = session, restore
        self.setWindowTitle('回收站 · 仅项目副本'); self.resize(540, 400)
        layout = QtWidgets.QVBoxLayout(self)
        label = QtWidgets.QLabel('选中后可恢复。保存成功后会询问是否永久清理这些副本。')
        label.setWordWrap(True); layout.addWidget(label)
        self.list = QtWidgets.QListWidget(); self.list.setSelectionMode(self.list.ExtendedSelection)
        for asset in session.trash:
            row = QtWidgets.QListWidgetItem(asset.name)
            row.setData(QtCore.Qt.UserRole, asset); self.list.addItem(row)
        layout.addWidget(self.list, 1)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close)
        restore_button = buttons.addButton('恢复选中图片', buttons.ActionRole)
        restore_button.clicked.connect(self.restore_selected)
        buttons.rejected.connect(self.reject); layout.addWidget(buttons)

    def restore_selected(self):
        items = [row.data(QtCore.Qt.UserRole) for row in self.list.selectedItems()]
        if items: self.restore(items); self.accept()
