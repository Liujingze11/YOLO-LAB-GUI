# Minimal window chrome implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. AGENTS.md requires one agent on main, preserving local changes; leave changes uncommitted.

**Goal:** Remove the visible top window title, move shortcuts away from the title bar, and show the application version at the bottom right of every page.

**Architecture:** Keep the native frameless drag/resize/title-bar controls but remove its label and shortcut button, reducing its height to 36px. Add a keyboard-only shortcut entry at the left of a transparent 30px outer status footer, with v + yolo_backprop.__version__ at the right. Leave annotation's existing inner status bar intact.

**Tech stack:** Existing PyQt5 and painter-based themed icons, no new dependencies.

**Spec:** User's 2026-11-13 title-bar screenshot and request. Builder choices: bottom-left keyboard icon with tooltip/accessibility name; subtle 11px version sourced from the package (currently 1.5.2); no version increment.

## Constraints and review focus

- Preserve real window titles for desktop/taskbar identity, native dragging/maximizing/resizing, and guarded closing.
- Shortcut entry stays fixed across home/screening/annotation/development and opens the existing page-aware dialog.
- Version footer is visible and anchored at the right after resizing and theme/page changes; reserve layout space instead of overlapping content.
- Keep the four workspace navigation actions, annotation status widgets and all earlier import/preview changes.

## Task 1: Shared chrome, shortcut entry and footer

Files: title_bar.py, model_development/integration.py, ui_theme.py, README-cn.md; tests/test_title_bar.py, test_workspace_shortcuts_integration.py and model_development/test_integration.py.

- [x] Update title-bar and shortcut-placement regressions and add a footer visibility/bounds test; verify they fail before implementation.
- [x] Remove visible title-bar text/shortcut entry while keeping window controls and native interactions.
- [x] Add footer utility button, themed keyboard glyph and global version footer; update documentation.
- [x] Run focused tests, inspect real light/dark/home/workspace/small-window screenshots, review the diff and run the full regression suite plus git diff --check.

## Execution record

- Placement/title/footer regressions failed before implementation. The first focused run passed 37 of 38 checks; the shortcut was hidden on home.
- Ruling: put the keyboard entry at the left of the global footer rather than inside the sidebar. The launch gallery intentionally hides the entire navigation toolbar, so a footer keeps the entry available without changing the gallery layout.
- Corrected focused run: all 38 title-bar, shortcut-integration and window-integration tests passed in 22.410s. Checks include native move/resize/maximize/minimize, cancellation of guarded closing, page-aware shortcuts, and footer bounds at two window sizes.
- Real-window captures verified home, light/dark screening, small annotation/development, and return to home; the keyboard entry also opened its dialog from Space. Captures remain local in `.runtime/window-chrome/`.
- First full suite completed 269 checks with 9 prompt-test setup errors: their simplified controller lacked the newly themed shortcut button. Added a real QToolButton to that existing test fixture so it reflects the controller's required interface; no production fallback was needed.
- Prompt suite then passed all 9 tests. Final full regression passed all 269 tests in 56.029s, exit 0; single-agent diff review and git diff --check passed. Personal settings preserved; changes remain uncommitted.
