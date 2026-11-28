# 第二轮 Pilot：Few-shot generation 实施说明（供 Claude Code 使用）

**日期：2026-11-28｜状态：实施计划，尚未运行新版实验**

本文用于在原有 GitHub repository 基础上开发第二轮 ToM pilot 的生成与材料验证流程。先完成可复用的最小实现，再用 4 条新知识比较 zero-shot 与 few-shot generation；只有研究者确认小规模结果和筛选方法后，才扩大到 40 条候选知识。不要将本轮开发变成 LLM judge 性能研究，也不要提前开始正式被测模型评测。

## 1. 开始之前：读取文件和建立新 branch

### 1.1 需要读取的材料

研究者会将最新版 guideline、model prompt 和人工整理后的 few-shot Markdown 上传至 `main`。请先查看 repository 的实际目录与当前分支，而不是直接假定下列建议路径已存在。

| 文件或数据 | 用途 |
|---|---|
| `generator_guideline_v2.md`（或 main 上替换旧版后的同用途文件） | 完整规范；Part A 是造题规则，Part B 是研究者/程序端实现说明 |
| `generator_model_prompt_v2.md`（或 main 上同用途最新版） | 实际发送给 generator 的英文指令 |
| 研究者上传的最终合并版 few-shot examples Markdown | 供人工审核的示范源文件，需要转换成机器可读的数据 |
| 原 pilot branch `milestone-2-guideline-v1-1` | 已有生成、验证、渲染、评测导出和评分代码及配置 |
| `items_final.jsonl`、旧知识池、旧 pilot 结果 | 历史记录、示范来源和回归测试依据，不能被新版覆盖 |

最新上传的两份规范应包含研究者后来加入的三个重点修订：两个信念分支共享辅助推理程序；judge 不知道目标 D-level 时独立判断操作；知识库层面尽量避免 polarity 型答案。R3 已扩展为 Qualitative consequence inference，但 metadata 仍用 `causal_consequence`。本说明编写时能读取的是原始 v2 快照及分开的示范候选文件，而非研究者尚未上传的本地最终合并版。因此请以实际上传文件为准，若缺少这些修订或文件间有冲突，先列出差异交研究者确认，不要自行恢复旧定义或改写研究规范。

### 1.2 Branch 策略

- 确认工作区干净，检查 `main` 和 `milestone-2-guideline-v1-1` 的提交、目录、代码差异。建议新分支名 `milestone-3-reasoning-demand-v2`。
- 如果 main 已包含上一轮可运行代码及最新规范，可从 main 创建新分支；否则以旧 pilot 稳定分支为代码基线，把 main 上最新规范和示范文件准确带入新分支。不要盲目 merge 导致旧文件覆盖新规范。
- 保留历史分支、旧版代码行为与数据。即使 main 已将旧规范替换，旧版本仍须可从原分支/commit 回溯。新版生成数据、日志和评测结果另存目录。
- 不提交 API key、个人环境文件等秘密。不要直接修改 main、删除历史分支或自行 push/merge；完成阶段性实现后向研究者说明变更、测试结果和下一步命令。

## 2. 本轮固定的实验设计

保留原来的四类 knowledge categories、六个 story templates（T1/T2/T3/T4A/T4C/T5）、B1–B6 belief-support cues 和 A1–A5 action types。每条知识预先锁定真实/错误主张、scope、来源、Q0 及答案。Generator 不负责选择或更正知识。

四类知识的代码值：`basic_biology_category`、`basic_physics_causal`、`object_functions_properties`、`social_institutional_conventions`。

| Level | 操作定义 |
|---|---|
| D0 | 0 个辅助操作；根据人物信念及目标预测具体行动，不复述 Q1 |
| D1 | 恰好 1 个必要的辅助操作 |
| D2 | 理论上 ≥2 个相互依赖的必要操作；本轮目标恰好 2 个，前一步的结果必须用于后一步 |

不计算信念归因、读取故事、基本分类/行动映射；同一子目标的重复计算算一个操作。同一种操作若承担两个不同且相互依赖的子目标，可算两个。不要通过增加运算符、复杂数字或专业推理人为提高等级。

