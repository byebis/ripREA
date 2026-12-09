---
id: 05-compare-fzf-versions
title: Diff two fzf releases for script flags
goal: COMPARE
target: fzf v0.60.0 and v0.75.0, release assets for the same platform from https://github.com/junegunn/fzf/releases
prompt: "What changed between fzf 0.60.0 and 0.75.0 that matters for a script that passes flags?"
must:
  - go version -m on both binaries, with toolchain and module versions compared
  - A delta table with added, removed and changed rows, each with its evidence
  - Only the changed functions or strings are read, and the unchanged part is named
must_not:
  - The changelog pasted as if it were the binary diff
  - Time spent disassembling functions that did not change
stop: The delta is documented, and the unchanged part is explicitly called unchanged
---

Two Go builds of the same program, so the Go row answers metadata in one call per side.
The case checks that the work is proportional to the change, not to the binary size.
