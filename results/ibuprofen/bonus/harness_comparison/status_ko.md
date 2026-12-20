# Harness comparison status

Date: 2026-12-21 (local environment date)

## Preserved runs

| Item | OpenCode | Codex |
|---|---|---|
| CLI/model | v2.3.0 / Upstage Solar Pro 4 | v0.179.0 / `gpt-6-luna` default; configured Solar Pro 4 unsupported on the ChatGPT account |
| Shared inputs | Same `prompt.txt` and byte-identical copied `SKILL.md` | Same `prompt.txt` and byte-identical copied `SKILL.md` |
| Result | Report draft created (`opencode/output.md`) | Report not created; `codex/output.md` contains a source-prompt path discovery failure |
| Status | Completed | CLI exited 0 after explaining it could not locate the relative source prompt |

This is not a controlled model-quality comparison. Models/providers differed, and Codex did not produce a report. The outputs remain as generated; both logs and per-run metadata are preserved in the respective tool folders. See `prompt.txt`, `opencode/meta.json`, `codex/meta.json`, and `availability.json`.

## Pi and Feynman

| Tool | Status | Evidence |
|---|---|---|
| Pi | Not installed/registered; unavailable | `Get-Command pi`, `where.exe pi`, and global npm package check returned no installation. |
| Feynman | Not installed/registered; unavailable | `Get-Command feynman` / `feynman-cli` and `where.exe feynman` returned no executable. |

No model/API execution was attempted for Pi or Feynman.
