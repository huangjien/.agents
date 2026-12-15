---
id: PAT-20261212-duplicate-uploader-before-grep
status: candidate
models: []
domain: novel-harness
created: 2026-12-12
last-touched: 2026-12-12
---

# Grep scripts/ for an uploader before claiming a publish step is manual

## Symptom
Told the user "Bilibili cannot auto-upload — no public API, final step by
hand", packaged only, then installed a redundant third-party uploader
(biliup-rs) and started building a parallel flow. The user stopped it: the
project already implemented Bilibili auto-upload.

## Root cause
The capability existed at `scripts/bilibili-upload.py` (biliup + scanned
cookie at `~/.config/secrets/biliup-cookies.json`, venv
`~/.venvs/biliup`, zone table 人文历史=228), but three surfaces asserted
the opposite and each was trusted without a repo search: the skill doc's
B 站 bullet ("再到 B 站创作中心上传"), the CLI hint lines ("Bilibili
exposes no public upload API, so the final step is by hand"), and the CLI
command itself being packaging-only. A doc asserting "manual only" reads
as authoritative; nobody greps `scripts/` for a counterexample.

## Rule / workaround
Before installing any uploader/publisher (or declaring a platform
manual-only), run one grep for an existing implementation:
`rg -il "upload" scripts/` — then read the script's usage header
(creds path, CLI contract, quirks). B 站投稿的正式入口：
`python3 scripts/bilibili-upload.py <项目名> [--dry-run]` — 项目名是
**bare name**（带 `projects/` 前缀会拼出 projects/projects/…）；cookie
约 30 天过期，`--login` 重扫。这也修正了会话习惯：skill 文本可能滞后
于脚本——docs say manual ≠ no script exists.

## Evidence
2026-12-12, 麦迪逊广场 project: installed biliupR v0.2.4, began a
duplicate flow; user pointed at `scripts/bilibili-upload.py`; real
submission succeeded in 37 s (BV1HzyMz9Em5) with the existing script.
Misleading strings were in `packages/cli/src/bilibili-command.ts`
L124/127/224/234 (fixed same day to point at the script).

## Related
Skills: video · Patterns: —
