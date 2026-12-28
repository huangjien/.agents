# Skill Impact — audit trail of skill edits

Every skill edit compiled from wiki patterns is recorded here: target,
motivating patterns, unified diff, validation plan, and outcome
(accepted/rejected). A rejected edit is reverted in the skill using the
recorded diff; the wiki itself is never rolled back.

---

## #1 — 2026-09-06 — write-a-skill: add name==directory rule

- **Motivated by:** PAT-20260906-skill-name-dir-mismatch
- **Change:** add a rule to the "Draft the skill" step and the Skill
  Structure notes requiring frontmatter `name` to equal the directory
  name, since VS Code's loader silently drops mismatches.

```diff
 2. **Draft the skill** - create:
    - SKILL.md with concise instructions
+   - YAML frontmatter whose `name:` is byte-identical to the directory name — VS Code Copilot silently drops the skill otherwise
    - Additional reference files if content exceeds 500 lines

 ## Review Checklist
 - [ ] Description includes triggers ("Use when...")
+- [ ] Frontmatter `name:` byte-identical to directory name
 - [ ] SKILL.md under 100 lines
```

- **Validation plan:** rule already validated during the 2026-09-06
  migration (three skills failed to load until renamed / given
  frontmatter; all 35 load after the fix).
- **Outcome:** accepted (2026-09-06)

## #2 — 2026-09-19 — workspace/website/.agents/skills: symlink 3 Vercel duplicates

- **Motivated by:** PAT-20260919-skill-duplication-drift
- **Change:** replace three byte-identical skill copies in
  `/Users/huangjien/workspace/website/.agents/skills/` with symlinks to
  the global hub at `~/.agents/skills/`, so any future edit propagates
  automatically and the global copy stays canonical. Backups kept as
  `<skill>.bak-YYYYMMDD-HHMMSS` until verified on real task loads.

| Old (copy) | New (symlink) |
| --- | --- |
| `vercel-composition-patterns/` | `vercel-composition-patterns -> ~/.agents/skills/vercel-composition-patterns` |
| `vercel-react-best-practices/` | `vercel-react-best-practices -> ~/.agents/skills/vercel-react-best-practices` |
| `web-design-guidelines/` | `web-design-guidelines -> ~/.agents/skills/web-design-guidelines` |

- **Validation plan:** next React/Next.js task on this project should
  load exactly one copy of each skill (no `diff` noise); if the
  skill-wiki lookup shows the project copy and global copy diverging in
  a future session, the symlink silently broke and the wiki should be
  patched to recommend a Makefile / cron `diff -rq` audit.
- **Outcome:** accepted (2026-09-19)

## #3 — 2026-10-26 — video: channel profiles are the narrative-grammar extension point

- **Motivated by:** PAT-20261026-channel-profile-grammar-block
- **Change:** one atomic insertion into
  `~/workspace/ai-video-factory/.agents/skills/video/SKILL.md` (the
  `~/.agents/skills/video` copy is a symlink to it), between the command
  table's closing line and "### Visual components". Also bumps the
  frontmatter `last_reviewed` to 2026-10-26. Adds an 8-line subsection:
  profile block PAIRS under `packages/prompts/prompts/` are the zero-code
  extension point for cross-video story grammar; judge criteria stay in
  the profile's review block (scoped, regeneration-coupled cost);
  story-shape changes never touch storyboard generation; pin with
  `toContain` tests, `pnpm build`, smoke `video prompts show`.

```diff
--- a/.agents/skills/video/SKILL.md
+++ b/.agents/skills/video/SKILL.md
@@ frontmatter @@
-  last_reviewed: 2026-10-17
+  last_reviewed: 2026-10-26
@@ after "Every command accepts `--cwd <dir>` … updates `state.yaml`." @@
+### Channel profiles are the narrative-grammar extension point (zero code)
+
+Cross-video story grammar — narrator voice, pacing, arc, plot engine —
+extends via channel-profile prompt block PAIRS in `packages/prompts/prompts/`:
+`draft-<profile>.md` (drafter rules) + `review-<profile>.md` (judge
+criteria), appended only when the article declares the profile. Zero
+TypeScript. Rules: judge criteria live in the profile's review block, never
+the global judge prompt (findings cost regeneration cycles — scope them);
+story-shape changes never touch storyboard generation (`article.md` is the
+source of truth, the storyboard re-derives); keep vocabulary consistent
+with published films (the seven plot engines in `chinese-storybook` reuse
+the naming from `projects/故事的7种基本情节`). Workflow: edit the pair → pin
+new content with `toContain` tests in
+`packages/draft/src/channel-profile.test.ts` → `pnpm build` → smoke
+`video prompts show <block>`.
+
```