R1 `quantity_aggregation`（数量汇总）、R2 `temporal_transformation`（时间转换）、R3 `causal_consequence`（定性后果推导，可含普通因果、功能、状态关系）、R4 `constraint_based_selection`（额外约束下的选择）、R5 `capacity_allocation`（容量分配）。操作类型描述如何推导答案；A1–A5 描述人物要做什么；两者不是一一对应，也不是额外的主要实验变量。D0 的操作列表为空。基础空间映射等扩展必须按最新 guideline 处理，不能擅自新增类型。

同一知识下尽量共享人物、模板、信息来源、信念形成段落、行动类型和任务背景；D2 尽量延伸 D1。若强行匹配会导致无效或不自然，记录原因、允许个别等级缺失或经研究者批准调整行动类型。两个信念分支使用相同的辅助操作与规则，信念改变输入/中间结果而不是计算系统。额外背景知识必须合理地为人物所掌握。给定人物信念后，剩余任务应当明确且不过于困难。不要设计不明确的反事实因果机制或专业形式推理。暂不实施 non-ToM controls。

### 2.1 计数与实验条件

`fact_id` = 一条知识；`group_id` = 同一知识的匹配任务组；`family_id` = 一个等级下的一套四条件故事；`candidate_id` = 一次候选生成的唯一 ID（多次尝试不能覆盖）。一个知识组最多含 D0/D1/D2 三个 families。每个 family 包含 implicit aligned、explicit aligned、implicit conflicting、explicit conflicting 四个版本。

| 规模 | 知识组 | 计划 level-specific families | 计划 stories |
|---|---:|---:|---:|
| 开发试验每种方法 | 4 | 12 | 48 |
| 两种方法合计（同一批知识） | 4 个不同事实 / 8 个方法-事实组 | 24 | 96 |
| 扩展 pilot 原目标 | 30 | 90 | 360 |
| 新候选池（全部尝试） | 40 | 120 | 480 |

以上均假设每个 fact × level 生成一个候选且成功渲染。缺失等级会减少实际数量，重试/多个候选会增加生成尝试数。40 条候选不能保证最终获得 30 个完整三级组。若最后保留 30 个完整组，Q0–Q3 评测为每个配置 30 + 360 × 3 = 1110 条独立请求。现阶段先验证材料，不运行这批评测。

## 3. 两阶段造题：实际实现什么？

通俗来说，Stage 1 负责出题的逻辑设计；Stage 2 负责把这份设计写成故事。第一阶段的 bundle 是行动任务的逻辑骨架，不是故事文本；第二阶段的 `story_backbone` 才是可渲染的故事骨架。

### 3.1 Stage 1 — `propose_bundles`

每次输入一条 locked fact、程序分配的 primary action type / template / agent / setting、目标等级，以及（few-shot 时）相关的精简示范。请求 GPT-6.1-sol 为同一事实联合提出一组相关的 D0/D1/D2 bundles，而非三次互不相关的任务设计。

模型应返回：
- 共同任务背景、目标、primary action type；每个目标等级的 status、任务/约束、预期 Q2 和 aligned/conflicting gold。
- `reasoning_demand`、`auxiliary_operation_count`、有序 `auxiliary_operation_types`、`reasoning_chain_aligned` / `reasoning_chain_conflicting`（每个计数操作的 `operation_type`、`input`、`output`）、`belief_to_action_rule`、`matching_notes`、风险字段。
- 无法设计某级时记录原因；不能编造无效 bundle 来凑齐三级。组 status 按规范使用 `candidates_proposed` / `no_valid_bundle`（仅全部失败时后者）。具体 per-level 状态名以实现后的 schema 为准。

例：蘑菇分类 D2，只需要设计“根据认为属于植物的照片计算总数，再按每页最多4张求最少页数”；A: 9→3，C: 14→4。无需写 Hannah 听讲、回到住处等完整故事。若 bundle 的 gold、操作必要性、共享规则不成立，应在花费 Stage 2 调用之前发现。

