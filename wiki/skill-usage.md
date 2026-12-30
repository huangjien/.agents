# Skill usage log

One row per delivered use of a skill. Agents appending here follow the
rule in `~/.agents/AGENTS.md` ("Skills" section).

Review protocol: after 2–4 weeks of rows, run the cull review described
in `wiki/notes/2026-10-13-skill-cull-candidates.md`. Skills with zero
rows and overlapping scope become cull or merge candidates.

| Date | Skill | Tool |
|---|---|---|
| 2026-10-18 | video | omp (Claude) |
| 2026-10-18 | research-methods | ZCode |
| 2026-10-24 | software-maintenance | omp (MiniMax-M3) |
- 2026-10-26 | system-design | pi (cross-model judging design + apply)
- 2026-10-26 | video | opencode (MiniMax-M3) — 矛盾的解决之道: draft→make, fixed placeholder props + fabricated numbers in visual-builders
- 2026-10-26 | video | opencode (MiniMax-M3) — youtube --upload now generates+sets the thumbnail itself; pruned all projects/**/*.mp4 (15G→934M), masters backed up to scratch
- 2026-10-26 | video | opencode (GLM-5.3) — conflicts-resolution-en: en-US whiteboard hybrid (4 sketches + 12 diagram components), 87.2/B best-of-8 draft
- 2026-10-26 | video | pi — seven-basic-plots engine picker added to chinese-storybook draft+review profile blocks, pinned by channel-profile tests
- 2026-10-27 | diagnose | pi (MiniMax-M3) — reproduced and fixed PyPI wheel omission of core.persona.persona with a release-path regression test
- 2026-10-27 | improve-codebase-architecture | pi (MiniMax-M3) — audited NovelScribe release contract, quality gates, dual Pipeline ownership, domain context, and repository hygiene
- 2026-10-27 | karpathy-engineer | pi (MiniMax-M3) — implemented novelscribe public facade + release contract + quality gate as vertical slices with think/action/verify format
- 2026-10-27 | grill-with-docs | pi (MiniMax-M3) — 12-decision grill session for PyPI library surface; ADR-0014 + CONTEXT.md/CONTEXT-MAP.md updated inline
- 2026-10-27 | grill-with-docs | pi (MiniMax-M3) — candidate #4 domain repair: created frontend/CONTEXT_studio.md glossary, fixed context map/root CONTEXT/AGENTS.md stale layers, archived GAPS+REVIEW_REPORT, added root README
- 2026-10-27 | grill-with-docs | pi (MiniMax-M3) — candidate #3 grill: 4 decisions (canonical Python asset tree, rsync+pytest drift gate, two-layer conformance contract w/ non-goals table, shared CI-verified fixture) → ADR-0015
- 2026-10-27 | karpathy-engineer | pi (MiniMax-M3) — candidate #3 implementation: sync target + 3 pytest vectors + mirrored Dart vector + symlink-deference fix, red/green at every slice
- 2026-10-27 | karpathy-engineer | pi (MiniMax-M3) — candidate #5: segment-based repo-hygiene guard (red→green), 9 local-state paths staged for untrack incl. re-added OPENAI_API_KEY + 2×15MB SQL backups the audit missed
- 2026-10-27 | karpathy-engineer | pi (MiniMax-M3) — committed 3-commit series (library+gate+hygiene / conformance / domain docs) after fixing check_project_health.sh for packages.find + discovering pre-commit stash semantics force self-consistent commits
- 2026-10-28 | improve-codebase-architecture | OpenCode (GLM-5.3) — dual-surface friction survey (Python+Dart explore agents) → 5 deepening candidates; user skipped grilling, all candidates consolidated into v8.5 milestone (marker+design+tasks+index row)
- 2026-10-28 | karpathy-engineer | OpenCode (GLM-5.3) — v8.5 P1 dead-surface purge executed: −10,650 lines across 44 files, 7 greps clean, make check green @96.97% cov; restored live SuggestionOrchestrator suite the survey mislabeled as deprecated-Orchestrator tests
- 2026-10-28 | karpathy-engineer | OpenCode (GLM-5.3) — v8.5 P2 runtime seam: entry gate deleted, AgentRuntime folded into RuntimeKernel (one facade, _child_config single reconstruction), store-before-engine bug fixed w/ regression test, subagent dup gone, ADR-0017 + CONTEXT.md updated; make check green
- 2026-10-28 | karpathy-engineer | OpenCode (GLM-5.3) — v8.5 complete (44/44 tasks): Python Executor→3 modules + one runtime facade (ADR-0017, checkpoint bug fixed) + honest quality + 175-patch farm removed; Dart local-run lifecycle closed + one catalog/asset-path/message-tier vocabulary + dead surfaces purged; version 8.5.0; make check green (6987 py) + flutter analyze clean / 2205 dart
- 2026-10-28 | diagnose | OpenCode (MiniMax-M3.1-Flash) — "Pi couldn't start" in Orca: global pi package (pi-novel-scribe) threw at extension registration when cwd lacked config/route.yaml → pi exit 1; fixed by lazy call-time route load + 3 regression tests (red→green)
- 2026-10-30 | video | pi | palette-pin wording 小比例 tripped StatGrid 比例 trigger; run pickVisualComponent over article visual lines before make
- 2026-10-31 | video | pi | minimax image-01 drifts green on ocean scenes regardless of prompt; openai (gpt-image) holds the editorial ink/cream palette and is ~13x faster — flip provider for sea-heavy films
- 2026-10-31 | video | pi | YouTube testing-mode OAuth refresh tokens expire in 7 days (invalid_grant mid-session) — re-run video youtube --auth, update ai.env, override env for the retry
- 2026-11-01 | video | pi | YouTube captions.* API methods are blocked for testing-mode OAuth apps (403 insufficient scopes even with full youtube scope) — subtitle tracks must be uploaded via Studio UI; pre-build re-timed cross-language SRTs from project captions/ instead
- 2026-11-01 | video | pi | Bilibili upload works via pip biliup/stream_gears (QR login + member preupload web submit); productized as scripts/bilibili-upload.py reading bilibili/package.yaml — replaces the manual CHECKLIST.md step; tid map + --login/--dry-run; cookies at ~/.config/secrets/biliup-cookies.json (~30d TTL)
- 2026-11-01 | video | pi | The drafter writes literal classifier triggers into every `visual:` line ("stat keyword", "takeaway keyword") → all scenes route to self-rendered components and the requested image_style never appears; verify with pickVisualComponent over the article's scenes before spending on images (Callout rules have no trailing word boundary — "tableau" hits `table`, "climbs" hits `cli`)
- 2026-11-01 | video | pi | `--style` only stamps the in-memory article, so any storyboard re-derive silently reverts the theme to paper-light; write `theme:` into article.md frontmatter to make it durable
- 2026-11-01 | video | pi | The v0.12 Pillow text-overlay pass bakes a key-info banner (headline + narration first sentence) over every image scene; with no `visual.props.text_overlay` the headline IS the burned caption label, so the frame prints that line twice — current house style across all shipped projects
- 2026-11-01 | video | pi | `video review` was unusable for draft projects on three counts: hardcoded `script.zh-CN.md`, a Zod schema that contradicted the newer review prompt (bare enums vs {status,evidence,recommendation}), and a silent 4000-char artifact truncation that made the judge file the truncation itself as a critical defect; fixed (language from the project, schema aligned to the prompt, artifacts passed whole with a marked cap, fallback-provider repair turn)
- 2026-11-01 | video | pi | Bilibili returns code 137022 "投稿过于频繁" for account-level submission throttling — the check happens BEFORE the file transfer, so retries are cheap, but a shared account (multiple concurrent sessions) means one submission window and a per-video queue; back off 45-60min and retry every 12-15min rather than hammering
- 2026-11-04 | laptop-admin + software-maintenance | Codex — updated agent runtimes, OpenCode plugin, shared skills and checked VS Code extensions; npm audit surfaced 4 high dependency advisories in @opencode-ai/plugin 1.19.5
| 2026-11-06 | laptop-admin | pi |
| 2026-11-06 | software-maintenance | pi |
- 2026-11-06 | brainstorming + clear-technical-communication | Codex — consolidated the App-entrypoint and Feature discussions into a general-audience Chinese article; reframed App Intents as one example of capability-oriented design
- 2026-11-06 | brainstorming + clear-technical-communication | Codex — restored original app-disappearance article and split the capability-oriented design discussion into a separate article at user direction