- **Validation plan:** next channel-profile change (new profile, arc or
  engine edit, or a story-channel draft) should be doable as a prompt-pair
  edit with no TypeScript; the session doing it should find the rule in
  the video skill and not re-derive the mechanism from source. If a
  future session instead reaches for the global draft prompt or the
  storyboard generator, the span is misplaced or too weak — refine rather
  than revert.
- **Outcome:** pending

## 2026-12-19 — video: future narrative performance

- **Target:** video (local_only), SKILL.md and one on-demand reference.
- **Motivation:** PAT-20261219-narrative-performance-future-only; explicit user request, not empirical promotion.
- **Proposed diff (recorded before applying):**

```diff
--- a/.agents/skills/video/SKILL.md
+++ b/.agents/skills/video/SKILL.md
@@ -4,13 +4,16 @@
 metadata:
   author: local
   source: internal://~/workspace/ai-video-factory
-  last_reviewed: 2026-12-14
+  last_reviewed: 2026-12-19
   local_only: true
 ---
 
 # AI Video Factory
 
 ## Core principles and decision rules
+
+- 新规则默认用于今后新制作的内容。不得为采用新技巧而回改、重生成或重新审批已完成、已发布或已通过审批的内容；只有用户明确要求修改的范围才可重开。既定人物、音色和风格继续有效。
+- 起草故事、分配角色配音、翻译或安排剪辑节奏时，读[叙事表演与节奏](references/narrative-performance.md)：用称谓、稳定口吻和音色辨清角色；按情节安排停顿；压缩时保住因果与揭晓。
 
 - `article.md` and `audio-config.yaml` are the human-editable sources. Treat storyboards and render outputs as derived; edit the source and regenerate derived files.
 - 文学作品先核对底本。同语种使用原著，跨语种优先使用经核实且可使用的目标语译著。找不到合适的译著时，直接依据原著自译，并标注自译。保留原著或所选译著的对白、叙述语气和揭晓顺序。篇幅有限时优先删节，保留人物口吻和关键段落。在 `article.md` 记录作者、书名、版本、译者（如有）和出处。
--- /dev/null
+++ b/.agents/skills/video/references/narrative-performance.md
@@ -0,0 +1,50 @@
+# 叙事表演与节奏
+
+## 适用范围
+
+用于今后新制作的故事内容；知识类视频只采用与题材相符的口语和节奏技巧。
+新规则本身不构成修改既有项目的授权。已完成、已发布、已审批的内容保持原样，
+不批量补标、不重跑生成、不为采用技巧重新审批。用户明确要求的修改只限指定范围。
+保留用户选定的叙述方式、人物、音色和美术风格。
+
+## 听清谁在说话
+
+- 角色首次开口、久未出现后回归、换场或称谓相近时，用自然的称谓或引语前导交代说话人。
+  对话已清楚时不必每句重复“某某说”；不能只靠画面或音色猜身份。
+- 角色辨识来自称谓、原有用词习惯、语速和音色共同配合。保持同一角色的稳定口吻，
+  情绪变化不等于新增角色或换音色。不强制单人分饰，也不强制所有视频用多角色配音。
+- 忠实保留底本的对白、叙述视角与语气。不得为了辨识度新造口头禅、脏话、方言、
+  定场诗或评判。旁白的态度来自措辞与节奏，不擅加道德总结或观众反应。
+
+## 让停顿承担任务
+
+区分换人前的交接停顿、理解信息的消化停顿、揭晓前的悬念停顿和结尾画面的余韵。
+按实际朗读试听决定位置与长度，不把每句统一加半秒当作表演设计。
+例如“他抬头一看”可以给听众留出想象，但身份揭晓前，字幕、首帧和镜头也不能先泄底。
+
+借鉴醒木的段落标记功能：必要时通过停顿、切镜或音乐退让完成段落收束，
+不默认加入醒木、重击、转场音效；安静也可完成收束。
+音乐不能盖住角色切换和关键对白，尊重已选音色与混音意图。
+
+## 有话则长，无话则短
+
+将篇幅与镜头留给承诺、条件、选择、行动、因果转折和最后兑现。
+压缩时先删重复解释与无关路程，不为平均镜长删掉必要的说话人提示、关键原著对白或因果桥梁。
+短视频也沿用原作的揭晓顺序，保留一个能独立听懂的情节单元。
+
+## 制作提示表与落地
+
+为新稿在制作备注中记录关键节拍；备注不进入朗读正文，也不新增未经 schema 支持的字段。
+只记录有明确作用的节拍，无需给每句标注：
+
+| 镜号 / 台词锚点 | 说话人 / 口吻依据 | 停顿目的 | 画面、字幕、音乐配合 | 实施与试听结果 |
+| --- | --- | --- | --- | --- |
+| 某镜“他抬头一看”之后 | 旁白，沿用既定音色 | 留出想象后再揭晓 | 揭晓前不出身份字幕或画面 | 剪辑落实后记录实际时长 |
+
+- 镜头边界可按项目已支持的 `lead_in_sec`、`hold_after_sec` 实施；遵守取值范围并核对最终时间线。
+  镜内节拍由可用的配音分段或剪辑实现，不能假定 TTS 会执行任意括号提示或未支持的元数据。
+- `pause_between_sentences_sec` 是全局句间隔，不承担逐节拍设计；不得用全局加长来填满时长。
+- 翻译保留说话人提示、角色口吻与停顿的叙事目的。按目标语实际语音重新试听；
+  不为复制中文的秒数改动已锁定的镜头。确需改时间线时按明确授权范围处理。
+- 新稿审阅先检查去掉画面后能否辨清人物与因果，再核对揭晓顺序；配音后试听关键交接与停顿。
+  文本审稿不能声称已经验证音频听感。未来首次应用时记录听感问题，再调整规则。
```

