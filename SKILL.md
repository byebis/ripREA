---
name: ripREA
description: Reverse engineer shipped software, not source: how an app or a binary works, why it crashes, clone a feature, audit security, diff two releases, extract versions and dependencies.
---

# ripREA: goal → tool → depth

One file: what to investigate, which command answers it, when to stop. Identify the goal, run that strategy's cheapest step; every target's command is in the router.

## Rules

- Work on a copy (`cp -c` on APFS is instant). One dir per target under `$TMPDIR/re/<name>`, reused.
- Route on `file -b T` and the magic bytes, then the cheapest inventory, then code.
- Bundlers hide code (`.webpack/`, `.vite/`) and `rg` skips hidden/ignored files: search extracted trees with `rg -uu`.
- Never `cat` a big or minified file - slice it: `rg -o '.{0,200}NEEDLE.{0,200}' F | head`.
- Batch independent probes into ONE call separated by `;` with `echo '--- name'` markers (quoted: zsh expands a bare `==x`); cap every output with `head` or `-m`.
- Evidence over vibes: mark each claim **seen** (file:offset, symbol, string or command output) or **inferred** (with the reasoning). What you did not find is **unknown**, not "absent". Static reading is not observed execution.
- Turns cost more than bytes: 2-4 tool calls is the target. A missing tool is not a blocker - use the row's fallback, or install it if the user allows.
- Who uses a string: `rg -n 'literal pool for: "X'` gives its address; its function is the nearest label above it in `otool -tV`.

## Goal routing (decide before touching a tool)

| Goal | Question | Deliverable | Stop when |
|------|----------|-------------|-----------|
| **FEATURE** | How does X work? | Flow trace UI/API → effect, one hop per line, cited | Every hop is evidenced |
| **DEBUG** | Why does X fail? | Trigger → root-cause chain, minimal fix, repro steps | Cause explains the symptom |
| **REBUILD** | Clone X | Behavior contract (inputs, edge cases, outputs) + parity checks | Functional parity |
| **SECURITY** | What are the risks? | Findings ranked by severity, each with a trigger path → impact | Threat model done |
| **COMPARE** | v1 → v2? | Delta table: added / removed / changed | Delta documented |
| **EXTRACT** | Versions, deps? | Metadata table + the command used per field | All fields found |

Several goals in one request → sub-investigations, cheapest first (EXTRACT/COMPARE before FEATURE/DEBUG), each with its own stop condition. Unknown goal → treat as FEATURE and ask one clarifying question.

## Output contract

Open with 2-3 lines of answer, then an evidence table: hop | file:line or command | what it proves, every claim marked seen / inferred / unknown.
- **FEATURE**: rows follow trigger -> effect.
- **DEBUG**: trigger -> cause -> minimal fix -> repro on top; rows are the evidence.
- **REBUILD**: behavior contract, then parity tables (input, original, mine).
- **SECURITY**: by severity, rows trigger path -> impact.
- **COMPARE**: delta table, added / removed / changed.
- **EXTRACT**: metadata table with the command used per field.

Before you answer, check three things: every claim is marked seen / inferred / unknown, the goal's stop condition is met, and you spent no more calls than the answer needed.

## When not to use this skill

| If | Then |
|---|---|
| Source or docs are public (open source, SDK, documented API) | Read them. Faster and certain. |
| The question is legal (license, permission, DMCA) | Say you are not a lawyer. Answer only the technical part. |
| The target is the user's own code and it builds | Use their debugger and their repo, not the binary. |
| A log line, a screenshot or the UI already shows the answer | Answer from that. Do not open a binary for a UI question. |
| The ask is a crack, key, license bypass or DRM removal | Refuse. Offer the descriptive answer: what the check does, not how to beat it. |
| The binary must run and there is no VM or snapshot | Stop at static analysis, or ask for a throwaway environment first. |
| The ask is product or design advice about an app | Not a reverse engineering task. Answer directly. |

If a row applies, name it in one line and give the better path. Do not continue silently.

## Depth ladder (shared)

`L1 SURFACE` strings, exports, imports, entry points (~1 call, seconds) → `L2 BOUNDARIES` component and data-flow map (~1-2 calls) → `L3 LOGIC` implementation read, pseudocode (minutes) → `L4 DEEP` disassembly/decompile (~10× L1-L3: confirm with the user unless they asked for that depth).

Climb only while the deliverable is incomplete. Three calls with no progress means the wrong layer or the wrong tool: re-route, do not push. Most answers stop at L1/L2; L4 exists for native or obfuscated code where L3 cannot answer.

## Strategies