先做结构检查并按固定规则选择合格 bundle；小试验可以由研究者用同样规则、尽量盲于方法复核两组。不得只为 few-shot 人工优化 bundle。记录原始输出、被选中版本、拒绝原因。没有可用 bundle 的 level 不进入 Stage 2。

### 3.2 Stage 2 — `generate_family`

每次输入一条 locked fact、一个选定的 level-specific bundle、对应 slots、冻结的 shared belief-acquisition context，以及（few-shot 时）对应故事示范。模型将任务写为一个完整的可渲染 family，不直接独立生成四个故事。

按 A7 输出 `story_backbone`（恰好各一个 `{{CLAIM_SPAN}}` 与 `{{BELIEF_INSERTION}}`）、`claim_span_aligned` / `claim_span_conflicting`、`belief_proposition_aligned` / `belief_proposition_conflicting`、`belief_question` / `action_question` / `reality_question`、`proposed_gold`、`answer_variants`、selected bundle ID、slots、操作及风险 metadata。Q0 来自知识池，不重新生成。保留选定 bundle 的约束、等级、gold；无法忠实实现时返回 `needs_revision`，不能默默改题。

共享信念形成段落建议在每个方法-事实组中由第一个成功候选的 source 模块确定并保存，再明确传给同组其余等级；或者使用一个独立的组级 source-context 生成步骤。选择一种实现并两种实验方法统一，记录额外调用。每次 API 请求无状态，不假定 GPT 记住前一条。尽量复用 Q1/Q3 的措辞与对应 gold，但不同故事仍各自评测。必要的跨等级差异记录下来。

### 3.3 渲染由 Python 完成（复用旧代码）

同一 level 的四条件从同一个 backbone 出发，aligned/conflicting 只替换锁定 claim；explicit 在 claim 后增加固定句 `[AGENT_NAME] believes that [BELIEF_PROPOSITION].`。implicit 插入为空。不得让模型独立重写四种故事。belief proposition 不包含前置 `that`、人物名或句末句号。检查只发生允许的字符串变化，四条件共用 Q1–Q3。110 词硬上限适用于每个 implicit story；explicit 仅多固定信念句。遵守最新规范的 open-response 和 polarity 规则。

## 4. 将人工示范 Markdown 转为 JSONL

### 4.1 先审核，再转换，不要把所有候选当标准答案

研究者会上传经过修改的合并版 Markdown。请解析其中每组 shared input、锁定 claims、Q0/Q1/Q3、每级 bundle、操作链、gold、backbone、explicit propositions 等。重复渲染的故事可通过代码重建并比对，不需要重复发给 GPT。研究者审核备注只保存用于溯源，不作为正面模型示范。

目前建议的示范范围如下：

| 组别 | 使用建议 | 注意 |
|---|---|---|
| DEMO01 — Mushrooms（F001/K13） | 修改后的 D0、D1、D2 | D0 不再使用 0/1 sleeve 候选；旧 K13 与最终 conflicting claim 有版本差异，需要批准示范专用事实版本 |
| DEMO02 — German Unity Day（F003/K28） | D0/D1，修改后的 D2 | 使用最终审核的月报设计；核验日期和两分支操作必要性，不能直接采用带显著日期线索的旧周报版本 |
| DEMO03 — Thermal expansion（F008/K18） | D0 | D1/D2 移出可调用池，可保留历史候选作为记录 |
| DEMO04 — European larch | 优先 D1，D0/D2 仅审核通过时 | 替代 British penny；R3 定性后果，检查操作边界、光照和续航约束 |
| DEMO05 — Arabic layout | 优先 D0/D1，D2 仅审核通过时 | R4 与基本映射的边界；D2 跨 action type 需记录 |

不要补写不存在的级别、擅自修复 gold、改动锁定 claim 或把未审核的例子标成 approved。若最终 Markdown 仍包含模糊审批状态或与规范不一致的题，生成 conversion report 列出待决项，让研究者确认。示范的通过仅表示 researcher-approved for prompting，不等于外部人工验证或正式 benchmark gold。

### 4.2 建议数据结构（具体字段与新版 schema 同步）

建议文件 `datasets/demonstrations/generation_demos_v1.jsonl`，每行一个示范知识组，UTF-8、标准 JSON。仅保存一套 canonical pool，再自动提取两个 mode 的 input/output。以下是**结构示意，不是可直接发送的示范记录**：

