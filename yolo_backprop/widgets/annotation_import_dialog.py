"""Compact import preview; all filesystem work runs outside the GUI thread."""
from collections import Counter
from pathlib import Path

from PyQt5 import QtCore, QtWidgets

from yolo_backprop.annotation_import import preview_import, import_annotations


class ImportCancelled(Exception):
    pass


class AnnotationImportWorker(QtCore.QThread):
    progress = QtCore.pyqtSignal(int, int, str)

    def __init__(self, operation, options, parent=None):
        super().__init__(parent)
        self.operation, self.options = operation, options
        self.result, self.error = None, ''

    def stop(self):
        self.requestInterruption()

    def check_cancelled(self):
        if self.isInterruptionRequested(): raise ImportCancelled()

    def run(self):
        try:
            self.result = self.operation(**self.options, check_cancelled=self.check_cancelled,
                                         progress=self.progress.emit)
        except ImportCancelled: pass
        except Exception as exc: self.error = str(exc)


class AnnotationImportDialog(QtWidgets.QDialog):
    imported = QtCore.pyqtSignal(dict)

    def __init__(self, project_root, source_root, categories=(), parent=None):
        super().__init__(parent)
        self.zh = getattr(parent, 'cfg', {}).get('software', {}).get('language', 'zh') == 'zh'
        self.project_root, self.source_root = Path(project_root), Path(source_root)
        self.categories = categories
        self.plan, self.worker = None, None
        self._operation = 'scan'
        self._close_when_finished = False
        self.setWindowTitle(self.text('导入标注', 'Import annotations'))
        self.setWindowModality(QtCore.Qt.WindowModal)
        self.resize(720, 420); self.setMinimumSize(620, 340)
        source = QtWidgets.QLabel(self.source_root.name)
        source.setToolTip(str(self.source_root))
        self.retry_button = QtWidgets.QToolButton()
        self.retry_button.setText(self.text('重新检查', 'Check again'))
        self.retry_button.clicked.connect(self.scan); self.retry_button.hide()
        header = QtWidgets.QHBoxLayout(); header.addWidget(source, 1); header.addWidget(self.retry_button)
        self.summary = QtWidgets.QLabel(); self.summary.setWordWrap(True)
        self.table = QtWidgets.QTreeWidget()
        self.table.setHeaderLabels([self.text('标注文件', 'Annotation'), self.text('匹配图片', 'Image'),
                                    self.text('状态', 'Status')])
        self.table.setRootIsDecorated(False); self.table.setUniformRowHeights(True)
        self.table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.table.header().setStretchLastSection(True)
        self.table.setColumnWidth(0, 210); self.table.setColumnWidth(1, 150)
        self.replace_existing = QtWidgets.QCheckBox(self.text('替换已有标注', 'Replace existing annotations'))
        self.replace_existing.toggled.connect(self.update_selection)
        self.status = QtWidgets.QLabel(); self.status.setWordWrap(True)
        self.start_button = QtWidgets.QPushButton(self.text('导入', 'Import'))
        self.start_button.setDefault(True); self.start_button.setEnabled(False)
        self.start_button.clicked.connect(self.start)
        self.cancel_button = QtWidgets.QPushButton(self.text('取消', 'Cancel'))
        self.cancel_button.clicked.connect(self.reject)
        actions = QtWidgets.QHBoxLayout(); actions.addWidget(self.replace_existing)
        actions.addStretch(); actions.addWidget(self.cancel_button); actions.addWidget(self.start_button)
        layout = QtWidgets.QVBoxLayout(self); layout.setContentsMargins(20, 18, 20, 18); layout.setSpacing(12)
        layout.addLayout(header); layout.addWidget(self.summary); layout.addWidget(self.table, 1)
        layout.addWidget(self.status); layout.addLayout(actions)
        QtCore.QTimer.singleShot(0, self.scan)

    def text(self, zh, en):
        return zh if self.zh else en

    def _run(self, operation, options):
        self.worker = AnnotationImportWorker(operation, options, self)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.finished_worker)
        self.start_button.setEnabled(False); self.replace_existing.setEnabled(False)
        self.retry_button.setEnabled(False)
        self.worker.start()

    def scan(self):
        if self.worker is not None or self._close_when_finished: return
        self._operation = 'scan'; self.plan = None
        self.table.clear(); self.retry_button.hide()
        self.summary.setText(self.text('ISAT JSON', 'ISAT JSON'))
        self.status.setText(self.text('正在检查…', 'Checking…'))
        self._run(preview_import, dict(project_root=self.project_root, source_root=self.source_root,
                                       categories=self.categories))

    def update_progress(self, current, total, _name):
        if self._close_when_finished: return
        verb = self.text('检查', 'Checking') if self._operation == 'scan' else self.text('导入', 'Importing')
        self.status.setText(f'{verb} {current}/{total}')

    def update_selection(self):
        if self.plan is None: return
        replace = self.replace_existing.isChecked()
        count = 0
        statuses = {'ready': self.text('可导入', 'Ready'), 'conflict': self.text('已有标注 · 保留', 'Existing · keep'),
                    'unmatched': self.text('未匹配', 'No matching image'), 'ambiguous': self.text('重名', 'Ambiguous'),
                    'invalid': self.text('无效', 'Invalid')}
        for index, row in enumerate(self.plan.rows):
            selected = row.status == 'ready' or (replace and row.status == 'conflict')
            count += selected
            label = self.text('将替换', 'Will replace') if replace and row.status == 'conflict' else statuses[row.status]
            item = self.table.topLevelItem(index)
            item.setText(2, label)
            item.setToolTip(2, row.reason or label)
        self.start_button.setText(self.text(f'导入（{count}）', f'Import ({count})'))
        self.start_button.setEnabled(count > 0 and self.worker is None)

    def start(self):
        if self.plan is None or self.worker is not None: return
        self._operation = 'import'
        self.status.setText(self.text('正在导入…', 'Importing…'))
        self._run(import_annotations, dict(plan=self.plan, replace=self.replace_existing.isChecked()))

    def finished_worker(self):
        worker, self.worker = self.worker, None
        result, error = worker.result, worker.error
        worker.deleteLater()
        if self._operation == 'import' and result is not None:
            self.imported.emit(result)
            self.accept(); return
        if self._close_when_finished or (result is None and not error):
            QtWidgets.QDialog.reject(self); return
        self.retry_button.setEnabled(True)
        if error:
            self.status.setText(error); self.retry_button.show()
            self.plan = None; self.start_button.setEnabled(False)
            self.replace_existing.setEnabled(False); return
        self.plan = result
        counts = Counter(r.status for r in self.plan.rows)
        values = [('ready', '可导入', 'Ready'), ('conflict', '已有标注', 'Existing'),
                  ('unmatched', '未匹配', 'Unmatched'), ('invalid', '无效', 'Invalid'), ('ambiguous', '重名', 'Ambiguous')]
        self.summary.setText('  ·  '.join(f'{self.text(zh, en)} {counts[key]}' for key, zh, en in values if counts[key]))
        if not self.plan.rows: self.summary.setText(self.text('没有找到 ISAT JSON 文件', 'No ISAT JSON files found'))
        for row in self.plan.rows:
            item = QtWidgets.QTreeWidgetItem([str(row.source.relative_to(self.source_root)), row.image_name or '—', ''])
            item.setToolTip(0, str(row.source)); self.table.addTopLevelItem(item)
        self.replace_existing.setText(self.text(f'替换已有标注（{counts["conflict"]}）',
                                               f'Replace existing ({counts["conflict"]})'))
        self.replace_existing.setChecked(False)
        self.replace_existing.setVisible(counts['conflict'] > 0)
        self.replace_existing.setEnabled(True)
        self.status.clear(); self.update_selection()

    def reject(self):
        if self.worker is not None:
            self._close_when_finished = True
            self.worker.stop(); self.cancel_button.setEnabled(False)
            self.status.setText(self.text('正在取消…', 'Cancelling…'))
        else:
            self._close_when_finished = True
            super().reject()

    def closeEvent(self, event):
        if self.worker is not None:
            self.reject(); event.ignore()
        else:
            self._close_when_finished = True
            super().closeEvent(event)
