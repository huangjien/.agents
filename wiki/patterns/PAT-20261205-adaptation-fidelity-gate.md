---
id: PAT-20261205-adaptation-fidelity-gate
status: candidate        # candidate | promoted | rejected | superseded
models: []               # models that exhibited/validated this ([] = tool/environment behavior)
domain: "novel-harness"  # e.g. tooling, flutter, python, novel-harness, devops
created: 2026-12-05
last-touched: 2026-12-05
---

# Compare literary adaptations against the source BEFORE paid asset production

## Symptom
The drafted `article.md` read as 平铺直叙 (flat, no rises and falls). Only after
22 H3 takes + 25 keyframes + a full voice pass were generated did a source
comparison reveal the adaptation had silently dropped the entire second half of
the original tale (a wolf-pack crisis, the wrongful arrest, the failed mountain
trip, the climax rescue by the wolf pack, and the shoe-clue investigation).
Everything downstream had to be regenerated: 125s of H3-Lite video, ~20 new
keyframes, re-synthesized narration, a recompiled edit plan.

## Root cause
The drafting LLM compresses long source texts toward the requested duration and
treats sub-plots as expendable — precisely the beats (危机/落空/高潮/破案) that
carry narrative structure. Draft output was judged only by the quality gate
(writing quality), never against source coverage, and the pipeline's next stages
are all paid, so the fidelity gap was discovered at maximum rework cost.

## Rule / workaround
After drafting a literary adaptation and BEFORE any paid asset production
(character sheets, keyframes, H3 takes, voice pass): produce a beat-by-beat
comparison table (原文节拍 → 改编处理 → 保留/弱化/缺失) plus a good/bad
assessment (arc structure, reveal order, key lines and props) and let the user
accept or order a rewrite. If the comparison shows full coverage, state the
一致 conclusion in one line and skip the table. Codified in
`.omp/skills/video/SKILL.md` core principles (2026-12-05).

## Evidence
- 2026-12-05, repo `~/workspace/ai-video-factory`, project `projects/毛大福-蒲松龄/`.
- Original: 蒲松龄《聊斋志异》卷十二《毛大福》(wikisource 卷12). v1 article kept
  11 scenes / 120s covering only beats 1–6 + a one-line case resolution;
  missing beats: 数狼咆哮 (crisis 1), 械之, 押役扑空, 揖祝 direct speech,
  百狼围旋解缚 (climax), 衔敝履破案.
- Rework cost actually paid: 125s H3-Lite generation (23 takes), 17 new
  keyframes, 13 re-synthesized narrations, plan rebuild 22→35 shots,
  186s re-edit.

## Related
Skills: video · Patterns: —