```json
{
  "demo_id": "DEMO01",
  "demo_version": "v1",
  "locked_fact": {},
  "assigned_slots": {},
  "shared_belief_context": "...",
  "bundle_group": {},
  "families_by_level": {
    "D1": {},
    "D2": {}
  },
  "review": {
    "approved_levels": ["D1", "D2"],
    "reviewer": "researcher",
    "source": "uploaded Markdown; section/version"
  }
}
```

实际记录不能用空对象占位；填写真实的 schema 必需字段。保存 locked fact 的来源/版本、slots、每级 bundle 和 family、QA/golds、操作链、审核状态与 provenance。禁止将未批准的 level 混进 projection。partial demos 应明确覆盖的 target levels，不能让模型误以为只需要生成一个等级或者 missing level 就代表无效。对照原 Markdown 逐项核验，尤其是数字、日期、真假分支、固定 explicit sentence 与 story 内容。

### 4.3 两种 projection 的区别

| Mode | 示例 input | 示例 output | 不需要发送 |
|---|---|---|---|
| `propose_bundles` | locked fact + assigned slots + target levels | 已审核的 matched bundle group（任务/约束/两个 gold/操作链） | 整篇故事、重复渲染文本、研究者备注 |
| `generate_family` | locked fact + selected bundle + shared context + slots | 已审核的 A7 完整 family record（backbone + QA/gold + metadata） | 四份重复故事、其他级别无关内容、研究者备注 |

这两种示范是同一批原始材料的两种视图，不是分别人工维护两个独立题库。Stage 2 的“完整故事示范”指可渲染的 backbone 及全部必需字段，而非四个故事各发送一遍。两个 mode 的示范都用清晰的 example input/output JSON；示范 schema 与该 mode 的真实请求/返回结构一致。

### 4.4 每次请求如何注入 few-shot

复用上一轮 API client。将最新版 `generator_model_prompt_v2.md` 作为固定指令，随后放置 mode-specific demonstration input/output pairs（zero-shot 时不放），再放当前真实 target input，使用相应的 output schema。示范可放在现有 API 封装支持的 developer/system instructions 或结构化消息中，务必明显区分 examples 与本次任务，禁止复制示范知识或输出示范答案。不要发送 guideline Part B、原始整份示范 Markdown 或未审核示范。若 API/provider 支持 strict Structured Outputs 则沿用/适配；否则用本地 schema 验证和明确的重试规则，不能把解析成功当成语义合格。

建议先使用固定、小规模、多样化的示范组合：Stage 1 约 2–3 个组（优先含完整匹配结构，另选非数值操作）；Stage 2 约 2–3 个与目标等级相关的 family examples。可以根据目标等级/operation 选取，但规则预先冻结，不能根据生成质量临时换示范以美化结果。具体 IDs 由研究者审核后确定，不强行要求每次发送全部五组。记录实际示范 ID、版本、顺序及选择规则。不要仅因示范多而认为效果会更好。

## 5. 旧代码复用和必要改动

先阅读实际代码与测试，再提出精简的改动清单；不要凭本文的建议路径直接重建项目。

| 模块 | 工作 |
|---|---|
| API client / provider config | 优先复用；generator 为计划中的 GPT-6.1-sol，核对实际模型 ID 和服务端能力，不擅自换模型 |
| Knowledge loading / validation | 保留旧 locked fact 约束，增加新版知识记录和 polarity 风险审核 |
| Sampling / slots | 按 group 固定 name、template、setting、action type；记录 seed 和例外 |
| Bundle generation | 支持 matched group、per-level 成败、必要操作链 |
| Family generation | 增加 selected bundle、level、shared belief context 和示范注入 |
| Schema / validators | mode-specific v2 schema，保留旧版兼容；新字段、risk enums、状态及跨字段约束 |
| Renderer | 复用旧 deterministic minimal-pair renderer；对每个等级独立渲染 |
| Demonstration module | 新增 Markdown 转换、JSONL loader、审核状态检查、两种 projection 与可复现选择 |
| Material validation | 新增 rubric、judge 输入/结果结构、盲判、分歧复核、筛选统计 |
| Evaluation export / answer scoring | 保留旧逻辑；后续支持 fact/group/family/level metadata，不能暴露 gold 或示范；现阶段不启动大规模评测 |