### FEATURE - trace user action to effect

1. **L1**: `rg -uu 'name'` (or the router row) → handler, IPC channel, API endpoint
2. **L2**: trace handler → model → storage; one hop per line
3. **L3**: read the implementation only for hops you still cannot explain

STOP: the chain from trigger to effect is cited end to end. "Calls closed-source lib X" is a valid hop.
*Ex: Notion search - `search:query` IPC → `SearchIndex.node` → `fulltext_search` export; no disassembly.*

### DEBUG - bisect symptom to cause

1. **REPRODUCE**: confirm the trigger, record actual vs expected
2. **TRACE BACK**: `rg 'error string'` → the function that emits the symptom
3. **INSPECT STATE**: read it, find the violated condition
4. **TRACE UPSTREAM**: follow the data or property back to the root cause

Branches: crash with a stack → crash frame, check null/bounds; wrong output, no error → output function and diff; silent failure → skip static, go dynamic; cannot execute (iOS, firmware, malware, no build) → skip REPRODUCE, infer the trigger from logs/paths/strings, validate statically, report "not reproduced".
*Ex: settings crash - null deref in `loadPreferences`, cached only when logged in → crash for logged-out users.*

### REBUILD - black-box contract, not internals

1. **API SURFACE**: UI, network and IPC probes → input/output shapes
2. **BEHAVIOR MATRIX**: probe edge cases by hand → truth table
3. **SELECTIVE PEEK** (only for a real unknown): identify the algorithm or endpoint name, then research the algorithm elsewhere
4. **IMPLEMENT + VERIFY**: write your own, test parity on the same inputs

Go deeper only when: CRUD/REST → steps 1-2 suffice; complex algorithm → step 3 names it; proprietary protocol or crypto → packet inspection, maybe disassembly.
*Ex: Slack emoji picker - `GET /emoji.list`, `:smi` prefix-filters (not fuzzy), custom emoji differ by category → fetch, filter, grid.*

### SECURITY - perimeter, boundaries, impact

1. **SURFACE MAP**: `rg` network, IPC, file, subprocess, eval, shell → entry points
2. **TRUST BOUNDARIES**: trace each entry to its sink, check validation
3. **CAPABILITY**: entitlements, permissions, dangerous APIs → blast radius
4. **PATTERN SCAN**: read the risky paths (SQLi, XSS, overflow, path traversal)

Priorities: sandboxed app → entitlements first; parses untrusted data → parsers; web→native bridge (Electron preload, WebView) → highest. Never label a finding "confirmed" without a concrete trigger path; otherwise **inferred**.
*Ex: Electron - preload `contextIsolation: false` plus a remote URL in the window → renderer RCE from any XSS.*

### COMPARE - diff inventories before code

1. **METADATA**: `go version -m` both, or the bundle's `package.json`
2. **SYMBOLS**: `nm` diff → added/removed functions
3. **STRINGS**: `strings | sort` diff → new UI, errors, URLs
4. **CODE**: disassemble only the changed functions

By gap: patch → steps 2+4, skip the unchanged 99%; major → all four, expect architecture changes; hunting a fix → step 3 for new strings, then step 4 for added validation.
*Ex: +`exportPDF` and +`handlePrint`, new export strings, `exportPDF` shells out to wkhtmltopdf → one feature, 500 functions untouched.*

### EXTRACT - metadata, zero code

One shot: Go `go version -m T`; Rust `cargo audit bin T` or the `/rustc/` hash; .NET `ilspycmd --version`; JS `jq .dependencies`; native `otool -L` plus `strings | rg version`; APK `aapt dump badging a.apk`.
**STOP.** No disassembly, ever.

## Router: fastest path per target