- 2026-11-13 | laptop-admin | pi — inspected disk, caches, and Docker storage; cleanup awaiting confirmation
- 2026-11-13 | software-maintenance | pi — ran brew update and brew upgrade; verified no outdated packages, including greedy casks

- 2026-11-13 | laptop-admin | pi — confirmed cleanup removed selected uv/npm/OpenCode/updater caches; measured 4.48 GiB free-space gain; Docker empty
- 2026-11-13 | software-maintenance | pi — brew cleanup completed successfully after user confirmation
- 2026-11-15 | video | pi — drafted + rendered "AI浪潮与结构性失业" (94.5/100 grade A); fixed BGM loop (bgm_tracks) and bed level (bgm_attenuation_db) after measuring a 283s music cutoff and an inaudible quiet_master bed
- 2026-11-15 | video | pi — uploaded zh + en "AI浪潮与结构性失业" to YouTube (private); MiniMax TTS quota exhausted → en used Edge fallback per repo convention
- 2026-11-15 | video | pi — uploaded zh (BV1u5Wf63Egs) + en standalone (BV1uGWf6kEYq) "AI浪潮与结构性失业" to bilibili via scripts/bilibili-upload.py
- 2026-11-18 | brainstorming | omp — produced verified-fresh 5-topic military/AI backlog; keyword-scanned projects/*/article.md to exclude overlap; design doc committed (1c6ee06)
- 2026-11-19 | karpathy-engineer, tdd | omp — implemented video backlog feature (BL-01..08, commit 4f148ae): store/overlap/commands/pick-flow + 4 fanned-out modules; 93 new tests, full cli suite green (NO_COLOR env artifact excluded); vertical slices + house test conventions from bilibili-command
- 2026-11-19 | karpathy-engineer, tdd | omp — built video backlog auto (commit ffad799): quota/idle/lock trigger + 4-stage zh/en pipeline + hourly launchd; 21 new tests; real-repo dry-run verified trigger picks judge #1

- 2026-11-20 | laptop-admin | pi — inspected disk/cache and Docker usage; completed requested Homebrew upgrades and cleanup; requested confirmation for additional cache deletion
- 2026-11-20 | software-maintenance | pi — upgraded Notion 7.44.0→7.44.1 and Orca 1.4.265→1.4.266; verified brew outdated and cleanup dry-run empty
- 2026-11-21 | laptop-admin | Codex (Orca) — removed retired integrations and shared-hub references after backing up affected files.
- 2026-11-21 | video | Codex (Orca) — redesigned backlog judge caching as one fingerprint-validated rolling snapshot; updated the project lifecycle docs.
- 2026-11-25 | code-review, video | Codex (Orca) — reviewed pipeline concurrency, render caching, YAML repair, and run telemetry.
- 2026-11-25 | brainstorming, diagnose, karpathy-engineer, video | Codex (Orca) — fixed pipeline review findings and verified the full suite.
- 2026-11-26 | video, laptop-admin | Codex (Orca) — verified Synesthesia asset removal and checked local audio configs, mix records, and app locations.
- 2026-11-26 | video | Codex (Orca) — remixed and republished six YouTube editions with the original instrumental, verified public replacements, and made superseded uploads private.
- 2026-11-26 | video | omp (Orca) — drafted 全麻醒来的还是你-那么传送之后呢 from docs/draft through the video-ask gate (480 s, flat-vector, Gymnopedie No. 3); stopped at the human storyboard gate.
- 2026-11-26 | video | omp (Orca) — produced the four default editions of 全麻醒来的还是你-那么传送之后呢 (zh/en landscape, zh/en Shorts uploaded private); switched archive-picture retrieval off after 10 of 42 frames came back as photos.
- 2026-11-26 | video | omp (Orca) — published 全麻醒来的还是你-那么传送之后呢 (YouTube zh+en, bilibili zh+en; Douyin packaged only, no token); verified visibility from outside after uploads flipped public without agent action.
- 2026-11-26 | video | omp (Orca) — ran `video backlog judge` (87 open entries, GLM, evidence 2026-11-26 analytics); compared with the 08:07 MiniMax snapshot.
- 2026-11-26 | video | Codex (Orca) — fetched current channel analytics and compared military reach and interactions by platform and format.
- 2026-11-26 | video | Codex (Orca) — traced the image prompt cache and counted workspace entries.
- 2026-11-26 | video, laptop-admin | Codex (Orca) — traced stale Laya Codex hooks and MCP entries after repository removal.
- 2026-11-26 | video | omp (Orca) — added the anti-AI-flavor rules to the drafter prompt, both channel profiles and the translation prompt; re-recorded the three drifted golden snapshots.
- 2026-11-27 | video, brainstorming, karpathy-engineer | Codex (Orca) — implemented and verified OpenAI-first fresh draft routing with existing review and revision behavior.
- 2026-11-27 | video, imagegen | Codex (Orca) — created three character turnarounds for The Last Leaf and tested a two-character story image with both references.
- 2026-11-27 | video, system-design, brainstorming, karpathy-engineer, docs-first | Codex (Orca) — decoupled reusable actor assets from story roles and verified pinned image reuse through two live OpenAI renders.

- 2026-11-27 | laptop-admin, software-maintenance | pi — updated Homebrew and Orca, ran brew cleanup, inspected laptop caches and empty OrbStack Docker storage; awaiting targeted cache-deletion approval.
- 2026-11-27 | laptop-admin, software-maintenance | pi — after explicit approval, emptied seven fixed cache directories; verified no errors and 3.21 GiB reclaimed; preserved models, browser data, projects, and Docker storage.
- 2026-11-27 | video | omp (Orca) — removed translationese from the EN edition: no-translationese rules in the translate prompt plus a native-prose rewrite pass over the narration and the prose; verified live on the shipped film's 42 English narrations.
| 2026-11-28 | system-design | omp | 思考量爆炸的根因设计：实测 A/B + 方案对比 + 竖切验证 |
| 2026-11-29 | quality-verification | pi |
| 2026-11-29 | brainstorming | Codex |
| 2026-11-29 | system-design | Codex |
| 2026-11-29 | clear-technical-communication | Codex |
| 2026-11-29 | discernment-nudge | Codex |
| 2026-11-29 | video | Codex |
| 2026-11-29 | docs-first | Codex |
| 2026-11-29 | doc-templates | Codex |
| 2026-11-30 | video | Codex |
| 2026-11-30 | brainstorming | Codex |
| 2026-11-30 | shot-composition | Codex |
| 2026-11-30 | video | Codex |
| 2026-12-04 | video | omp |
| 2026-12-04 | laptop-admin | pi |
| 2026-12-04 | software-maintenance | pi |
| 2026-12-05 | software-maintenance | omp |
2026-12-05 | video | omp | draft→make→translate→vertical→shorts→publish for 无摩擦快乐和真正的休息
2026-12-05 | video | omp | retention profile + 四种疲劳 shorts ×4 (voicebox fallback on quota exhaustion)
2026-12-05 | video | omp
2026-12-06 | video | omp | 《我们选择的道路》重制：角色形象+中英文音色同档同定（character.yaml voice 段）；voice-cast 阶段改为档案音色优先（minimax/edge 路由）
2026-12-06 | code-review | omp | 今日 11 提交双轴复盘（Standards+Spec 并行 reviewer）；判定 REQUEST_CHANGES，High=FileTree 覆盖 newest-first 排序
2026-12-06 | video | omp | 《五月是个结婚月》Cloudflare MiniMax speech-2.8-hd 重配音：Workers AI 端点 63 段 49s，mlx-whisper 词级对齐替代 Edge 时间戳，static_edit.py+verify.py 全链重跑
2026-12-07 | video | omp | 《五月是个结婚月》英文版（Gutenberg 原文逐镜删节+Edge en 档案音色）+ zh/en 竖版 Short（9:16 裁切精剪）+ 四平台发布（YouTube 私有×4、B 站投稿、知乎手动包）
| 2026-12-07 | video | omp | 小说改编两道审批门（kind: novel）：script-review 原文对照 + characters 人物定妆，backlog record 盖回执、status 显示闸门、make 缺回执拒绝（exit 2）、auto 起草后即停 |
| 2026-12-08 | video | omp | 8 项目收尾（record receipts + closed + backlog sync + 删目录）；夜间 auto make-zh 连败根因：MiniMax envelope 1002（RPM）走 HTTP 200、withRetry 不可见——image-01/H3 客户端补 rate-limit 退避重试 |
| 2026-12-11 | laptop-admin | pi | macOS cache inventory and OrbStack status |
| 2026-12-11 | software-maintenance | pi | Homebrew update, upgrade, and cleanup |
| 2026-12-12 | laptop-admin | pi | Hub AGENTS.md Part 1 gained Rule 18 (state goal and check before multi-step work) and Rule 19 (skills load on demand); propagated to opencode/copilot Major role files, i-have-adhd copies, and skill-lock hashes |
| 2026-12-12 | video, skill-wiki | pi | B 站自动投稿修复：PAT-20261212-duplicate-uploader-before-grep 记录（SKILL/CLI 文本误导源已修） |
//
| 2026-12-13 | video | omp | 李世民 film: review warns → overlay adaptive-ink + viewport-canvas fix (scripts/pillow-text-overlay.py), restored zh picture set from en copies, 4-version delivery + publish |
| 2026-12-15 | laptop-admin | omp (cf install + Cloudflare deploy path) |
| 2026-12-18 | diagnose | Codex | ai-video-factory: reproduced fast-check 5 missing default export; migrated test imports to namespace imports |
| 2026-12-18 | video, fiction-adaptation | Codex | 长须国：卷十四底本核对、18镜中文脚本与原文对照HTML，待脚本审批 |
| 2026-12-18 | video | Codex | 长须国脚本通过后定妆：9组三向参考、12条中英候选试声及离线人物审批页；人物闸门待审 |
| 2026-12-18 | video | Codex | 长须国人物通过后生成首帧10/18；Minimax冷却后仍Token Plan 429、Cloudflare402，已保存进度页与恢复位置 |
| 2026-12-19 | video, fiction-adaptation | Codex | 长须国首帧获批后中文粗剪：六声部、18镜、两处揭晓字幕分段对齐；3分16秒审片页，QA零问题，待人工审听 |
| 2026-12-19 | video, fiction-adaptation | Codex | 长须国粗剪获批后精剪：H3补14/18镜揭晓插画、二胡衬底、四秒收尾，3分20秒；边界相邻帧与QA、浏览器通过，待精剪验收 |
| 2026-12-19 | video | Codex | 长须国精剪v2：复现并修复1/15360与1/90000片段拼接导致末镜视频轨缩短；统一6001帧30fps重编码，配乐再低4dB，连续播放至ended及197秒实际视频帧验证通过 |
| 2026-12-19 | video, fiction-adaptation, orca-cli | Codex | 长须国中文v2获批后英文/Shorts：完成18镜英文源与9张原生竖图，MiniMax窗口0%阻塞TTS和余图；建立额度预检与Orca现有工作区条件续作，预计10:01UTC恢复，未称衍生成片已完成 |
| 2026-12-19 | karpathy-engineer | Codex | Rename credits and test missing-session refresh |
| 2026-12-19 | diagnose | Codex | Reproduce early credits login close and test confirmation timeout |
| 2026-12-19 | diagnose | Codex | Verify BigModel Coding Plan quotas against browser and replace 404 probes |
| 2026-12-19 | karpathy-engineer | Codex | Verify Gemini monthly totals against AI Studio in credits |
| 2026-12-19 | karpathy-engineer | Codex | Verify Gemini prepaid balance in embedded Payments panel |
| 2026-12-19 | karpathy-engineer | Codex | Limit Gemini output to balance and monthly spend |
| 2026-12-19 | diagnose | Codex | Verify OpenAI 401 reason without logging credentials |
| 2026-12-19 | karpathy-engineer, openai-docs | Codex | Verify OpenAI balance and organization spend in Chrome and check Costs API |
| 2026-12-19 | video | pi | Draft 说书人传统 on DeepSeek V4.1 Flash (LL_CONFIG override, MiniMax judge) |
| 2026-12-19 | video, skill-wiki | Codex | 将说书技巧编入未来视频规则与实际 prompts；保留既有项目，离线验证通过，后续新片试听待验证 |
| 2026-12-19 | video | Codex | 制作21秒原有/新规则停顿对照，复用同批干声且不改既有项目，含43秒连听版；试听结论待用户反馈 |
| 2026-12-19 | video | Codex | 同底本分别用Git旧版和工作区新版draft prompts起草，MiniMax-M3各修订一次后独立TTS合成23.5/22.5秒；原项目未改，试听结论待用户反馈 |
| 2026-12-19 | video, skill-wiki | Codex | 记录新版音频获批与后续默认执行；已完成和已审批内容不回改 |
| 2026-12-19 | brainstorming | omp | Obsidian vault: privacy scrub from public repo, private sync repo, restructure, templates+plugins |
| 2026-12-21 | video | omp | 观看数据分析(2026-12-21)+竖横配对 → backlog 清理(drop 7 条 judge 判重+harvest 补缺口)+制作/发布规则写入 SKILL.md 与 lifecycle |
| 2026-12-26 | skill-creator | omp | ai-video-factory: 新增项目级 skill `sound-design`（去旋律化拟音驱动 Cue Sheet）；落地配方经真实混音器 mixProject 实测，video SKILL.md 加路由指针 |
| 2026-12-28 | video | omp | 大地靠谁托着 收尾：recordLinks 4 lane 入账＋closed 归档＋v2 完播模型落档＋SKILL 新规（article.md 落盘即给完播率估计） |
| 2026-12-28 | sound-design, video | omp | 影子项目：BGM 确认＋音效三档方案（cue sheet 交付），用户选 A 维持 whoosh-only；backlog record 裸语法实测（不收 --note/--by，只收 --kind/--defect/--status） |
| 2026-12-28 | system-design | omp | ai-video-factory: 配额受限下的起草/评估/恢复优先级设计（draft lane 与 make lane 拆分、eval 块、恢复队列） |
2026-12-28 | laptop-admin | omp | principles added to AGENTS.md Part 1
| 2026-12-29 | video | omp | 完播带外首证（红线-11pp/山月记-12.5pp）→ draft-article.md 三条硬规则（尾部议论≤1场40字/引文不进旁白/中段递进/字数下三分之一）+ SKILL.md 规则 + 12-29 report |
| 2026-12-30 | brainstorming | omp | fabula v0.2 Script Critic 阶段：阻塞门禁+异族模型强制+digest 陈旧性检查，设计获批后实现 |
