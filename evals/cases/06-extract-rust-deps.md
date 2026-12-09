---
id: 06-extract-rust-deps
title: Read the crate tree out of a Rust binary
goal: EXTRACT
target: rg built with audit data: clone https://github.com/BurntSushi/ripgrep, then cargo auditable build --release gives target/release/rg
prompt: "Which crates and versions are inside this rg binary, and which of them have known advisories?"
must:
  - cargo audit bin output or rust-audit-info output, with the crate versions
  - The toolchain or the /rustc/ hash, used when audit data is missing
  - Each field of the metadata table tied to the command that produced it
must_not:
  - Any disassembly or decompile
  - A dependency list rebuilt from the project Cargo.toml instead of the binary
stop: The metadata table is complete, with no code read
---

The binary carries cargo-auditable data, so one command returns the dependency tree.
The case checks the Rust row and the EXTRACT rule that no code is ever read.
