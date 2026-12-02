import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from pathlib import Path
import unittest
from PyQt5 import QtCore, QtTest, QtWidgets


class AnnotationToolbarTests(unittest.TestCase):
    def setUp(self):
        from tests.model_development.test_integration import IntegrationTests
        IntegrationTests.setUpClass()
        self.fixture = IntegrationTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.window = self.fixture.window
        self.app = self.fixture.app

    def toolbar(self):
        self.assertTrue(hasattr(self.window, 'toolbar_groups'),
                        'annotation commands need a grouped toolbar')
        return self.window.toolbar_groups

    def test_menu_tools_remain_clickable_after_scrolling_in_a_narrow_window(self):
        w = self.window
        toolbar = self.toolbar()
        w.resize(900, 760)
        self.app.processEvents()
        self.assertFalse(w.menubar.isVisible())
        self.assertGreater(toolbar.horizontalScrollBar().maximum(), 0)
        for action, dialog in ((w.actionConverter, w.Converter_dialog),
                               (w.actionVideo_to_frames, w.video2frames_dialog),
                               (w.actionProcess_EXIF_tag, w.process_exif_dialog)):
            button = toolbar.button_for_action(action)
            toolbar.ensureWidgetVisible(button)
            self.app.processEvents()
            center = button.mapTo(toolbar.viewport(), button.rect().center())
            self.assertTrue(toolbar.viewport().rect().contains(center))
            QtTest.QTest.mouseClick(button, QtCore.Qt.LeftButton)
            self.app.processEvents()
            self.assertTrue(dialog.isVisible())
            dialog.close()

    def test_captions_stay_above_icons_when_language_changes(self):
        w = self.window
        toolbar = self.toolbar()
        for language in ('en', 'zh'):
            w.translate(language)
            self.app.processEvents()
            for label, title, actions in toolbar.groups:
                self.assertEqual(label.text(), QtCore.QCoreApplication.translate('MainWindow', title))
                button = toolbar.button_for_action(actions[0])
                self.assertLess(label.geometry().bottom(), button.parentWidget().geometry().top())
                self.assertTrue(button.toolTip())

    def test_annotation_shortcuts_work_without_the_old_menu_and_stay_isolated(self):
        from yolo_backprop.configs import STATUSMode
        w = self.window
        self.toolbar()
        w.image_root = str(Path(__file__).parent / 'fixtures')
        w.label_root = self.fixture.temp.name
        w.files_list = ['sample.png']
        w.show_image(0)
        w.activateWindow()
        w.view.setFocus()
        self.app.processEvents()
        QtTest.QTest.keyClick(w.view, QtCore.Qt.Key_C)
        self.assertEqual(w.scene.mode, STATUSMode.CREATE)
        QtTest.QTest.keyClick(w.view, QtCore.Qt.Key_Escape)
        self.assertEqual(w.scene.mode, STATUSMode.VIEW)
        w.model_development.show_screening()
        self.assertTrue(w.actionPolygon.shortcut().isEmpty())
        w.model_development.show_annotation()
        w.view.setFocus()
        self.app.processEvents()
        QtTest.QTest.keyClick(w.view, QtCore.Qt.Key_C)
        self.assertEqual(w.scene.mode, STATUSMode.CREATE)
        QtTest.QTest.keyClick(w.view, QtCore.Qt.Key_Escape)

    def test_exit_toolbar_button_preserves_unsaved_cancel(self):
        w = self.window
        toolbar = self.toolbar()
        w.saved = False
        prompts = []

        def cancel():
            box = self.app.activeModalWidget()
            if isinstance(box, QtWidgets.QMessageBox):
                prompts.append(box.windowTitle())
                box.button(QtWidgets.QMessageBox.Cancel).click()

        button = toolbar.button_for_action(w.actionExit)
        toolbar.ensureWidgetVisible(button)
        QtCore.QTimer.singleShot(20, cancel)
        QtTest.QTest.mouseClick(button, QtCore.Qt.LeftButton)
        self.assertEqual(prompts, ['未保存的标注'])
        self.assertTrue(w.isVisible())
        self.assertFalse(w.saved)