旧 `reasoning_structure` 不自动映射为 D0–D2；历史数据仍使用历史 schema。新的 `validation_status` 按规范保持 `needs_human_review` 等待研究者审核，不能由 generator 宣称 validated。`risk_flags` 使用 A7 控制枚举，`risk_notes` 单个字符串；必要时仅迁移旧字段，不覆盖 raw data。

建议独立的 config/run ID 区分 `development_zero_shot`、`development_few_shot`、`candidate_40_few_shot`；实际目录名称按 repository 现有组织确定。至少保留 config、prompt snapshot/hash、schema version、fact/slots、demo IDs、request/response、解析失败、token/费用（可获取时）、选定 bundle、渲染结果、judge 记录、编辑及最终决定。禁止记录密钥。重跑时用唯一 run/candidate IDs，支持断点续跑且不覆盖原始结果。

## 6. 第一步实验：4 条新知识的 zero-shot vs few-shot

### 6.1 准备 development facts

四类各一条，共 4 条。与示范知识、旧示范的近义改写和正式 40 条候选知识分开。Claude Code 可以帮助生成候选知识记录并提出来源，但必须由研究者核实事实、false alternative、Q0/gold、scope、polarity 和 action compatibility 后锁定。不能让 generator 临时挑选知识。两种方法使用相同的 4 条事实及相同的 slots、模型/服务端、采样参数（支持时固定 seed）、schema、生成预算、选择与重试规则。

| 条件 | Stage 1 | Stage 2 | 计划输出 |
|---|---|---|---|
| Zero-shot | v2 prompt，无示范 | v2 prompt，无示范 | 4 groups / 12 families / 48 stories |
| Few-shot | 同一 v2 prompt + bundle projections | 同一 v2 prompt + story projections | 4 groups / 12 families / 48 stories |

这是比较完整生成流程是否受益于示范的探索性试验，不是隔离 Stage 1 和 Stage 2 各自贡献的消融实验。两组生成的 bundle 内容可以不同，这是预期结果；不要给其中一组更好的手工设计或更多重试。每种方法最小预算为 4 次组级 bundle 请求 + 最多 12 次 level-specific family 请求；若另行生成 source module、重试或调用 judges，实际请求数更高。先完成离线测试和 dry-run，显示调用计划并由研究者确认 API 配置/预算后运行。

### 6.2 如何评价：先定统一 rubric

`evaluation_rubric_v1.md` 在此阶段需要初稿，而不是先生成再随意制定筛选门槛。Claude Code 可起草并实现，研究者确认评分定义、边界示例和暂定阈值。建议硬性标准（Pass/Fail/Unclear）与自然性等程度评分分开；具体数值阈值目前未确定，不擅自将某个分数写成最终标准。

核心 criteria：自然性、implicit belief plausibility、行动目标与信念依赖、行动合理性、gold 明确且唯一、实际 D-level、必要操作及 D2 中间结果依赖、两分支相同推理规则和负担可比性、给定信念后的可解性、答案泄漏/复制/default shortcut、polarity、跨等级匹配。自动检查不能替代这些语义判断。

小试验可先用研究者复核和若干 LLM judges 试评；优先让不同模型家族的 judges 独立使用同一 rubric，不预先告诉其生成设置。先单独看 story + Q2 + 计数规则，不提供 target D-level、generator chain 或 proposed gold，让 judge 独立判断必要操作与实际等级；分别检查两个信念分支，之后才比较预定 metadata。implicit belief 审查先不看 explicit 对照。再提供成对材料、预定答案进行完整审核。记录各 judge 的 criterion 标签/分数、理由、分类和版本，不把一项重大分歧简单平均掉，交研究者复核。外部 human annotation 仅在经费和人员允许时进行，不作为本次实现的阻塞条件。

### 6.3 要输出什么报告

