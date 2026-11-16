# External annotation import

User approved replacing the label-directory switch with a true import: match external labels by image name, copy into the current project and preview conflicts. Use existing ISAT JSON first. Existing annotations are kept unless replacement is explicitly checked. Keep the current image, label and configuration roots unchanged.

Work inline, one agent on main per AGENTS.md. Preserve prior changes, personal settings and source files; leave uncommitted.

## Implementation

- [x] Test the backend with real owned projects: matching, conflicts, invalid/ambiguous labels, cancellation, stale previews and rollback.
- [x] Add annotation_import.py: scan external JSON recursively without following links; validate ISAT polygons and image dimensions; stage an atomic project update, including new category names while preserving existing configuration.
- [x] Test and add a compact window-modal preview dialog with asynchronous scan/import, replacement off by default and cooperative cancellation. Show counts and rows, without a progress bar.
- [x] Replace save_dir's root-switching behavior with the new import flow. Rename the action in both languages; guard unsaved edits and running tasks; reload annotations/categories after success and refresh screening label metadata.
- [x] Inspect actual Qt rendering, run focused and full regression tests, review the final diff and record results here.

## Validation focus

The behavior tests must fail if importing switches roots, overwrites an unchecked conflict, publishes a partial import, writes external files or loads malformed polygons. Include close/cancel while a worker runs. Do not implement other formats or redesign unrelated menus.

## Execution record

- Backend and dialog tests first failed because their modules were absent. Integration tests showed the old action switched roots and did not preserve cancelled unsaved edits. All now pass with real temporary projects and the native annotation canvas.
- Added explicit checks for cancellation by the main-window shutdown controller and releasing completed preview resources. These tests exposed and then verified fixes for the missing-result callback and retained dialogs. The earlier focused two-window interpreter shutdown crashed after successful assertions; after dialog cleanup, the focused run exited 0.
- Validated native empty/null/integer-string group values; rejected fractional/boolean groups, malformed polygons, size mismatches, duplicate stems and file changes since preview. Labels and category YAML publish together; rollback and cancellation preserve project/source bytes.
- Actual Qt captures checked in `.runtime/annotation-import/`: Chinese/English menu labels, light/dark previews, default keep and explicit replace states. The File menu contains import annotations, settings and exit. No progress bar.
- Full regression: 289 tests passed in 58.334s, exit 0; log `/tmp/yolo-annotation-regression.log`. Final single-agent diff review and git diff --check passed. Personal settings and earlier changes preserved; no commits or pushes.
