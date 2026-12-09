# ripREA

[![checks](https://github.com/byebis/ripREA/actions/workflows/checks.yml/badge.svg)](https://github.com/byebis/ripREA/actions/workflows/checks.yml) [![license: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) ![SKILL.md size](https://img.shields.io/badge/SKILL.md-17.2_KB-blue) ![budget](https://img.shields.io/badge/budget-17.5_KB_max-lightgrey)

A skill for reverse engineering shipped software. It tells an agent which command to run on the target in front of it, and when to stop.

One `SKILL.md`, nothing else to load. It is about 17 KB, roughly 4.8k tokens, and CI fails if it goes over 17.5 KB or 4.9k tokens.

## What it is

ripREA is a set of instructions for an AI coding agent. You give it a target (an Electron app, an APK, a Mach-O binary, a Go binary, a website) and a question ("how does export work?", "why does this crash on launch?"). The skill turns the question into one of six goals, picks the cheapest command that reaches an answer for that kind of target, and gives a stop condition for the goal. The agent reads it once and works from there.

## What it is not

- Not an MCP server. There is no server, no daemon and no background process. It is a markdown file the agent reads.
- It does not ship the tools. jadx, otool, ghidra, radare2, binwalk, apktool and the rest are installed separately. The skill only decides when one of them is worth using, and most router rows have a fallback for when it is missing.
- It does not run anything for you. The agent runs the commands on your machine, with your permissions. Nothing here bypasses an authorization check.
- It is not uniform across platforms. Most of the commands were written and checked on macOS; Linux is covered where the tools differ (`readelf`, `objdump`, `nm`), and Windows is not covered at all.

## Requirements

- An agent that supports skills, such as Claude Code, Codex or similar.
- git, if you install by cloning.
- The CLI tools for the targets you care about. The last section of [SKILL.md](SKILL.md) has the install lines: `brew install jadx apktool radare2 binwalk wabt wireshark ghidra`, `npm i -g @electron/asar`, `dotnet tool install -g ilspycmd`, `cargo install cargo-audit`.
- Python 3 or Node only for a few helpers: `pipx install hermes-dec` for Hermes bundles, Node 22.12 or newer for `npx @electron/asar`.

## Install

```sh
npx skills add byebis/ripREA
```

Or manually:

```sh
git clone https://github.com/byebis/ripREA
mkdir -p ~/.claude/skills && cp -R ripREA ~/.claude/skills/ripREA
```

Then ask normally:

```
/ripREA How does the export feature in Figma work?
```

## What a run looks like

Ask: "How does search work in the Notion desktop app?"

The agent fixes the goal as FEATURE and climbs only as far as the answer needs:

```
Goal: FEATURE. Ladder: L1 -> L2 -> L3.
1. rg 'search'          -> 'search:query' IPC channel        (L1)
2. handler trace        -> SearchIndex class -> .node addon  (L2)
3. nm SearchIndex.node  -> fulltext_search export            (L3)
STOP: UI -> IPC -> native full-text search. Cited, no disassembly.
```

You get the trace back with each hop tied to a file, a symbol or command output, plus a note on anything it could not check. It does not label a security finding "confirmed" without a path that reaches it, and it does not present static reading as observed execution.

## How it works

Three pieces, used in this order.

1. Goals. The first table fixes what the answer must contain and when to stop:

| Goal | Question | Deliverable | Stop when |
|---|---|---|---|
| FEATURE | How does X work? | Flow trace from UI/API to the effect, one hop per line, cited | Every hop is evidenced |
| DEBUG | Why does X fail? | Trigger to root-cause chain, minimal fix, repro steps | Cause explains the symptom |
| REBUILD | Clone X | Behavior contract (inputs, edge cases, outputs) plus parity checks | Functional parity |
| SECURITY | What are the risks? | Findings by severity, each with a trigger path | Threat model done |
| COMPARE | v1 to v2? | Delta table: added, removed, changed | Delta documented |
| EXTRACT | Versions, deps? | Metadata table plus the command used per field | All fields found |

2. Depth ladder. L1 surface (strings, exports, imports, entry points), L2 boundaries (component and data-flow map), L3 logic (read the implementation), L4 deep (disassembly or decompile, around ten times the cost, only with your go-ahead). Most questions end at L1 or L2; three calls with no progress mean the wrong layer or the wrong tool, so the agent re-routes instead of pushing.

3. Router. One row per target with the fastest path and the first command: Electron, minified web bundles, Hermes and bytenode, Mach-O, native code, ELF/PE, Go, Rust, .NET, APK, Flutter, WASM, SQLite, plist and asset catalogs, pcap and HAR, firmware, websites, running processes.

Around that sit six strategies, one per goal, each with steps, branches for what went wrong (`crash with stack`, `wrong output`, `silent failure`, `cannot execute`), a stop condition and a short example. There is also a batched first call you can paste for Mach-O, Electron and Go, so routine recon is one tool call rather than ten. Every claim ends up marked seen (cited), inferred (reasoning stated) or unknown, and what the agent did not find is unknown, not absent.

## Extending

1. Add the goal to the routing table in SKILL.md.
2. Add its strategy: steps, branches, stop condition, one example.
3. Add any new target rows to the router.
4. Match the size budget. CI fails above 17.5 KB or 4.9k tokens, so an addition needs a matching cut or a justified bump in [`.github/workflows/checks.yml`](.github/workflows/checks.yml).

Pull requests are welcome for new goal types (AUDIT, MIGRATE, OPTIMIZE), specializations (IoT firmware, malware, mobile) and new targets. Keep pull requests factual: if a command is not verified against a current release, say so.

## Evals

[`evals/`](evals/README.md) has eight repeatable cases, a scoring rubric and a scorer, so you can measure whether the skill works.

## License

MIT. See [LICENSE](LICENSE).