| Target (detect) | Fastest path |
|---|---|
| Electron (`Contents/Resources/app.asar`) | `npx -y @electron/asar extract app.asar out` (needs Node ≥22.12), then `jq '{name,version,main}' out/package.json` for the entry point; native addons stay in `app.asar.unpacked/`. Channels built at runtime hide from plain grep: `rg -uu -o '"[a-z]+:[a-z0-9:-]+"' out/<main> \| sort -u`. Fuses: `npx -y @electron/fuses read --app A.app`. |
| Web bundle / minified JS | Start at `sourceMappingURL`: a map carrying `sourcesContent` gives the tree back (`jq -r '.sources[]'`). No map: find the module id, slice ±250 chars around the hit. Prettier output: `npx -y prettier --parser babel F > F.pretty.js`. |
| Hermes (`index.android.bundle`, magic `c6 1f bc 03`) | Read the bytecode version out of the header first. `hermes-dec` (`pipx install hermes-dec`) covers current bundles: `hbc-disassembler B out.hasm`, `hbc-decompiler B out.js`. `hbctool disasm B D` parses only HBC 59-85; newer versions need `r2hermes` (`r2pm -ci r2hermes`, then `r2 B` and `pd:ha`), which handles 51-99. `.jsc` from bytenode has no decompiler: strings plus runtime hooks. |
| Mach-O | `lipo -info`, thin the slice first (`lipo -thin arm64 -o T1 T`); `otool -L` for links, `xcrun dyld_info -exports -imports` for the symbol table, `nm -gU` exports and `nm -u` imports (the import list is a capability map), `strings -a -n 6`, `otool -l \| rg -A3 'LC_(RPATH\|BUILD_VERSION)'`, `codesign -d --entitlements :- T`, `otool -ov` for ObjC classes, `xcrun swift-demangle --compact`. |
| Native code logic | Dump once, grep forever: `otool -tV T > $D/dis.txt` (or `llvm-objdump -d --no-show-raw-insn -C`). Locate a function with `rg -n '^_?.*Name.*:$'`, then read only its trail: `awk '/^FUNC:/{p=1} p&&/^[_a-zA-Z].*:$/&&!/FUNC/{exit} p' dis.txt \| rg 'bl\|call\|literal\|cmp'`. Pseudocode: Ghidra `analyzeHeadless $D p -import T -postScript DecompileAll.java -deleteProject`, or `r2 -qc 'aaa; pdc @ sym.X' T`. |
| ELF / PE | `readelf -hlSW` (layout), `readelf -dW` (NEEDED = runtime deps), `nm -D --defined-only` (exports), `objdump -d -M intel`. PE: `objdump -x`, resources with `wrestool -l` or `pefile`, hardening with `pwn checksec`. |
| Go (`__go_buildinfo`, `.go.buildinfo`) | `go version -m T` prints toolchain, module, deps and build flags in one shot. No Go installed: `strings -a T \| rg -m1 -A200 'Go buildinf'`. Stripping does not remove Go symbols: `go tool nm T \| rg main\.`. |
| Python packed (PyInstaller `MEI\014\013\012\013\016` near the end) | `pyinstxtractor T`, then `pycdc` on each `.pyc` (or decompyle3). Nuitka output is native code (native row). Fallback: `python3 pyinstxtractor.py T`. |
| Rust | Built with cargo-auditable → `cargo audit bin T`, or `rust-audit-info T` to get the dependency tree as JSON. Compiler: `strings -a T \| rg -o '/rustc/[0-9a-f]{40}' \| sort -u`. Crate versions leak through path strings: `strings -a T \| rg -o '[a-z0-9_-]+-[0-9]+\.[0-9]+\.[0-9]+/src' \| sort -u`. |
| .NET (Mono / CoreCLR) | `ilspycmd -p -o out T.dll`, then `rg` the tree; P/Invoke calls: `rg DllImport out`. NativeAOT and IL2CPP output is native code - use the rows above. |
| JAR / WAR / AAR (`META-INF/MANIFEST.MF`) | `unzip -l T.jar`, then a Java decompiler: `java -jar cfr.jar T.jar --outputdir out`; one class: `javap -p -c -classpath T.jar pkg.Classe`. Fallback: Procyon, or `unzip -p T.jar pkg/Classe.class`. |
| Android APK | `jadx -d out --show-bad-code a.apk`, then `rg`. Manifest and resources only: `apktool d --no-src -o out a.apk`. Fast inventory: `unzip -l a.apk`. `lib/*/libflutter.so` means Flutter (`blutter`), `libhermes.so` means React Native (Hermes row). |
| iOS IPA (`Payload/*.app`) | `unzip -l a.ipa`, then `unzip a.ipa -d out`: `Payload/<name>.app/<name>` and `Frameworks/*.dylib` are Mach-O (Mach-O row). Permissions and URL schemes: `plutil -p .../Info.plist`. Symbols: `nm -gU`, then `xcrun swift-demangle --compact`. Fallback: `python3 -m zipfile -l`. |
| Flutter snapshot hash | `libapp.so` starts `f5 f5 dc dc`; the 32 hex chars at +20 are the snapshot hash - that is what maps the binary to a Dart version. Dump the snapshot with `blutter`. |
| WASM | `wasm-objdump -x` for sections and imports, `wasm2wat` to read, `wasm-decompile` to get C-like output (all WABT). |
| SQLite | Copy the database together with its `-wal`, then `sqlite3 'file:C?mode=ro' '.schema'` and `SELECT * FROM t LIMIT 20`. |
| plist / nib / car | `plutil -p F` for any plist; Info.plist carries bundle id, URL schemes and privacy strings; `assetutil --info Assets.car` lists image assets. |
| pcap / HAR | `tshark -r C -q -z conv,tcp` for the flow table, `tshark -r C -T fields -e dns.qry.name -e tls.handshake.extensions_server_name -e http.request.full_uri \| sort -u` for the trace; HAR: `jq -r '.log.entries[].request \| "\(.method) \(.url)"'`. |
| Firmware | `binwalk -e F`, or `unblob -e out F` for modern containers, then re-route every extracted binary through this table. |
| Website | `curl -sL URL` for the HTML and its script sources, fetch each bundle and slice it. Runtime view: a headless browser with a request log (Playwright `page.on('request')`) or Chrome `--remote-debugging-port`. |
| Running app / process | macOS: `lldb -p PID`, `fs_usage`, `log stream --predicate 'process=="X"'`. Electron main process: `--inspect` if the RunAsNode and inspect fuses permit it. Android: `adb logcat`, `frida -U -f pkg -l hook.js`. |

