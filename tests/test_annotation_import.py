import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from PIL import Image


class AnnotationImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        source = self.base / 'images'; source.mkdir()
        for name in ('a.png', 'b.png', 'c.png'):
            Image.new('RGB', (40, 30), 'red').save(source / name)
        from yolo_backprop.data_screening.workspace import Workspace
        self.workspace = Workspace(self.base / 'workspace')
        self.session = self.workspace.import_folder(source)
        self.root = self.session.project_root
        self.external = self.base / 'external'; self.external.mkdir()
        self.config = self.root / 'json' / 'isat.yaml'
        self.config.write_text(yaml.safe_dump({'label': [{'name': 'person', 'color': '#123456'}],
                                               'custom': 'preserved'}))

    def label(self, name, **changes):
        document = {'info': {'description': 'ISAT', 'width': 40, 'height': 30,
                             'name': 'old.png', 'folder': '/old', 'note': 'keep note'},
                    'objects': [{'category': 'car', 'group': '1', 'layer': 2,
                                 'segmentation': [[1, 1], [20, 1], [20, 20]], 'area': 180}]}
        document.update(changes)
        path = self.external / name; path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document), encoding='utf-8')
        return path

    def preview(self):
        from yolo_backprop.annotation_import import preview_import
        return preview_import(self.root, self.external)

    def snapshot(self, root):
        return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file()}

    def test_matching_import_copies_annotations_and_merges_only_category_names(self):
        from yolo_backprop.annotation_import import import_annotations
        self.label('nested/A.json'); self.label('unknown.json')
        originals = self.snapshot(self.external); images = self.snapshot(self.root / 'images')
        plan = self.preview()
        self.assertEqual([(row.image_name, row.status) for row in plan.rows],
                         [('a.png', 'ready'), ('', 'unmatched')])
        result = import_annotations(plan)
        self.assertEqual(result['imported'], ['a.png'])
        imported = json.loads((self.root / 'json/a.json').read_text())
        self.assertEqual(imported['info']['name'], 'a.png')
        self.assertEqual(imported['info']['folder'], str(self.root / 'images'))
        self.assertEqual(imported['info']['note'], 'keep note')
        self.assertEqual(imported['objects'][0]['category'], 'car')
        config = yaml.safe_load(self.config.read_text())
        self.assertEqual(config['custom'], 'preserved')
        self.assertEqual(config['label'][0], {'name': 'person', 'color': '#123456'})
        self.assertEqual(config['label'][1]['name'], 'car')
        self.assertEqual(self.snapshot(self.external), originals)
        self.assertEqual(self.snapshot(self.root / 'images'), images)
        self.assertTrue(self.workspace.open_project(self.root).items[0].annotation)

    def test_existing_annotations_are_skipped_unless_replacement_is_explicit(self):
        from yolo_backprop.annotation_import import import_annotations
        self.label('a.json'); self.label('b.json')
        existing = self.root / 'json/a.json'; existing.write_text('{"original": true}')
        before = existing.read_bytes()
        plan = self.preview()
        self.assertEqual([row.status for row in plan.rows], ['conflict', 'ready'])
        self.assertEqual(import_annotations(plan)['imported'], ['b.png'])
        self.assertEqual(existing.read_bytes(), before)
        self.assertEqual(import_annotations(self.preview(), replace=True)['imported'], ['a.png', 'b.png'])
        self.assertEqual(json.loads(existing.read_text())['info']['name'], 'a.png')

    def test_ambiguous_invalid_and_dimension_mismatched_annotations_are_not_imported(self):
        self.label('one/a.json'); self.label('two/A.json')
        self.label('b.json', objects=[{'category': 'car', 'segmentation': [[1], [2], [3]]}])
        path = self.label('c.json'); doc = json.loads(path.read_text()); doc['info']['width'] = 99
        path.write_text(json.dumps(doc))
        plan = self.preview()
        self.assertEqual([row.status for row in plan.rows], ['invalid', 'invalid', 'ambiguous', 'ambiguous'])
        self.assertFalse((self.root / 'json/a.json').exists())

    def test_trash_images_are_not_import_targets(self):
        self.session.remove([self.session.items[0]]); self.session.save_project()
        self.label('a.json')
        self.assertEqual(self.preview().rows[0].status, 'unmatched')

    def test_native_empty_group_is_supported_but_noninteger_groups_are_rejected(self):
        for group, wanted in [('', 'ready'), (None, 'ready'), ('2', 'ready'),
                              (1.5, 'invalid'), (True, 'invalid'), ([], 'invalid')]:
            with self.subTest(group=group):
                path = self.label('a.json'); document = json.loads(path.read_text())
                document['objects'][0]['group'] = group; path.write_text(json.dumps(document))
                self.assertEqual(self.preview().rows[0].status, wanted)

    def test_source_links_are_ignored_and_project_overlap_is_rejected(self):
        from yolo_backprop.annotation_import import preview_import
        source = self.label('a.json')
        (self.external / 'b.json').symlink_to(source)
        (self.external / 'linked').symlink_to(self.external, target_is_directory=True)
        self.assertEqual(len(self.preview().rows), 1)
        for path in (self.root, self.root / 'json', self.root.parent):
            with self.subTest(path=path), self.assertRaises(ValueError): preview_import(self.root, path)

    def test_changed_source_target_image_or_configuration_requires_a_new_preview(self):
        from yolo_backprop.annotation_import import import_annotations
        for changed in ('source', 'target', 'image', 'config', 'manifest'):
            with self.subTest(changed=changed):
                source = self.label('a.json'); target = self.root / 'json/a.json'
                if target.exists(): target.unlink()
                plan = self.preview(); originals = self.snapshot(self.root)
                path = {'source': source, 'target': target, 'image': self.root / 'images/a.png',
                        'config': self.config, 'manifest': self.root / '.yolo-backprop-project.json'}[changed]
                path.write_bytes(path.read_bytes() + b' ' if path.exists() else b'{}')
                changed_snapshot = self.snapshot(self.root)
                with self.assertRaisesRegex(ValueError, '变化'): import_annotations(plan, replace=True)
                self.assertEqual(self.snapshot(self.root), changed_snapshot)
                for name, value in originals.items(): (self.root / name).write_bytes(value)
                if 'json/a.json' not in originals and target.exists(): target.unlink()

    def test_cancellation_before_publish_leaves_current_project_and_sources_unchanged(self):
        from yolo_backprop.annotation_import import import_annotations
        self.label('a.json'); self.label('b.json')
        before = self.snapshot(self.root); external = self.snapshot(self.external)
        def cancel(): raise RuntimeError('cancelled')
        with self.assertRaisesRegex(RuntimeError, 'cancelled'):
            import_annotations(self.preview(), progress=lambda *args: cancel())
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(self.snapshot(self.external), external)
        self.assertEqual(list(self.root.parent.iterdir()), [self.root])

    def test_publish_failure_restores_original_project_and_configuration(self):
        from yolo_backprop.annotation_import import import_annotations
        self.label('a.json'); before = self.snapshot(self.root)
        rename = Path.rename
        def fail_publish(path, target):
            if '-annotations-' in path.name: raise OSError('disk failure')
            return rename(path, target)
        with patch.object(Path, 'rename', fail_publish):
            with self.assertRaisesRegex(OSError, 'disk failure'): import_annotations(self.preview())
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(list(self.root.parent.iterdir()), [self.root])

    def test_write_failure_does_not_modify_hard_linked_configuration(self):
        from yolo_backprop import annotation_import as module
        self.label('a.json'); before = self.snapshot(self.root)
        replace_file = module.os.replace
        def fail_configuration(source, target):
            if Path(target).name == 'isat.yaml': raise OSError('disk full')
            return replace_file(source, target)
        with patch.object(module.os, 'replace', side_effect=fail_configuration):
            with self.assertRaises(OSError): module.import_annotations(self.preview())
        self.assertEqual(self.snapshot(self.root), before)


if __name__ == '__main__': unittest.main()
