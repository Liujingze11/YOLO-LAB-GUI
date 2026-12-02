"""Render training layouts with isolated settings; no training jobs are started."""
from pathlib import Path
from PyQt5 import QtTest
from tests.model_development.test_integration import IntegrationTests

output = Path(__file__).parent
IntegrationTests.setUpClass()
fixture = IntegrationTests()
fixture.setUp()
try:
    window, app = fixture.window, fixture.app
    controller = fixture.controller()
    controller.show_development()
    widget = controller.widget
    train = widget.train_tab

    def capture(name):
        for _ in range(6):
            app.processEvents()
        assert window.grab().save(str(output / (name + '.png')))

    window.resize(1440, 1000)
    capture('02-large')
    window.resize(1100, 760)
    capture('03-small')
    widget.set_dark_mode(True)
    capture('04-dark')
    widget.set_dark_mode(False)
    window.resize(980, 720)
    widget._language.setCurrentIndex(widget._language.findData('en'))
    capture('05-english-small')
    widget._language.setCurrentIndex(0)
    train.augmentation_card.set_expanded(True)
    train._adv_toggle.setChecked(True)
    train._output_toggle.setChecked(True)
    QtTest.QTest.qWait(200)
    train.config_scroll.ensureWidgetVisible(train.aug_fliplr)
    capture('06-expanded')
    train.tr_log.append('界面验证示例：训练日志在此显示（未启动训练）。')
    train.monitor_tabs.setCurrentIndex(1)
    capture('07-log')
finally:
    fixture.doCleanups()
