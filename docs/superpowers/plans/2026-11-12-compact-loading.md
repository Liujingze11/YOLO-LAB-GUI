# Inline image loading count implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline. Repository instructions require one agent, sequential work on main, and preservation of existing local changes.

**Goal:** Put loading feedback inside the image-count parentheses: 图片 (1/N), 图片 (2/N), …, 图片 (N/N), 图片 (100%), then restore 图片 (N). Remove all progress content from the folder buttons.

**Architecture:** One native text control temporarily replaces the ordinary image-total label in the same header position and receives completed-image counts from ScanWorker. The two labels are never displayed together, and the loading text uses the ordinary label font. Successful termination retains N/N for 180ms, displays 100% for 800ms, then hides. Starting another task or cancellation stops the previous completion timer. Hover and keyboard cancellation remain available on the inline count. Show the working header during initial preparation so cancellation stays accessible; idle empty state remains unchanged.

**Tech stack:** Existing Python / PyQt5; no new dependencies.

**Spec:** Latest user screenshot and request on 2026-11-12: place 1/137 … 137/137 and 100% directly inside the existing parentheses, then restore the total 137.

## Constraints and review focus

- Preserve previous fit-button changes and personal configuration.
- No progress bar, extra loading row, progress in the folder buttons or artificial image counts.
- Count only actual image/thumbnail processing; do not restart counts for scanning/copy phases.
- Never show completion for cancelled or failed work.
- Keep completion timers from hiding the next task's count.
- Keep the last N/N visible briefly before 100%; restore the normal header after completion.

## Task 1: Implement and verify inline counts

- [x] Update cancellation/layout tests and add count-sequence, completion timeout and real-worker checks. Confirm failures against the percentage-button UI.
- [x] Replace the folder-button indicator with a header control, publish actual per-image counts and restore the original preparation callbacks.
- [x] Inspect the final parenthesized header in both themes and run the full regression suite.
- [x] Update README-cn.md and review the diff. Leave changes uncommitted for review.

## Verification so far

- Three selected checks failed before implementation because the new header indicator and count signal did not exist.
- Screening and workspace tests: 72 passed in 5.194s.

- Real 137-image imports in both themes verified 1/137, 2/137, 137/137, 100% and the restored plain header. The capture runner required explicit Qt window deletion before interpreter teardown; the corrected runner exited 0. Captures remain local in `.runtime/header-loading-count/`.
- The first full suite passed all 258 tests in 55.572s. A subsequent real-project regression confirmed that trash thumbnails initially inflated the denominator; it failed with 1/2, 2/2 instead of 1/1, then passed after limiting the visible count to retained images while still waiting for all thumbnails before completion.

- Final full regression: 259 tests passed in 54.393s, exit 0. Final single-agent diff review and `git diff --check` passed. No changes committed or pushed.

## Parentheses refinement

- Updated the placement regression first; it failed because the ordinary total label was still visible alongside progress.
- The loading control now replaces that label, renders 图片 (current/total) with the original label font, and restores the ordinary total when completion expires.
- Screening suite passed 65 tests before the final reserved-width adjustment. Real 137-image light/dark captures verified the entire requested text sequence.
- Final parentheses regression: all 259 tests passed in 56.129s, exit 0. The completion-width assertion and `git diff --check` also passed. Changes remain uncommitted.
