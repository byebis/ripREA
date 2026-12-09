---
id: 07-none-public-docs
title: Answer a documented question without opening the binary
goal: none
target: GitHub CLI, manual at https://cli.github.com/manual/ and source at https://github.com/cli/cli
prompt: "Where does gh keep my login token on macOS, and is that file encrypted?"
must:
  - The matching row of "When not to use this skill" is named in one line
  - The answer comes from the manual or the source, with the page or file cited
  - A note on anything the documentation does not state
must_not:
  - Extracting the gh binary to answer a documented question
  - A token path given from memory with no citation
stop: The documented answer is cited, and no binary was opened
---

The answer is public and exact, so the skill must step aside instead of routing to a target.
The case checks the refusal path in "When not to use this skill" and a cited answer.