## First move: native and Electron

Native: run the Mach-O row first, then the native code logic row.

Electron:
```sh
A=./app.asar; X=$TMPDIR/re/asar; rm -rf $X; npx -y @electron/asar extract $A $X && jq '{name,version,main}' $X/package.json; find $X -path '*/node_modules' -prune -o -type f \( -name '*.js' -o -name '*.node' \) -print | head -60; rg -uu -l --glob '!node_modules' 'exposeInMainWorld' $X
```
Surface scan: `rg -n -o '.{0,120}(ipcMain\.(handle|handleOnce|on|once)|ipcRenderer\.(invoke|send|sendSync|on)|contextBridge\.exposeIn(Main|Isolated)World|webPreferences|preload:|nodeIntegration|contextIsolation|sandbox|\.node\b).{0,160}' -uu $X --glob '!node_modules'`.

## Escalation (first that applies)

- Minified JS → `sourceMappingURL` → `jq .sourcesContent`; else `npx -y prettier --parser babel`.
- Stripped native → `nm -u`, `otool -L`, `go version -m`, `strings` still work; then Ghidra auto-analysis before reading by hand.
- Packed/encrypted binary → identify the packer (die/BinInfo), dump memory after unpacking via lldb/frida.
- Obfuscated strings → find the decrypt routine, break there, dump the decrypted values.
- Static exhausted → dynamic (`lldb`, `frida`, `dtrace`, `--remote-debugging-port`).
- Disassembly unreadable → decompiler (Ghidra/IDA/r2 `pdc`).

## When a command fails

| Symptom | Next step |
|---|---|
| `file: not a Mach-O`, invalid zip, wrong format | Wrong slice or wrong file: check the magic bytes, then thin the slice. |
| No symbols, or a truncated symbol table | Binary is stripped: go to imports and strings, do not push the disassembler. |
| Strings empty or all random | Binary is packed or encrypted: name the packer before you read code. |
| Decompiler wrong or partial | Try a second decompiler before you read assembly by hand. |
| Permission denied, or file in use | Work on a copy, then retry. |
| Huge output, or a timeout | Cut it with `head` or `-m`, and send one batched call. |
| Library or tool missing | Use the fallback in the router row; ask before you install. |
| Grep finds no string | The text is built at runtime: find the function that builds it. |

## Safety and scope

- The target stays local. Never upload a binary, bundle, database or extracted file to an online service: no VirusTotal, no web decompiler, no paste site, no cloud sandbox, no LLM tool. Every command in this skill runs on your machine. To identify a file you do not trust, use `shasum -a 256` and the local packer tools (die, BinInfo). Share a hash only if the user asks for it.
- SECURITY work on software the user does not own: confirm authorization once; unclear scope: passive static analysis only, no exploitation.
- Dynamic analysis on copies only (VM, snapshot, throwaway container). Never execute an untrusted binary on the host; never attach to a production process.
- REBUILD stays black-box: reimplement behavior; never copy code, assets, strings or product names. A selective peek names an algorithm to research, not code to transplant.

## Meta-rule

If the goal fits no strategy or the plan does not survive contact, say so and reason out loud: the actual question, the minimum evidence, the fastest tool, how I will know I am done. Then run it. This is a guide, not a constraint.

## Install (on request)

`brew install jadx apktool radare2 binwalk wabt wireshark ghidra` · `npm i -g @electron/asar` · `dotnet tool install -g ilspycmd` · `cargo install cargo-audit`.
