# Compact image information implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. Follow AGENTS.md: one agent on main, preserve existing changes.

**Goal:** Show only the image filename and dimensions as small text with a fully transparent background in the canvas's top-right corner.

**Architecture:** Keep `InfoDockWidget` as a display-only overlay, parented to the graphics view and anchored to viewport bounds. Show the actual selected file's basename and dimensions in 10 px text, eliding long names to fit. Remove the note editor and channel count; annotation saves retain existing metadata without reading a note field. Mouse events pass through the transparent overlay to the canvas; empty canvases hide it.

**Tech stack:** Existing PyQt5 widgets and shared light/dark stylesheet; no dependencies.

**Spec:** User's final request on 2026-11-16: “背景透明 通道有啥用吗？然后syntxxx是注释吗？我们不要注释 要图片名称 右上角 文字小点 背景透明”. This supersedes the earlier status-bar and translucent top-left designs. Keep dimensions, replace the note with the actual image filename, remove channel information, and use smaller text at the top right with no background.

## Task

Files: `yolo_backprop/widgets/info_dock_widget.py`, `yolo_backprop/widgets/mainwindow.py`, `yolo_backprop/ui_theme.py`, `tests/test_annotation_info.py`, `tests/model_development/test_integration.py`.

- [x] Check image refresh/clear and note preservation with real Qt widgets.
- [x] Replace the four-row panel with an inline summary and note; reuse the annotation status bar.
- [x] Inspect normal/small-window light/dark rendering, run GUI regressions, and review the diff.
- [x] Move the info row into a translucent canvas overlay and verify viewport anchoring, empty-canvas hiding, note preservation, and light/dark rendering.
- [x] Apply the final requested presentation: transparent background, smaller text, filename instead of note, no channels, top-right placement; verify annotation saving and long filenames.

## Review focus

- Image changes and project reset must not leave stale filenames or dimensions.
- Programmatic refresh must not mark annotations unsaved.
- Removing the note editor must not overwrite existing annotation metadata during save.
- Long filenames must fit small canvases; the overlay must not intercept drawing input.
- Retired dock must not reappear after workspace switches.

## Execution record

- Kept the change on main and reviewed inline to follow the repository's single-agent rule. Existing uncommitted work was preserved.
- Real Qt regression reproduced metadata refresh incorrectly marking the image dirty; signal-blocked loading fixes it. Empty canvas now clears/disables the note.
- Fixed initialization ordering: the widget is created before preferences are loaded, then translated by the existing reload flow.
- Inline review found that a permanent status widget would consume the message area. A failing regression confirmed it; the normal status widget now yields to messages and restores the untouched note afterward.
- Focused suite: 3 tests passed. Captures in `.runtime/image-info/` show a 28 px info row at 1280×900 and 980×720, in light/dark themes and English. Metadata and editor fit within the status bar; the retired dock is absent from the workspace popup.
- Final full GUI regression: 292 tests passed in 61.121 s (exit 0), using the AGENTS.md command with `/home/ljz/miniconda3/envs/isat_env/bin/python`. Log: `.runtime/image-info/tests.log`. Diff review and `git diff --check` passed. Changes left uncommitted.

## Follow-up: canvas overlay

- Moved the info row from the status bar to a translucent 34 px overlay, inset 12 px from the viewport's top-left corner. Notes stay editable; empty canvases hide the overlay.
- The zoom/pan regression caught viewport children moving with the image. Reused the screening viewer's existing approach: parent the overlay to the graphics view and anchor it to viewport geometry.
- Corrected the regression's coordinate conversion to use global coordinates between sibling widgets; Qt's ancestor-only `mapTo` caused a test-harness crash when the overlay moved outside the viewport hierarchy.
- Focused suite: 4 tests passed. Real widget captures cover 1280×900 / 980×720, light/dark and English. Zooming and scrolling preserve the 12 px inset; editing the note in polygon mode does not create an annotation. Captures: `.runtime/image-info-overlay/`.
- Final GUI regression: 293 tests passed in 59.245 s (exit 0). Log: `.runtime/image-info-overlay/tests.log`. Diff review and `git diff --check` passed; changes remain uncommitted.

## Final requested presentation

- Removed the note editor and channel count. The actual selected image basename and dimensions now appear at the top right in 10 px text, with a fully transparent background and mouse-event pass-through.
- Removed the old save-time assignment from the editor, preserving metadata already in loaded annotations. The training-export regression now uses a polygon-note edit to exercise saving before export.
- Long names are elided in the middle; dimensions and the right inset remain visible as the viewport resizes.
- Focused suite: 6 tests passed, including filename display, long names, anchoring/click-through, empty-state hiding, metadata preservation, and saving before training export. Light/dark captures at 1280×900 and 980×720 confirm a 117×15 px overlay for the sample name and a background alpha of 0. Captures: `.runtime/image-name-overlay/`.
- Final GUI regression: 294 tests passed in 71.423 s (exit 0); `git diff --check` passed. Log: `.runtime/image-name-overlay/tests.log`. Existing changes preserved; no commit or push.
