---
id: PAT-20261219-narrative-performance-future-only
status: promoted
models: []
domain: "video editorial policy"
created: 2026-12-19
last-touched: 2026-12-19
---
# Compile narrative performance lessons for future work

## Symptom
The user requested reusable lessons from the local oral-storyteller article,
then explicitly excluded revisions to previously completed work.
The storybook draft/review profile also banned quoted speech despite the
base literary-source fidelity rule preserving it.

## Root cause
Editorial knowledge in one completed article does not automatically reach
production prompts. An unconditional channel default can contradict source
fidelity, and adopting new guidance can otherwise expand into retroactive work.
This is an instruction-design observation, not a measured model failure.

## Rule / workaround
Compile conditional narrative guidance: clear speaker attribution, stable
source-based register, purposeful pauses, causal abridgment, and production
notes outside spoken text. Preserve selected voices and original reveal order.
Apply prospectively; never reopen approved work just to adopt a new rule.
Keep channel default exceptions consistent in draft and review blocks.

## Evidence
- User, 2026-12-19: “以前已经完成的，我不希望再改。我希望把这些技巧写入规则或者 prompts，应用于以后的视频。”
- Local source: projects/说书人传统-the-chinese-oral-storyteller-tradi/article.md,
  sections 2–3, 7–8: attribution/register/voice, pauses, selective duration,
  and the gap between written text and performed timing.
- Prompt inspection: chinese-storybook draft/review unconditionally prohibited
  quoted dialogue; draft-article required preserving literary dialogue.
- Explicit user policy authorizes promotion; no claim of three validated
  productions or improved listening scores. models: [] denotes editorial
  policy and prompt wiring, not a model-specific workaround.

- User listening verdict, 2026-12-19: “新版通过，以后的视频按新规则执行，已完成的不改。” The new-prompt independently generated 22.5-second sample is accepted for future use; this is one subjective approval, not a population-wide quality claim.

## Related
- PAT-20261026-channel-profile-grammar-block
- Target: video skill; supporting live prompts under packages/prompts/prompts/.
