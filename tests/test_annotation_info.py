import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import json
import unittest
from pathlib import Path
from PyQt5 import QtCore


class AnnotationInfoTests(unittest.TestCase):
    def setUp(self):
        from tests.model_development.test_integration import IntegrationTests
        IntegrationTests.setUpClass()
        self.fixture = IntegrationTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.window = self.fixture.window
        self.window.image_root = str(Path(__file__).parent / 'fixtures')
        self.window.label_root = self.fixture.temp.name
        self.window.files_list = ['sample.png']
        self.window.show_image(0)

    def test_refresh_shows_actual_filename_and_dimensions_without_dirtying_annotations(self):
        w = self.window
        w.current_label.note = '从标注载入的备注'
        w.current_label.img_name = '标注中已过时的图片名.png'
        w.info_dock_widget.update_widget()
        self.assertTrue(w.saved, 'loading metadata must not mark annotations modified')
        self.assertEqual(w.info_dock_widget.summary_label.text(), 'sample.png · 512 × 384')
        w.files_list = []
        w.show_image(0)
        self.assertEqual(w.info_dock_widget.summary_label.text(), '')
        self.assertFalse(w.info_dock_widget.isVisible())
        self.assertTrue(w.saved)

    def test_existing_annotation_metadata_survives_display_changes_and_saving(self):
        w = self.window
        c = self.fixture.controller()
        note = '标注文件中已有的备注'
        w.current_label.note = note
        w.set_saved_state(False)
        w.cfg['software']['language'] = 'en'
        w.info_dock_widget.retranslateUi(w.info_dock_widget)
        c.show_screening()
        c.show_annotation()
        self.assertNotIn(note, w.info_dock_widget.summary_label.text())
        self.assertFalse(w.saved)
        w.save()
        self.assertTrue(w.saved)
        data = json.loads((Path(self.fixture.temp.name) / 'sample.json').read_text())
        self.assertEqual(data['info']['note'], note)

    def test_status_messages_do_not_hide_image_information(self):
        w = self.window
        info = w.info_dock_widget
        summary = info.summary_label.text()
        w.statusbar.showMessage('标注已导入', 4000)
        self.fixture.app.processEvents()
        self.assertTrue(info.isVisible(), 'status messages must not hide the canvas overlay')
        w.statusbar.clearMessage()
        self.fixture.app.processEvents()
        self.assertTrue(info.isVisible())
        self.assertEqual(info.summary_label.text(), summary)
        self.assertTrue(w.saved)

    def test_overlay_stays_in_the_canvas_corner_when_zooming_and_resizing(self):
        w = self.window
        info = w.info_dock_widget
        viewport = w.view.viewport()
        self.assertTrue(w.view.isAncestorOf(info))
        self.fixture.app.processEvents()
        corner = viewport.mapFromGlobal(info.mapToGlobal(info.rect().topRight()))
        inset = viewport.rect().topRight() - corner
        self.assertGreater(inset.x(), 0)
        self.assertLess(inset.x(), 24)
        self.assertGreater(-inset.y(), 0)
        self.assertLess(-inset.y(), 24)
        for resize in ((1280, 900), (980, 720)):
            w.resize(*resize)
            w.view.zoom_in()
            w.view.horizontal_scroll(-120)
            self.fixture.app.processEvents()
            position = viewport.mapFromGlobal(info.mapToGlobal(QtCore.QPoint()))
            overlay_bounds = QtCore.QRect(position, info.size())
            self.assertEqual(viewport.rect().topRight() - overlay_bounds.topRight(), inset)
            self.assertTrue(viewport.rect().contains(overlay_bounds))
            self.assertIs(w.view.childAt(info.geometry().center()), viewport,
                          'the information overlay must not block drawing on the canvas')
            bounds = QtCore.QRect(viewport.geometry())
            info.hide()
            self.fixture.app.processEvents()
            self.assertEqual(viewport.geometry(), bounds, 'overlay must not reserve canvas space')
            info.show()

    def test_long_filename_fits_small_canvas_and_keeps_dimensions_visible(self):
        import shutil
        w = self.window
        filename = '很长的图片名称用于检查缩小窗口时的文字显示' * 3 + '.png'
        shutil.copyfile(Path(w.image_root) / 'sample.png', Path(self.fixture.temp.name) / filename)
        w.image_root = self.fixture.temp.name
        w.files_list = [filename]
        w.resize(980, 720)
        w.show_image(0)
        self.fixture.app.processEvents()
        info = w.info_dock_widget
        self.assertIn('…', info.summary_label.text())
        self.assertTrue(info.summary_label.text().endswith('512 × 384'))
        self.assertGreaterEqual(info.summary_label.width(),
                                info.summary_label.fontMetrics().horizontalAdvance(info.summary_label.text()))
