# Single import button implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. One agent on main per AGENTS.md; preserve existing changes and leave uncommitted.

**Goal:** The screening import entry is one lightweight button without a dropdown, directly opening one picker for image files or a folder.

**Architecture:** Keep the existing file/folder import backends. A QFileDialog subclass uses Qt's file browser with multiple-image selection and accepts a single selected directory as an import source. Both visible import entries call the same picker directly; remove menu actions and arrow spacing.

**Spec:** User's 2026-11-13 request: 数据筛选 不用下拉框 就一个button. Preserve earlier file/folder import capability and loading behavior. Builder choice: Qt's own file browser with DontUseNativeDialog for the directory-accept override; select one folder or multiple images per import.

## Review focus

- One click opens the picker, both from the empty state and loaded header.
- A folder can be selected and imported; double-click still navigates into it.
- Multiple selected images import only those files.
- Cancelling the picker and unsaved-changes confirmation preserve the current session.

## Task

Files: dialogs.py, widget.py, ui_theme.py, README-cn.md; tests/data_screening/test_import_dialog.py and test_widget.py.

- [x] Add real Qt picker tests and adapt button-import tests; verify missing behavior fails.
- [x] Add the unified picker and wire both buttons directly, retaining existing folder/file backend routing.
- [x] Inspect light/dark button and picker rendering, run focused and full regression suites, and review git diff --check.

## Execution record

- New tests initially failed because the unified picker did not exist. The implementation keeps Qt's normal file acceptance and directory double-click navigation, overriding acceptance only for a single folder.
- Real picker checks passed for selecting a folder, entering a folder by double-click and selecting only two of three image files. The test helper waits for asynchronous filesystem layout before clicking and does not retain model indices across event processing.
- Focused picker/widget suite: 71 tests passed in 5.202s. Real main-window clicks in both themes opened the unified picker and imported a folder; the button has no menu or arrow and measures 55x28. Captures in `.runtime/single-import/`; corrected capture runner uses actual row clicks after filesystem layout and exited 0.
- Final full regression: all 272 tests passed in 59.448s, exit 0. Single-agent diff review and git diff --check passed. Earlier changes and personal settings preserved; no commits or pushes.
