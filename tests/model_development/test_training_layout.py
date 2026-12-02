"""Regression coverage for the visible training workspace at desktop sizes."""
from PyQt5 import QtCore, QtWidgets, QtTest
import unittest


class TrainingLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from tests.model_development.test_integration import IntegrationTests
        cls.fixture_class = IntegrationTests
        IntegrationTests.setUpClass()

    def setUp(self):
        self.fixture = self.fixture_class()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.app = self.fixture.app
        self.window = self.fixture.window
        self.controller = self.fixture.controller()
        self.controller.show_development()
        self.widget = self.controller.widget
        self.addCleanup(self.widget._language.setCurrentIndex, 0)
        self.train = self.widget.train_tab

    def settle(self):
        for _ in range(5):
            self.app.processEvents()

    def assert_in_window(self, widget):
        self.assertTrue(widget.isVisible())
        bounds = QtCore.QRect(widget.mapTo(self.train, QtCore.QPoint()), widget.size())
        self.assertTrue(self.train.rect().contains(bounds), str(bounds))
        self.assertFalse(widget.visibleRegion().isEmpty())

    def test_monitor_and_actions_fit_small_window_and_translations(self):
        for language in ('zh', 'en', 'fr', 'es'):
            self.widget._language.setCurrentIndex(self.widget._language.findData(language))
            for size in ((1100, 760), (980, 720), (1440, 1000)):
                with self.subTest(language=language, size=size):
                    self.window.resize(*size)
                    self.settle()
                    self.assertEqual((self.window.width(), self.window.height()), size)
                    for control in (self.train._train_chart._canvas, self.train.btn_start,
                                    self.train.btn_stop, self.train.cb_presets,
                                    self.train.tr_progress):
                        self.assert_in_window(control)
        self.widget._language.setCurrentIndex(0)

    def test_long_paths_and_expanded_fields_use_one_configuration_scroll(self):
        self.window.resize(980, 720)
        self.train.tr_data_yaml.setCurrentText('/中文 数据/' + 'very-long-directory/' * 25 + 'data.yaml')
        self.train.augmentation_card.set_expanded(True)
        self.train._adv_toggle.setChecked(True)
        self.train._output_toggle.setChecked(True)
        QtTest.QTest.qWait(200)
        self.train.aug_hsv_h.setValue(.023)
        self.settle()
        scrolls = self.train.findChildren(QtWidgets.QScrollArea)
        self.assertEqual(len(scrolls), 1, 'forms have one scroll region, not nested scrollbars')
        scroll = scrolls[0]
        for language in ('zh', 'en', 'fr', 'es'):
            self.widget._language.setCurrentIndex(self.widget._language.findData(language))
            self.settle()
            self.assertEqual(scroll.horizontalScrollBar().maximum(), 0, language)
        scroll.ensureWidgetVisible(self.train.aug_fliplr)
        self.settle()
        self.assertFalse(self.train.aug_fliplr.visibleRegion().isEmpty())
        self.assert_in_window(self.train._train_chart._canvas)
        self.controller.show_annotation()
        self.controller.show_development()
        self.train.reset_splitter()
        self.assertAlmostEqual(self.train.aug_hsv_h.value(), .023)

    def test_monitor_tabs_preserve_live_metrics_and_log(self):
        self.train._on_train_metrics({'epoch': 1, 'total_epochs': 10, 'box_loss': .8})
        self.train.tr_log.append('Epoch 1/10: fixture output')
        self.train.monitor_tabs.setCurrentIndex(1)
        self.settle()
        self.assert_in_window(self.train.tr_log.viewport())
        self.assertIn('fixture output', self.train.tr_log.toPlainText())
        self.train.monitor_tabs.setCurrentIndex(0)
        self.settle()
        self.assertEqual(list(self.train._train_chart._data['box_loss']), [(1, .8)])
        self.assertIn('Epoch 1/10', self.train.tr_progress.format())

    def test_theme_switch_does_not_duplicate_curves_or_lose_metrics(self):
        chart = self.train._train_chart
        chart.append_metrics(epoch=1, box_loss=.8, mAP50=.4)
        for dark in (True, False, True):
            self.widget.set_dark_mode(dark)
            self.assertEqual(len(chart._ax_loss.lines), 4)
            self.assertEqual(len(chart._ax_map.lines), 2)
            self.assertEqual(list(chart._lines['box_loss'].get_ydata()), [.8])
            self.assertEqual(list(chart._lines['mAP50'].get_ydata()), [.4])

    def test_workspace_and_shortcuts_use_model_training_name(self):
        self.assertEqual(self.controller.development_action.text(), '模型训练')
        self.assertEqual(self.controller.frame.title.text(), '模型训练')
        dialog = self.controller.create_shortcut_dialog('development')
        self.addCleanup(dialog.close)
        self.assertEqual(dialog.tabs.tabText(2), '模型训练')
        self.window.cfg['software']['language'] = 'en'
        self.controller.retranslate()
        self.assertEqual(self.controller.development_action.text(), 'Model training')
