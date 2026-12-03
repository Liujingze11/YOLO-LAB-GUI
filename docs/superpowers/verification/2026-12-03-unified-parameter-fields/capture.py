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
    card = train.hyperparameters_card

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
        check_fields()
        assert window.grab().save(str(output / (name + '.png')))

    def check_fields():
        assert train.config_scroll.horizontalScrollBar().maximum() == 0
        controls = [train.tr_epochs, train.tr_imgsz, train.tr_batch,
                    train.tr_device]
        if train._adv_toggle.isChecked():
            controls += [train.adv_lr0, train.adv_lrf, train.adv_momentum,
                         train.adv_weight_decay, train.adv_optimizer,
                         train.adv_close_mosaic, train.adv_multi_scale,
                         train.adv_dropout, train.adv_label_smoothing,
                         train.adv_warmup_epochs, train.adv_warmup_momentum]
        fields = [control.parentWidget() for control in controls]
        if train._adv_toggle.isChecked():
            fields.append(train.adv_cos_lr)
        rectangles = [QtCore.QRect(field.mapTo(card, QtCore.QPoint()), field.size())
                      for field in fields]
        for index, rectangle in enumerate(rectangles):
            assert card.rect().contains(rectangle), (index, rectangle, card.rect())
            for other in rectangles[index + 1:]:
                assert not rectangle.intersects(other), (rectangle, other)

    window.resize(1100, 760)
    align_top(card)
    capture('01-basic')
    print('Basic card:', card.size(), '; four parameters in two aligned rows.')
    assert card.grab().save(str(output / '02-parameter-card.png'))
    assert train.training_mode_card.grab().save(str(output / '07-training-mode.png'))
    inner = train.config_scroll.widget()
    bottom = train.training_mode_card.geometry().bottom() + 1
    region = QtCore.QRect(card.x(), card.y(), card.width(), bottom - card.y())
    assert inner.grab(region).save(str(output / '10-parameter-and-mode.png'))
    widget.set_dark_mode(True)
    capture('03-dark')
    widget.set_dark_mode(False)
    train._adv_toggle.setChecked(True)
    QtTest.QTest.qWait(200)
    align_top(train._adv_content)
    capture('04-advanced')
    assert card.grab().save(str(output / '06-expanded-card.png'))
    window.resize(980, 720)
    widget._language.setCurrentIndex(widget._language.findData('fr'))
    align_top(train._adv_content)
    capture('05-small-french')
    for language in ('zh', 'en', 'fr', 'es'):
        widget._language.setCurrentIndex(widget._language.findData(language))
        for size in ((980, 720), (1100, 760), (1440, 1000)):
            window.resize(*size)
            settle()
            check_fields()
            print(language, size, ': inline fields fit, without overlaps or horizontal scrolling.')
    widget._language.setCurrentIndex(0)
    train.augmentation_card.set_expanded(True)
    window.resize(1100, 760)
    align_top(train.augmentation_card)
    capture('08-augmentation')
    assert train.augmentation_card.grab().save(str(output / '09-augmentation-card.png'))
    controls = [train.tr_epochs, train.tr_imgsz, train.tr_batch,
                train.tr_device, train.tr_exp, train.adv_optimizer]
    controls += [value for name, value in vars(train).items()
                 if name.startswith(('adv_', 'aug_'))
                 and isinstance(value, QtWidgets.QDoubleSpinBox)]
    for control in controls:
        assert control.size() == QtCore.QSize(112, 36), (control, control.size())
        if not isinstance(control, QtWidgets.QComboBox):
            assert control.alignment() == QtCore.Qt.AlignCenter
    assert train.training_mode_card.isAncestorOf(train.tr_exp)
    assert not card.isAncestorOf(train.tr_exp)
    train.adv_optimizer.setFocus()
    QtTest.QTest.keyClick(train.adv_optimizer, QtCore.Qt.Key_Down)
    assert train.adv_optimizer.currentText() == 'SGD'
    train.adv_optimizer.setCurrentText('AdamW')
    print(len(controls), 'parameter controls share 112x36 dimensions; centered inputs and native combo keyboard selection verified.')
    # Existing spin controls must still accept edits and preserve config values.
    train.tr_exp.setText('centered_run')
    train.tr_epochs.setValue(175)
    train.adv_lr0.setValue(.0012)
    config = train._build_config_from_train_ui()
    assert config.experiment_name == 'centered_run'
    assert config.epochs == 175
    assert abs(config.lr0 - .0012) < .00001
    print('Captured light/dark, basic/advanced and small translated rows; config values preserved.')
finally:
    fixture.doCleanups()