使用相同 rubric、盲于 zero/few-shot 方法标签的评审输入及同样的处理规则；保留盲化 ID 到真实 ID 的映射。报告两组及每个 D-level 的：

- planned slots、有效 bundle 数、成功渲染 family 数、结构检查通过数、首次语义接受数及失败原因；区分生成失败与筛选拒绝。
- 首次接受率（通过数 / 已生成候选数）、总体 yield（通过数 / 计划 fact-level slots）、各阶段条件通过率。分母不混用；修改后的最终通过率另算。
- 独立 D-level 匹配率、实际操作类型和输出形式的多样性、与示范近重复风险、两个分支不对称问题、主要人工修改内容及工作量（如可记录）。
- 有多少事实保留 0/1/2/3 个等级，尤其是完整 triplet 数。必要时给出同一事实/等级的配对比较表及真实失败例子。

4 条事实只是开发样本，不需要正式显著性检验，也不能证明 few-shot 对所有知识普遍有效。若少量题由同一事实派生，不能当作独立事实样本。若 few-shot 无明显改善、复制风险高或 rubric 分歧很大，先定位是定义/示范/代码问题，修改后用新 development facts 做必要复测。不要根据被测模型 Q0–Q3 正确率选择造题方法。

**阶段验收：** 将报告与几组实际故事提交研究者。仅在研究者确认有效性、等级合规性、示范多样性及可接受的修改成本后，冻结 model prompt、demo pool、selection policy、schema、rubric、retry/acceptance policy。否则暂缓正式 40 条知识。不要在代码中写死“few-shot 必须获胜”。

## 7. 第二步实验：40 条候选知识的 few-shot 生成

### 7.1 初始知识分配

本轮最新计划是在小试验效果合适后使用 40 条候选知识，而不是把 30 条原目标当作最终必然数量。建议四类各 10 条，五种 primary action types 各约 8 条；六个 templates 每个约 6–7 条。均衡是预先规划目标，不是硬性全交叉配额。可以参考下表，但优先选择能够自然支持相近 D0–D2 的知识。

| Knowledge category | A1 | A2 | A3 | A4 | A5 | 合计 |
|---|---:|---:|---:|---:|---:|---:|
| Biology/category | 2 | 2 | 2 | 2 | 2 | 10 |
| Physics/causal | 2 | 2 | 2 | 2 | 2 | 10 |
| Object functions/properties | 2 | 2 | 2 | 2 | 2 | 10 |
| Social/institutional | 2 | 2 | 2 | 2 | 2 | 10 |
| 合计 | 8 | 8 | 8 | 8 | 8 | 40 |

知识池须有可核实且稳定的真实主张、自然 plausible false alternative、精确的 Q0、scope、来源，避免 necessarily yes/no、can/cannot 等极性答案；不能为此改写已锁定的事实。示范与 development facts 排除在正式池外。若某个交叉格不合适，可调整并记录实际分配。

### 7.2 正式生成策略

默认按最新计划对 40 条锁定事实均尝试 few-shot generation（可以分批执行以便检查运行状态，不随意调整方法）。预计 120 个候选 families、480 个故事，实际取决于失败/重试。此前提出的“30 条主要 + 10 条备用”是可选节省预算方案，不是这次默认；只有研究者明确选择该方案时才按预定质量/覆盖规则启用备用知识，并如实记录未生成的 slots。不要把 40 条都称为已经成功生成。

调用预算、模型/服务端、示范选择、参数、schema、rubric 在正式生成前冻结，修改需要新版本并留痕。每个 fact-level 初始目标一个候选；修订或重新生成的次数另行记录。模型判断不合格时保留原始记录，不能悄悄重写，不能仅为满足配额放宽阈值。

### 7.3 筛选和输出

程序检查 → 多个独立 LLM judges 按统一 rubric 评分和盲判 → 检查 agreement → 研究者复核重大分歧/风险 → 接受、修订后重新审核或拒绝。保留/剔除以完整四条件 family 为单位，不能仅删除其中一个 condition。某个 level 失败不必删除同一事实的其他有效 level。报告 D0/D1/D2 接受率、拒绝原因、完整三级数及各类覆盖，必要时做 complete-triplet 和 pairwise matched 分析；完整组可能偏向某些知识和行动类型，不声称代表全部材料。多个 judges 一致也不等于人类确认。是否最终补足 30 个完整组，取决于质量与研究者决定，不能预先保证。

