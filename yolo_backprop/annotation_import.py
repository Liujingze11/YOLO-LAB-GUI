"""Preview and atomically copy external ISAT annotations into an owned project."""
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import tempfile
import uuid

import yaml

from .data_screening.session import _key, _stamp
from .data_screening.workspace import MARKER, _atomic_json, _read_manifest, _safe_file


@dataclass(frozen=True)
class ImportRow:
    source: Path
    image_name: str
    status: str
    reason: str = ''
    source_digest: str = ''
    target_digest: str | None = None
    image_stamp: tuple | None = None


@dataclass(frozen=True)
class ImportPlan:
    project_root: Path
    source_root: Path
    manifest_digest: str
    config_digest: str | None
    rows: tuple[ImportRow, ...]
    categories: tuple


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _validate(document, entry):
    info = document.get('info') if isinstance(document, dict) else None
    if not isinstance(info, dict) or info.get('description') != 'ISAT':
        raise ValueError('仅支持 ISAT JSON')
    if any(type(info.get(k)) is not int or info[k] != entry[k] for k in ('width', 'height')):
        raise ValueError('图片尺寸不匹配')
    if not isinstance(info.get('note', ''), str) or not isinstance(document.get('objects'), list):
        raise ValueError('标注信息无效')
    for obj in document['objects']:
        if (not isinstance(obj, dict) or not isinstance(obj.get('category'), str)
                or not obj['category'].strip() or not isinstance(obj.get('note', ''), str)):
            raise ValueError('目标类别或备注无效')
        points = obj.get('segmentation')
        if (not isinstance(points, list) or len(points) < 3
                or any(not isinstance(p, list) or len(p) != 2 or not all(_number(v) for v in p) for p in points)):
            raise ValueError('轮廓坐标无效')
        if not _number(obj.get('layer', 2)) or not _number(obj.get('area', 0)):
            raise ValueError('目标层级或面积无效')
        group = obj.get('group')
        if group is not None and group != '':
            if type(group) not in (int, str): raise ValueError('目标分组无效')
            try: int(group)
            except (ValueError, TypeError, OverflowError): raise ValueError('目标分组无效') from None


def preview_import(project_root, source_root, categories=(), check_cancelled=lambda: None,
                   progress=lambda *args: None):
    root, source = Path(project_root).expanduser(), Path(source_root).expanduser()
    if root.is_symlink() or source.is_symlink(): raise ValueError('请选择普通项目和标注文件夹')
    root, source = root.resolve(), source.resolve()
    if not source.is_dir(): raise ValueError('标注文件夹不存在')
    if root.is_relative_to(source) or source.is_relative_to(root):
        raise ValueError('请选择当前项目以外的标注文件夹')
    document = _read_manifest(root)
    config = root / 'json' / 'isat.yaml'; _safe_file(root, config, False)
    manifest_digest, config_digest = _digest(root / MARKER), _digest(config)
    entries = {_key(Path(e['name']).stem): e for e in document['entries'] if not e['trash']}
    sources, grouped = [], {}
    for directory, dirs, files in os.walk(source, followlinks=False):
        check_cancelled()
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not (Path(directory) / d).is_symlink())
        for name in files:
            path = Path(directory) / name
            if name.startswith('.') or path.suffix.lower() != '.json' or path.is_symlink(): continue
            _safe_file(source, path)
            sources.append(path)
            grouped.setdefault(_key(path.stem), []).append(path)
    rows = []
    for index, path in enumerate(sorted(sources, key=lambda p: _key(str(p.relative_to(source))))):
        check_cancelled()
        entry = entries.get(_key(path.stem)); name = entry['name'] if entry else ''
        if entry is None:
            row = ImportRow(path, '', 'unmatched', '当前项目没有同名图片')
        elif len(grouped[_key(path.stem)]) > 1:
            row = ImportRow(path, name, 'ambiguous', '多个标注匹配同一图片，请整理后重新导入')
        else:
            target = root / 'json' / (Path(name).stem + '.json')
            try:
                data = path.read_bytes(); annotation = json.loads(data.decode('utf-8-sig'))
                _validate(annotation, entry)
                row = ImportRow(path, name, 'conflict' if target.exists() else 'ready', '',
                                hashlib.sha256(data).hexdigest(), _digest(target), _stamp(root / 'images' / name))
            except (OSError, ValueError, TypeError, OverflowError) as exc:
                row = ImportRow(path, name, 'invalid', str(exc))
        rows.append(row); progress(index + 1, len(sources), path.name)
    check_cancelled()
    return ImportPlan(root, source, manifest_digest, config_digest, tuple(rows), tuple(categories))


