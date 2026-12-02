# Model training layout implementation plan

**Goal:** Rename the workspace to 模型训练 / Model training and make training configuration and monitoring usable together in the native PyQt5 workbench.

**Design:** Keep the existing Qt application and training engines. Replace the five vertically resized, nested scrolling panels with one naturally sized, scrollable configuration column and a separate monitor with curve/log tabs. Keep run actions and progress outside the scroll area. Use compact two-column parameter fields, fold advanced/augmentation options, and wrap action groups when translated buttons need more width. Preserve field values, presets, history, worker behavior, shortcuts and workspace identifiers.

**Decision:** Implement the user's requested layout improvement directly, following the repository's single-agent, main-only workflow. A color-only adjustment would retain the layout problem; a framework rewrite is unnecessary. Existing settings/data paths and internal development identifiers remain stable.

## Tasks
- [x] Reproduce the current page at 1440×1000 and 1100×760; verify the chart is outside the visible area.
- [x] Add regression coverage for visible monitoring/run controls, expandable form content, long paths, translated labels and the workspace name.
- [x] Implement natural-height cards, the configuration/monitor split, adaptive action groups and the visible name change.
- [x] Inspect light/dark, expanded, English and smaller-window screenshots; run all required GUI regressions.
- [x] Update version and both READMEs.

Delivery follows the repository workflow: commit, push main, and verify the remote commit after checks.

## Review focus
- Expanded options and long paths must remain reachable without horizontal clipping.
- Curve/log tabs and start/stop controls must remain inside the small window.
- Resizing, folding and page/language switches must preserve draft values.
- Layout reset must restore useful proportions without resetting training values.
- Personal settings, runtime, datasets and untracked screenshots must remain untouched.

## Completion evidence

306 GUI regression tests passed. Five layout tests also passed at 150% scale. Current screenshots and details are in `docs/superpowers/verification/2026-12-02-model-training/README.md`. Visual review also found and fixed duplicate chart legends on theme changes, with a regression test proving metric preservation.
