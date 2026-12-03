"""Inspect compact parameter rows using temporary settings and no training jobs."""
from pathlib import Path
from PyQt5 import QtCore, QtWidgets, QtTest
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
    card = train.tr_epochs.parentWidget().parentWidget()

    def settle():
        for _ in range(8):
            app.processEvents()

    def align_top(target):
        settle()
        y = target.mapTo(train.config_scroll.widget(), QtCore.QPoint()).y()
        train.config_scroll.verticalScrollBar().setValue(max(0, y - 4))
        settle()

    def capture(name):
        settle()
        assert train.config_scroll.horizontalScrollBar().maximum() == 0
        assert window.grab().save(str(output / (name + '.png')))

    window.resize(1100, 760)
    align_top(card)
    capture('01-basic')
    assert card.grab().save(str(output / '02-parameter-card.png'))
    widget.set_dark_mode(True)
    capture('03-dark')
    widget.set_dark_mode(False)
    train._adv_toggle.setChecked(True)
    QtTest.QTest.qWait(200)
    align_top(train._adv_content)
    capture('04-advanced')
    window.resize(980, 720)
    widget._language.setCurrentIndex(widget._language.findData('fr'))
    align_top(train._adv_content)
    capture('05-small-french')
    widget._language.setCurrentIndex(0)
    # Existing spin controls must still accept edits and preserve config values.
    train.tr_epochs.setValue(175)
    train.adv_lr0.setValue(.0012)
    config = train._build_config_from_train_ui()
    assert config.epochs == 175
    assert abs(config.lr0 - .0012) < .00001
    print('Captured light/dark, basic/advanced and small translated rows; config values preserved.')
finally:
    fixture.doCleanups()