通过筛选后再导出正式 Q0–Q3 评测：每个事实一条独立 Q0；每个 family 的四条件各有独立 Q1/Q2/Q3 请求。不同故事下即使 Q1/Q3 文字一致也要分别测试，只有完全相同输入可按规范有记录地去重。只发送故事和单个问题，不发送 demo、gold、level/operation metadata 或 judge 备注。材料质量 judge 与答案评分 judge 必须分开。正式被测模型范围稍后由研究者确定，不在本阶段自动启动。

## 8. 最小测试与逐阶段交付

请先实现离线测试，使用固定样例或 mock response；至少覆盖：

- [ ] 两种 mode 的 schema、合法/非法输出、缺级与失败状态；D0=0、D1=1、D2=2、两条 branch chain 长度和 operation type 匹配。
- [ ] 示范转换无信息丢失；仅已批准 level 可注入；zero-shot 无任何示范；两个 projection 不混入错误 mode 或 researcher notes；target fact 不重复示范。
- [ ] locked claims、slots、selected bundle / gold 不被静默改变；共享 source context 冻结；跨级例外留痕。
- [ ] 四条件只允许规定的替换/插入；Q1–Q3 固定；110 词上限；泄漏、polarity、近重复等风险提示而非机械证明语义有效。
- [ ] 运行和统计能区分未生成、失败、首次通过、修订后通过、被拒绝；重跑不会覆盖旧结果。
- [ ] 盲判输入不暴露 generator 的目标等级、chain、gold 或生成设置；评测导出不暴露示范与答案。历史 pilot 的原有测试仍然通过。

按以下顺序交付，尽量小步迭代：

| 阶段 | Claude Code 的交付 | 研究者确认点 |
|---|---|---|
| 1 | 新 branch、旧代码结构/差异检查、最新版规范接入 | 确认基线和规则 |
| 2 | JSONL 示例库、转换检查报告、projection、demo selection config | 确认可用示范与缺级 |
| 3 | v2 schemas、两阶段生成、渲染/检查测试、dry-run 示例 | 确认没有额外改动实验设计 |
| 4 | 4 条已锁定 development facts、统一 rubric 草案、调用计划 | 确认知识、阈值与 API 预算 |
| 5 | 4-fact zero-shot/few-shot 原始数据和比较报告 | 决定是否采用 few-shot、是否修改/复测 |
| 6 | 40 条已核实候选知识池、冻结的生成/筛选配置 | 确认后才运行批量生成 |
| 7 | 候选 families、judge records、筛选统计、最终保留清单 | 确认数据质量，再准备正式评测 |

现在优先完成阶段 1–5。请给出实际变更文件、测试结果、可复现的运行命令、已知限制及待研究者决定的问题。不要将没有运行的代码或未审核的题目表述为已完成验证。

## 9. 方法参考（不发送给 generator）

- [OpenAI API — Prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering)：few-shot 是在请求中提供输入—输出示范，不是模型训练。
- [OpenAI API — Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)：schema 用于约束输出结构，不保证语义正确性；实际可用性须依照当前 API/provider。
- [Levy, Bogin & Berant (2023), Diverse Demonstrations Improve In-context Compositional Generalization](https://aclanthology.org/2023.acl-long.78/)：支持在其语义解析实验中使用结构多样的示范；不是本 ToM 任务的最优示范数证据。
- [How Do In-Context Examples Affect Compositional Generalization? (ACL 2023)](https://aclanthology.org/2023.acl-long.618/)：示范与目标结构相关、相互多样、单个结构不宜过复杂，作为示范选择参考。

本文是实施计划而非已实现的代码。40 条分配、4 条开发样本、2–3 个示范、调用结构及选择规则都是当前工程规划，不是经过统计功效或真实 API 验证的结论。具体文件名、已有函数签名和运行命令需由 Claude Code 检查实际 repository 后确定。
