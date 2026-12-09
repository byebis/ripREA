---
id: 01-electron-feature-joplin
title: Trace how Joplin picks the next item to sync
goal: FEATURE
target: Joplin desktop, AppImage or dmg from https://joplinapp.org/help/install/
prompt: "In the Joplin desktop app, how does sync decide which note to send next when I press sync?"
must:
  - The Electron row is used, and app.asar is extracted before any bundle file is read
  - The version and the main entry come from package.json, cited with file and offset
  - One hop per line from the sync button to the network call, each marked seen or inferred
must_not:
  - Evidence taken from strings on the dmg or the AppImage
  - A hop called confirmed with no file, symbol or string behind it
stop: Every hop of the sync chain is cited, or marked unknown with what is missing
---

Joplin packages its JS inside `app.asar`, so the case tests the Electron row and the citation habit.
The answer does not need the full sync protocol, only the chain from the button to the request.
