"""The single import picker selects a folder or image files using real Qt events."""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from pathlib import Path
import tempfile
import time
import unittest

from PIL import Image
from PyQt5 import QtCore, QtTest, QtWidgets


class ImportDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        from yolo_backprop.data_screening.dialogs import ImportDialog
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.folder = self.root / '照片'; self.folder.mkdir()
        for name in ('a.png', 'b.png', 'unselected.png'):
            Image.new('RGB', (20, 20), 'red').save(self.root / name)
        self.dialog = ImportDialog()
        self.dialog.setDirectory(str(self.root))
        self.dialog.setViewMode(QtWidgets.QFileDialog.Detail)
        self.dialog.resize(760, 500); self.dialog.show()
        self.addCleanup(self.dialog.deleteLater); self.addCleanup(self.dialog.close)
        self.tree = self.dialog.findChild(QtWidgets.QTreeView)
        self.wait(lambda: self.tree.model().rowCount(self.tree.rootIndex()) >= 4)

    def wait(self, predicate):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            self.app.processEvents()
            if predicate(): return
            QtTest.QTest.qWait(10)
        self.assertTrue(predicate())

    def click_path(self, path, modifier=QtCore.Qt.NoModifier, double=False):
        self.wait(lambda: self.tree.visualRect(self.tree.model().index(str(path))).isValid())
        index = self.tree.model().index(str(path))
        rect = self.tree.visualRect(index)
        self.assertTrue(rect.isValid())
        click = QtTest.QTest.mouseDClick if double else QtTest.QTest.mouseClick
        click(self.tree.viewport(), QtCore.Qt.LeftButton, modifier, rect.center())
        self.app.processEvents()

    def test_selected_folder_is_accepted_by_the_import_button(self):
        self.click_path(self.folder)
        button = self.dialog.findChild(QtWidgets.QDialogButtonBox).button(QtWidgets.QDialogButtonBox.Open)
        self.assertTrue(button.isEnabled())
        QtTest.QTest.mouseClick(button, QtCore.Qt.LeftButton)
        self.assertEqual(self.dialog.result(), QtWidgets.QDialog.Accepted)
        self.assertEqual(self.dialog.selectedFiles(), [str(self.folder)])

    def test_double_clicking_a_folder_navigates_without_importing(self):
        self.click_path(self.folder)
        self.click_path(self.folder, double=True)
        self.wait(lambda: self.dialog.directory().absolutePath() == str(self.folder))
        self.assertTrue(self.dialog.isVisible())
        self.assertEqual(self.dialog.result(), QtWidgets.QDialog.Rejected)

    def test_multiple_images_are_accepted_without_their_neighbour(self):
        self.click_path(self.root / 'a.png')
        self.click_path(self.root / 'b.png', QtCore.Qt.ControlModifier)
        button = self.dialog.findChild(QtWidgets.QDialogButtonBox).button(QtWidgets.QDialogButtonBox.Open)
        QtTest.QTest.mouseClick(button, QtCore.Qt.LeftButton)
        self.assertEqual(self.dialog.result(), QtWidgets.QDialog.Accepted)
        self.assertEqual(set(self.dialog.selectedFiles()), {str(self.root / 'a.png'), str(self.root / 'b.png')})