- **Validation plan:** offline prompt loading, existing scoped tests, build,
  prompt-envelope checks; verify all projects remain unchanged. On the next
  new story, review speaker clarity, causal beats and reveal alignment, then
  listen to handoffs/pauses after synthesis within that project's authorization.
- **Outcome:** offline validation passed: build; 212 existing scoped tests;
  9 structural prompt-eval cases; CLI prompt loading and unchanged template
  variables; formatting and diff checks. All 1,677 existing project files
  retained their sizes and mtimes, with no additions/deletions. Listening
  quality is unmeasured and remains pending on a future authorized production.

- **2026-12-19 follow-up experiment:** user requested actual old/new prompt
  generations after a pause-only sample. Same source brief and settings; old
  draft prompts from Git HEAD versus updated working files; MiniMax-M3,
  one identical budget revision per arm; new speech-2.8-hd syntheses at
  23.5/22.5 seconds using the same narrator voice. No manual text or pause
  edits; level matching only. Evidence: ai-video-factory/output/
  narrative-prompts-ab-20261219/. Covers drafting to single-narrator speech,
  not translation/casting prompts. Human listening verdict remains pending;
  no claim of general quality improvement.

## 2026-12-19 — video: user accepts new prompts for future videos

- **Target:** video; one policy bullet.
- **Motivation:** PAT-20261219-narrative-performance-future-only.
- **User verdict:** “新版通过，以后的视频按新规则执行，已完成的不改。”
- **Diff recorded before applying:**

```diff
--- a/.agents/skills/video/SKILL.md
+++ b/.agents/skills/video/SKILL.md
@@ -12,7 +12,7 @@
 
 ## Core principles and decision rules
 
-- 新规则默认用于今后新制作的内容。不得为采用新技巧而回改、重生成或重新审批已完成、已发布或已通过审批的内容；只有用户明确要求修改的范围才可重开。既定人物、音色和风格继续有效。
+- 后续视频采用本次新版叙事规则（2026-12-19 用户通过新旧 prompts 音频对照并确认）。仅用于今后新制作的内容；不得为采用新技巧而回改、重生成或重新审批已完成、已发布或已通过审批的内容。只有用户明确要求修改的范围才可重开，既定人物、音色和风格继续有效。
 - 起草故事、分配角色配音、翻译或安排剪辑节奏时，读[叙事表演与节奏](references/narrative-performance.md)：用称谓、稳定口吻和音色辨清角色；按情节安排停顿；压缩时保住因果与揭晓。
 
 - `article.md` and `audio-config.yaml` are the human-editable sources. Treat storyboards and render outputs as derived; edit the source and regenerate derived files.
```

- **Validation plan:** confirm future-only wording, preserve all sample audio and project files, run formatting/diff checks. This records the user's acceptance of one audio sample, not statistical proof of general improvement.
- **Outcome:** user approved the new-prompt sample and future use. Formatting and diff checks passed; all 1,677 existing project files retain their sizes and mtimes. No existing audio was written. Wider production quality remains subject to normal project review.
