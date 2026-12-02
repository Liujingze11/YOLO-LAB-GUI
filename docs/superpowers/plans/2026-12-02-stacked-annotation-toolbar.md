# Stacked annotation toolbar implementation plan

> Execute sequentially with the executing-plans workflow, as required by AGENTS.md.

**Goal:** Move the remaining File and Tools menu commands into the annotation toolbar and place category captions above their icons.

**Design:** Keep the existing QActions, handlers, enablement, translations and shortcuts. The top QToolBar hosts a horizontally scrollable row of six groups: File, SAM, Draw, Edit, View and Tools. Each group uses a caption above a single row of icon buttons. The existing saturation slider belongs to View. The seven currently visible menu-only commands move into File and Tools; the already-hidden image-directory and Help entries remain hidden. Remove the old menu row. Keep the right toolbar.

**Constraints:** Work on main with one agent. Do not change personal settings or existing screenshots. A narrow window must allow scrolling to every command without clipping a group permanently. Preserve annotation shortcut suspension in other workspaces, unsaved-close protections, Chinese/English labels, and both themes. Increment the application and README versions together.

- [x] Add focused integration checks for the new button routes, narrow-window access and shortcut behavior; run them against the current UI.
- [x] Add a small grouped-toolbar widget, move menu commands, synchronize the .ui and generated Python definitions, and update annotation-workspace integration.
- [x] Verify real button actions, language switching, and light/dark screenshots at normal and narrow widths. Run the full GUI regression suite and inspect the diff.
- [x] Commit version 1.5.7 locally.
- [ ] Push to origin/main after explicit authorization for this version, as required by the previous automatic approval decisions, and verify the remote SHA.

Verification: all 301 regression tests passed with a normal process exit. The four new checks cover narrow-window access, caption placement in both languages, shortcut isolation across workspaces, and cancelling an unsaved exit. Runtime checks verified all 38 top icons and their real tooltips, the seven moved menu commands, matching Designer/generated action definitions, and light/dark captures at 1600px and 900px widths. `git diff --check` passed.
