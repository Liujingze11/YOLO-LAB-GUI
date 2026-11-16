# File and folder import implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. AGENTS.md requires one agent, sequential work on main, and preservation of local changes. Leave changes uncommitted.

**Goal:** Let the screening import entry accept a folder or one/multiple image files, with a smaller transparent button.

**Architecture:** A native QToolButton labelled 导入 opens a two-action menu (图片文件… / 文件夹…). File selection feeds an explicit-path session scanner and then the existing workspace-copy/manifest pipeline. Both import paths use ScanWorker and retain the parenthesized loading count and cancellation.

**Tech stack:** Existing PyQt5 and Pillow; no new dependencies.

**Spec:** User request on 2026-11-13: choose folders/files to import and make the button lighter. Builder choices: native menu, multi-file selection, transparent 28px tool button with subtle hover/completion tint; retain folder drag and existing preview-drop behavior.

## Constraints and review focus

- Preserve original image/annotation bytes and all earlier preview/loading refinements.
- Only explicitly selected files are imported; repeated paths are deduplicated and colliding stems are renamed using existing rules.
- Reject empty/invalid file selections and workspace-owned sources without creating a project.
- Preserve same-directory annotations and images/json sibling annotations.
- Cancelled/failed imports leave no partial projects; cancelling the picker preserves the current session.

## Task 1: Support explicit image paths in workspace imports

Files: session.py, workspace.py; tests/data_screening/test_session.py and test_workspace.py.

- [x] Add failing tests for selected-only imports, duplicate names/paths, labels, invalid sources, cancellation, and unchanged originals.
- [x] Add ScreeningSession.from_files(paths, check_cancelled, progress), sharing candidate processing with scan().
- [x] Add Workspace.import_files(paths, check_cancelled, progress), sharing the project-copy/manifest path with import_folder().
- [x] Run session/workspace tests and confirm they pass.

## Task 2: Connect native import actions and verify layout

Files: widget.py, workers.py, views.py, ui_theme.py, README-cn.md; tests/data_screening/test_widget.py.

- [x] Add failing end-to-end tests for a multi-file picker import and picker cancellation; adapt existing folder-action tests.
- [x] Connect ScanWorker(files=...) and widget.open_files(paths), preserving folder/project APIs and dirty-session confirmation.
- [x] Use one shared native menu from both lightweight import entries, update empty-state wording and theme styles.
- [x] Verify actual imported files and count completion, inspect empty/loaded states and menus in both themes, run the full GUI regression command and git diff --check.

Verification command: QT_QPA_PLATFORM=offscreen PYTHONPATH=.runtime/python:. /home/ljz/miniconda3/envs/isat_env/bin/python -m unittest discover -s tests -v

## Execution record

- Initial tests failed because file-selection APIs/actions did not exist. Session/workspace suite then passed all 23 checks; combined screening/session/workspace suite passed 91 checks.
- Ruling: retain the existing workspace's alphabetic display order after copying, even when the picker returns another order. Selection order is not a new UI requirement.
- Ruling: reject hidden source filenames as folder scanning already does; project manifests cannot reopen hidden image names. The hidden-path regression failed before validation was added.
- Actual native menu clicks in both themes imported two selected example photos and excluded their neighbour, verified 2/2 followed by the restored total. Captures in `.runtime/import-picker/`; runner exited 0. Theme capture uses the controller's theme entry point so frame refresh does not restore light mode.
- Final full GUI regression: 268 tests passed in 57.113s, exit 0. Single-agent diff review and `git diff --check` passed. Personal settings were preserved; no changes committed or pushed.
