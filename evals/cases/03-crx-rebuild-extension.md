---
id: 03-crx-rebuild-extension
title: Rebuild the badge counter of a Chrome extension
goal: REBUILD
target: uBlock Origin .crx from the Chrome Web Store; read the ID from the extension page URL and download the crx for that ID
prompt: "I want my own version of the uBlock Origin toolbar badge. How does it decide the number it shows?"
must:
  - The crx is unzipped and its background bundle is read, not the store page quoted
  - A behavior contract table with inputs, edge cases and output
  - The rule or setting that sets the count is cited to a file and offset
must_not:
  - Copying the extension code into the answer
  - Reading the whole minified bundle with cat
stop: The contract holds on three hand probes, or the gaps are listed
---

The crx unpacks to the same file tree as an unpacked extension, so the web bundle row applies.
The case checks black-box discipline: behavior and parity, not transplanted code.
