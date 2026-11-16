# Screening image information implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. One agent on main per AGENTS.md; preserve existing work.

**Goal:** Apply the annotation canvas's transparent, 10 px, top-right filename/dimensions overlay to screening's primary and comparison previews.

**Architecture:** Extract the existing display-only overlay into a shared widget. Remove screening's separate preview-title row. Each preview owns its overlay; the controller supplies renamed asset names and full dimensions. Carry original image dimensions through preview decoding and view-state swaps. Keep the fit control below the text.

**Spec:** User's “数据筛选也用这种方式”, referring to the established transparent top-right filename and dimensions, with smaller text and no notes/channels.

**Files:** Shared overlay, annotation adapter, screening views/widget/workers, shared theme, preview-info tests and the existing layout test.

- [x] Verify primary/comparison information, rename/swap/clear behavior, and full dimensions for scaled external previews.
- [x] Reuse the overlay in both workflows; remove the screening title row and avoid overlap with fit controls.
- [x] Inspect light/dark and narrow comparison views, run focused/full GUI regressions, and review the diff.

**Review focus:** Names must follow the displayed image; swaps preserve full dimensions and view state; empty previews hide text; overlays do not intercept input or overlap fit controls; annotation remains unchanged.

**Validation:** 8 focused tests passed. Full offscreen GUI suite passed all 297 tests in 62.813 seconds; log and screenshots are local in `.runtime/screening-image-info/`. Reviewed the implementation sequentially per AGENTS.md; `git diff --check` is clean.