def _unchanged(plan, rows):
    root = plan.project_root
    if root.is_symlink() or root != root.resolve(): raise ValueError('项目路径已变化，请重新预览')
    _read_manifest(root)
    config = root / 'json' / 'isat.yaml'; _safe_file(root, config, False)
    if _digest(root / MARKER) != plan.manifest_digest or _digest(config) != plan.config_digest:
        raise ValueError('项目或类别设置已变化，请重新预览')
    for row in rows:
        _safe_file(plan.source_root, row.source)
        target = root / 'json' / (Path(row.image_name).stem + '.json')
        _safe_file(root, target, False)
        if (_digest(row.source) != row.source_digest or _digest(target) != row.target_digest
                or _stamp(root / 'images' / row.image_name) != row.image_stamp):
            raise ValueError('图片或标注文件已变化，请重新预览：' + row.image_name)


def _snapshot(root):
    # Hard-link staging changes link counts, but never the recorded file data.
    return {str(p.relative_to(root)): (s.st_mode, s.st_size, s.st_mtime_ns, s.st_ino)
            for p in root.rglob('*') if not p.is_dir()
            for s in [p.lstat()]}


def _merge_categories(config, documents, fallback):
    value = yaml.safe_load(config.read_text(encoding='utf-8')) if config.exists() else {'label': list(fallback)}
    if (not isinstance(value, dict) or not isinstance(value.get('label'), list)
            or any(not isinstance(c, dict) or not isinstance(c.get('name'), str) for c in value['label'])):
        raise ValueError('当前项目类别设置无效，请先修复 isat.yaml')
    names = {c['name'] for c in value['label']}
    palette = ('#3584e4', '#e66100', '#33a06f', '#9141ac', '#c64600', '#1c71d8')
    for document in documents:
        for obj in document['objects']:
            name = obj['category']
            if name not in names:
                value['label'].append({'name': name, 'color': palette[len(names) % len(palette)]})
                names.add(name)
    return value


def _atomic_yaml(path, value):
    fd, temporary = tempfile.mkstemp(prefix='.write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            yaml.safe_dump(value, stream, allow_unicode=True, sort_keys=False)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)


def import_annotations(plan, replace=False, check_cancelled=lambda: None, progress=lambda *args: None):
    rows = [r for r in plan.rows if r.status == 'ready' or (replace and r.status == 'conflict')]
    if not rows: raise ValueError('没有可导入的标注')
    check_cancelled(); _unchanged(plan, rows)
    root = plan.project_root; before = _snapshot(root)
    entries = {e['name']: e for e in _read_manifest(root)['entries'] if not e['trash']}
    stage = Path(tempfile.mkdtemp(prefix='.' + root.name + '-annotations-', dir=root.parent))
    backup = root.parent / ('.' + root.name + '-backup-' + uuid.uuid4().hex)
    try:
        def clone(source, target):
            check_cancelled()
            try: return os.link(source, target)
            except OSError: return shutil.copy2(source, target)
        shutil.copytree(root, stage, dirs_exist_ok=True, symlinks=True, copy_function=clone)
        (stage / 'json').mkdir(exist_ok=True)
        documents = []
        for index, row in enumerate(rows):
            check_cancelled()
            document = json.loads(row.source.read_text(encoding='utf-8-sig'))
            _validate(document, entries[row.image_name])
            document['info'].update(name=row.image_name, folder=str(root / 'images'))
            target = stage / 'json' / (Path(row.image_name).stem + '.json')
            _atomic_json(target, document); documents.append(document)
            progress(index + 1, len(rows), row.image_name)
        config = stage / 'json' / 'isat.yaml'
        _atomic_yaml(config, _merge_categories(config, documents, plan.categories))
        check_cancelled(); _unchanged(plan, rows)
        if _snapshot(root) != before: raise ValueError('项目文件已变化，请重新预览')
        root.rename(backup)
        try: stage.rename(root)
        except BaseException:
            backup.rename(root); raise
        return {'imported': [r.image_name for r in rows], 'project_root': str(root)}
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        # On publish failure the original has already been restored above.
        if root.exists(): shutil.rmtree(backup, ignore_errors=True)
