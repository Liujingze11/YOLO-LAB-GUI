import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from pathlib import Path
import unittest
from unittest.mock import patch

from PIL import Image
from PyQt5 import QtCore, QtWidgets


class PreviewInfoTests(unittest.TestCase):
    def setUp(self):
        from tests.data_screening.test_widget import ScreeningWidgetTests
        ScreeningWidgetTests.setUpClass()
        self.fixture = ScreeningWidgetTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.page = self.fixture.page
        from yolo_backprop.ui_theme import widget_stylesheet
        self.page.setStyleSheet(widget_stylesheet(False))
        self.fixture.load()

    def info(self, view):
        self.assertTrue(hasattr(view, 'image_info'), 'image details belong inside each preview')
        return view.image_info

    def test_preview_names_follow_rename_swap_and_clear(self):
        page = self.page
        page.compare_with(str(self.fixture.root / 'b.png'))
        self.fixture.wait(lambda: not page.active_workers())
        left, right = self.info(page.preview), self.info(page.comparison_preview)
        self.assertEqual(left.summary_label.text(), 'a.png · 320 × 240')
        self.assertEqual(right.summary_label.text(), 'b.png · 320 × 240')
        with patch.object(QtWidgets.QInputDialog, 'getText', return_value=('新名字', True)):
            page._rename_selected()
        self.assertEqual(left.summary_label.text(), '新名字.png · 320 × 240')
        page._swap_previews(page.preview)
        self.fixture.wait(lambda: not page.active_workers())
        self.assertEqual(left.summary_label.text(), 'b.png · 320 × 240')
        self.assertEqual(right.summary_label.text(), '新名字.png · 320 × 240')
        page.preview.clear_image()
        self.assertFalse(left.isVisible())
        self.assertEqual(left.summary_label.text(), '')

    def test_comparison_overlays_fit_and_do_not_block_image_or_fit_control(self):
        page = self.page
        page.resize(980, 720)
        page.compare_with(str(self.fixture.root / 'b.png'))
        self.fixture.wait(lambda: not page.active_workers())
        for view in (page.preview, page.comparison_preview):
            info = self.info(view)
            viewport = view.viewport()
            for factor in (1, 3):
                view.scale(factor, factor)
                view.horizontalScrollBar().setValue(20)
                self.fixture.app.processEvents()
                origin = viewport.mapFromGlobal(info.mapToGlobal(QtCore.QPoint()))
                bounds = QtCore.QRect(origin, info.size())
                self.assertTrue(viewport.rect().contains(bounds))
                self.assertEqual(viewport.rect().right() - bounds.right(), 12)
                self.assertEqual(bounds.top(), 12)
                self.assertFalse(info.geometry().intersects(view.fit_button.geometry()))
                self.assertIs(view.childAt(info.geometry().center()), viewport)
            view.fit_button.click()
            self.assertTrue(view._fit)

    def test_scaled_external_preview_preserves_original_dimensions_when_restored(self):
        external = Path(self.fixture.temp.name) / 'external.png'
        Image.new('RGB', (4096, 3072), 'green').save(external)
        page = self.page
        page.compare_with(str(external))
        self.fixture.wait(lambda: not page.active_workers())
        view = page.comparison_preview
        info = self.info(view)
        self.assertLessEqual(view.sceneRect().width(), 2048)
        self.assertEqual(info.summary_label.text(), 'external.png · 4096 × 3072')
        page.preview.restore_view_state(view.view_state())
        self.assertEqual(self.info(page.preview).summary_label.text(), 'external.png · 4096 × 3072')
