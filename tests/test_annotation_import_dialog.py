import json
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from PIL import Image
from PyQt5 import QtCore, QtWidgets, QtTest


class AnnotationImportDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name); source = self.base / 'images'; source.mkdir()
        for name in ('a.png', 'b.png'): Image.new('RGB', (40, 30), 'red').save(source / name)
        from yolo_backprop.data_screening.workspace import Workspace
        self.session = Workspace(self.base / 'workspace').import_folder(source)
        self.external = self.base / 'labels'; self.external.mkdir()
        self.document = {'info': {'description': 'ISAT', 'width': 40, 'height': 30}, 'objects': []}
        for name in ('a.json', 'b.json', 'unmatched.json'):
            (self.external / name).write_text(json.dumps(self.document))
        self.existing = self.session.project_root / 'json/a.json'; self.existing.write_text('{"keep":true}')
        self.dialog = None

    def cleanup_dialog(self):
        if self.dialog.worker:
            self.dialog.worker.stop(); self.dialog.worker.wait(10000)
        self.app.processEvents(); self.dialog.close(); self.dialog.deleteLater()
        self.app.sendPostedEvents(None, QtCore.QEvent.DeferredDelete)

    def wait(self, predicate):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            self.app.processEvents()
            if predicate(): return
            time.sleep(.01)
        self.fail('dialog operation timed out')

    def open(self):
        from yolo_backprop.widgets.annotation_import_dialog import AnnotationImportDialog
        self.dialog = AnnotationImportDialog(self.session.project_root, self.external)
        self.addCleanup(self.cleanup_dialog); self.dialog.show()

    def test_preview_then_import_keeps_unchecked_conflicts_and_emits_after_worker_finishes(self):
        self.open(); d = self.dialog
        self.wait(lambda: d.plan is not None and d.worker is None)
        self.assertEqual(d.table.topLevelItemCount(), 3)
        self.assertFalse(d.replace_existing.isChecked())
        self.assertTrue(d.start_button.isEnabled())
        self.assertFalse(d.findChildren(QtWidgets.QProgressBar))
        completed = []
        d.imported.connect(lambda result: completed.append((result, d.worker)))
        QtTest.QTest.mouseClick(d.start_button, QtCore.Qt.LeftButton)
        self.wait(lambda: bool(completed))
        self.assertEqual(completed[0][0]['imported'], ['b.png'])
        self.assertIsNone(completed[0][1])
        self.assertEqual(self.existing.read_text(), '{"keep":true}')
        self.assertEqual(d.result(), QtWidgets.QDialog.Accepted)

    def test_checked_replacement_imports_both_matching_labels(self):
        self.open(); d = self.dialog
        self.wait(lambda: d.plan is not None and d.worker is None)
        d.replace_existing.setChecked(True)
        d.start_button.click()
        self.wait(lambda: d.result() == QtWidgets.QDialog.Accepted)
        self.assertEqual(json.loads(self.existing.read_text())['info']['name'], 'a.png')

    def test_stale_preview_error_keeps_dialog_open_and_allows_rescan(self):
        self.open(); d = self.dialog
        self.wait(lambda: d.plan is not None and d.worker is None)
        target = self.session.project_root / 'json/b.json'; target.write_text('{"new":true}')
        d.start_button.click(); self.wait(lambda: d.worker is None)
        self.assertTrue(d.isVisible()); self.assertIn('变化', d.status.text())
        self.assertEqual(target.read_text(), '{"new":true}')
        d.retry_button.click(); self.wait(lambda: d.plan is not None and d.worker is None)
        self.assertFalse(d.start_button.isEnabled())

    def test_cancel_waits_for_scan_thread_and_does_not_publish(self):
        from yolo_backprop.widgets import annotation_import_dialog as module
        entered = threading.Event()
        def slow_preview(*args, check_cancelled, **kwargs):
            entered.set()
            while True:
                check_cancelled(); time.sleep(.005)
        with patch.object(module, 'preview_import', slow_preview):
            self.open(); d = self.dialog
            self.wait(entered.is_set)
            d.reject()
            self.wait(lambda: d.worker is None and not d.isVisible())
        self.assertEqual(self.existing.read_text(), '{"keep":true}')
        self.assertFalse((self.session.project_root / 'json/b.json').exists())

    def test_external_worker_stop_closes_preview_without_a_result(self):
        from yolo_backprop.widgets import annotation_import_dialog as module
        entered = threading.Event(); errors = []
        def slow_preview(*args, check_cancelled, **kwargs):
            entered.set()
            while True:
                check_cancelled(); time.sleep(.005)
        with patch.object(module, 'preview_import', slow_preview), \
                patch('sys.excepthook', lambda *args: errors.append(args)):
            self.open(); d = self.dialog
            self.wait(entered.is_set)
            d.worker.stop()  # Main-window shutdown stops active workers directly.
            self.wait(lambda: d.worker is None)
        self.assertEqual(errors, [])
        self.assertFalse(d.isVisible())


if __name__ == '__main__': unittest.main()
