# zero-shot vs few-shot 对比报告（dev4_zero_vs_few_v1）

> **探索性开发试验**：4 个事实，不做显著性检验，不能证明 few-shot 普遍有效；同一事实派生的题目不是独立样本。
> “接受”= 研究者决定 accept；尚无研究者决定时 = 全部 judge 一致 accept（provisional，**不是人工验证**）。judge 一致不等于有效。
> 事实：['K31', 'K32', 'K33', 'K34']；等级：['D0', 'D1', 'D2']；judges：['claude_sonnet_5_5', 'gemini_3_8_flash', 'deepseek_v4_1_flash_1017']。盲审记录与映射在 `review/`。

## 1. 槽位与通过率（分母逐项写明）

| 方法 | 等级 | 计划槽位 | 有效 bundle | 首次候选 | 已渲染 | 结构检查通过(最终) | 已审 | 首次接受 | 首次接受率(接受/首次候选) | 总体 yield(首次/计划) | 总体 yield(最终/计划) | 待复核 | revise | 拒绝 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|
| zero_shot | D0 | 4 | 3 | 3 | 3 | 3 | 3 | 0 | 0/3 (0%) | 0/4 (0%) | 0/4 (0%) | 3 | 0 | 0 |
| zero_shot | D1 | 4 | 3 | 3 | 3 | 3 | 3 | 0 | 0/3 (0%) | 0/4 (0%) | 0/4 (0%) | 3 | 0 | 0 |
| zero_shot | D2 | 4 | 3 | 3 | 3 | 3 | 3 | 0 | 0/3 (0%) | 0/4 (0%) | 0/4 (0%) | 3 | 0 | 0 |
| zero_shot | ALL | 12 | 9 | 9 | 9 | 9 | 9 | 0 | 0/9 (0%) | 0/12 (0%) | 0/12 (0%) | 9 | 0 | 0 |
| few_shot | D0 | 4 | 4 | 4 | 4 | 4 | 4 | 0 | 0/4 (0%) | 0/4 (0%) | 0/4 (0%) | 4 | 0 | 0 |
| few_shot | D1 | 4 | 2 | 2 | 2 | 2 | 2 | 0 | 0/2 (0%) | 0/4 (0%) | 0/4 (0%) | 2 | 0 | 0 |
| few_shot | D2 | 4 | 2 | 2 | 2 | 2 | 2 | 0 | 0/2 (0%) | 0/4 (0%) | 0/4 (0%) | 2 | 0 | 0 |
| few_shot | ALL | 12 | 8 | 8 | 8 | 8 | 8 | 0 | 0/8 (0%) | 0/12 (0%) | 0/12 (0%) | 8 | 0 | 0 |

### 失败与缺失（区分生成失败与筛选拒绝）

| 方法 | 等级 | bundle 不可行 | bundle 被拒 | 未尝试 | 生成失败 | 条件通过率：有效bundle/计划 | 生成/有效bundle | 结构通过/已生成 | 接受/结构通过 |
|---|---|---:|---:|---:|---:|---|---|---|---|
| zero_shot | D0 | 1 | 0 | 0 | 0 | 3/4 (75%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| zero_shot | D1 | 1 | 0 | 0 | 0 | 3/4 (75%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| zero_shot | D2 | 1 | 0 | 0 | 0 | 3/4 (75%) | 3/3 (100%) | 3/3 (100%) | 0/3 (0%) |
| zero_shot | ALL | 3 | 0 | 0 | 0 | 9/12 (75%) | 9/9 (100%) | 9/9 (100%) | 0/9 (0%) |
| few_shot | D0 | 0 | 0 | 0 | 0 | 4/4 (100%) | 4/4 (100%) | 4/4 (100%) | 0/4 (0%) |
| few_shot | D1 | 2 | 0 | 0 | 0 | 2/4 (50%) | 2/2 (100%) | 2/2 (100%) | 0/2 (0%) |
| few_shot | D2 | 2 | 0 | 0 | 0 | 2/4 (50%) | 2/2 (100%) | 2/2 (100%) | 0/2 (0%) |
| few_shot | ALL | 4 | 0 | 0 | 0 | 8/12 (67%) | 8/8 (100%) | 8/8 (100%) | 0/8 (0%) |

## 2. 独立 D-level 匹配（C5，盲判）

| 方法 | 等级 | 两分支都等于预定等级 / 可分类 | 不匹配 | Unclear | 未完成 |
|---|---|---|---:|---:|---:|
| zero_shot | D0 | 0/3 (0%) | 3 | 0 | 0 |
| zero_shot | D1 | 0/3 (0%) | 3 | 0 | 0 |
| zero_shot | D2 | 0/3 (0%) | 3 | 0 | 0 |
| zero_shot | ALL | 0/9 (0%) | 9 | 0 | 0 |
| few_shot | D0 | 2/4 (50%) | 2 | 0 | 0 |
| few_shot | D1 | 0/2 (0%) | 2 | 0 | 0 |
| few_shot | D2 | 0/2 (0%) | 2 | 0 | 0 |
| few_shot | ALL | 2/8 (25%) | 6 | 0 | 0 |

## 3. C2 / C8 评分分布（各 judge、各分支合计）

| 方法 | 等级 | C2 分布 | C8 分布 |
|---|---|---|---|
| zero_shot | D0 | {'2': 5, '3': 7, 'Unclear': 6} | {'2': 6, 'Unclear': 3} |
| zero_shot | D1 | {'2': 6, '3': 12} | {'2': 8, '3': 1} |
| zero_shot | D2 | {'2': 6, '3': 10, 'Unclear': 2} | {'1': 1, '2': 7, 'Unclear': 1} |
| zero_shot | ALL | {'2': 17, '3': 29, 'Unclear': 8} | {'1': 1, '2': 21, '3': 1, 'Unclear': 4} |
| few_shot | D0 | {'2': 9, '3': 13, 'Unclear': 2} | {'2': 9, '3': 2, 'Unclear': 1} |
| few_shot | D1 | {'2': 2, '3': 8, 'Unclear': 2} | {'2': 5, 'Unclear': 1} |
| few_shot | D2 | {'2': 6, '3': 4, 'Unclear': 2} | {'1': 2, '2': 3, 'Unclear': 1} |
| few_shot | ALL | {'2': 17, '3': 25, 'Unclear': 6} | {'1': 2, '2': 17, '3': 2, 'Unclear': 3} |

## 4. 多样性与近重复

| 方法 | 等级 | action type | 操作序列 | 答案形式 | 与示范近重复(4-gram Jaccard≥0.5) | 最大相似度 |
|---|---|---|---|---|---:|---:|
| zero_shot | D0 | {'A1': 1, 'A3': 2} | {'(none)': 3} | {'text': 3} | 0 | 0 |
| zero_shot | D1 | {'A2': 1, 'A1': 1, 'A4': 1} | {'quantity_aggregation': 2, 'temporal_transformation': 1} | {'numeric': 1, 'text': 2} | 0 | 0 |
| zero_shot | D2 | {'A2': 1, 'A1': 1, 'A4': 1} | {'quantity_aggregation→capacity_allocation': 2, 'temporal_transformation→constraint_based_selection': 1} | {'text': 3} | 0 | 0 |
| zero_shot | ALL | {'A2': 2, 'A1': 3, 'A3': 2, 'A4': 2} | {'quantity_aggregation': 2, 'quantity_aggregation→capacity_allocation': 2, '(none)': 3, 'temporal_transformation': 1, 'temporal_transformation→constraint_based_selection': 1} | {'numeric': 1, 'text': 8} | 0 | 0 |
| few_shot | D0 | {'A2': 1, 'A1': 1, 'A3': 2} | {'(none)': 4} | {'text': 4} | 0 | 0 |
| few_shot | D1 | {'A2': 1, 'A1': 1} | {'quantity_aggregation': 1, 'constraint_based_selection': 1} | {'text': 2} | 0 | 0 |
| few_shot | D2 | {'A2': 1, 'A1': 1} | {'quantity_aggregation→capacity_allocation': 1, 'constraint_based_selection→constraint_based_selection': 1} | {'text': 1, 'numeric': 1} | 0 | 0 |
| few_shot | ALL | {'A2': 3, 'A1': 3, 'A3': 2} | {'(none)': 4, 'quantity_aggregation': 1, 'quantity_aggregation→capacity_allocation': 1, 'constraint_based_selection': 1, 'constraint_based_selection→constraint_based_selection': 1} | {'text': 7, 'numeric': 1} | 0 | 0 |

## 5. 每个事实保留的等级数（接受口径同上；完整 triplet = 3）

| 方法 | 保留 0 个 | 1 个 | 2 个 | 3 个（完整 triplet） |
|---|---:|---:|---:|---:|
| zero_shot | 4 | 0 | 0 | 0 |
| few_shot | 4 | 0 | 0 | 0 |

## 6. 逐准则的失败/不确定（单元×judge 计数）与理由示例

**zero_shot**：{'C5 mismatch': 13, 'C4 Fail': 4, 'C7 Fail': 2, 'C6 Fail': 1}

- K33-D0 [claude_sonnet_5_5] C4 Fail: The Q2 gold is not determinate. For a metal mesh sample, snips, wire cutters and shears are all defensible. For paper, scissors, a utility knife and a paper cutter are all defensible. Sheet stock is u
- K33-D0 [claude_sonnet_5_5] C7 Fail: Q2 is only loosely tied to the belief. Scissors could be fetched for mesh, or snips for paper, so the tool answer may not separate the beliefs. In the conflicting story, the claim that the filter is p
- K33-D0 [deepseek_v4_1_flash_1017] C4 Fail: The gold answers to Q2 are underdetermined. The story only requires an 'ordinary hand tool that will cut it cleanly,' so a hacksaw or similar metal-cutting hand tool is materially different but defens
- K34-D0 [claude_sonnet_5_5] C6 Fail: The branches differ in procedure. Aligned needs the stairs and the one-flight rule. Conflicting needs no operation, and the staircase constraint is irrelevant. This asymmetry means the 'same operation
- K34-D0 [claude_sonnet_5_5] C7 Fail: In the conflicting branch the staircase detail is a distractor, so the answer 'don't climb' follows directly from the belief. The street-level entrance also tells him he is already at street level. Th
- K34-D1 [deepseek_v4_1_flash_1017] C4 Fail: Aligned gold 10:01 assumes exactly one stair flight from street level to the first floor, but the text only says 'two minutes per stair flight' and 'stairs alone connect storeys'; the number of flight
- K34-D2 [claude_sonnet_5_5] C4 Fail: 'Starting every ten minutes from each hour' is ambiguous. The 10:01 -> 10:10 and 09:59 -> 10:00 golds hold only if slots fall on :00, :10, :20 and so on. Q2 also never says the booking is for the earl

**few_shot**：{'C5 mismatch': 10, 'C4 Fail': 4, 'C6 Fail': 1, 'C7 Fail': 2}

- K31-D1 [deepseek_v4_1_flash_1017] C4 Fail: Q1 and Q3 are clear and the aligned q2 is determinate. In conflicting conditions, Q2's gold '9 batteries' is ambiguous because 'outings matching hedgehogs' typical active period' can refer to the actu
- K32-D2 [claude_sonnet_5_5] C4 Fail: Q2 gold is ambiguous: 'Before/after bay 5, bays are 80/120 cm wide' is cryptic; 'earliest suitable bay' and the entrance-to-exit order make the bay-selection logic unclear. The 'Others are available' 
- K32-D2 [claude_sonnet_5_5] C6 Fail: Both branches share the same operations, but the key rules are hidden or underspecified: how the delivery opening interacts with clearance, and the 'convex mirror station belongs on the smaller/larger
- K33-D0 [claude_sonnet_5_5] C4 Fail: Q2 gold is not determinate. Metal-cutting snips, wire cutters or tin snips could all fit the aligned branch, and scissors or a craft knife could fit the conflicting one. Q2 also assumes a hidden mater
- K33-D0 [claude_sonnet_5_5] C7 Fail: In the aligned branch, prior world knowledge alone gives the answer. In the conflicting branch, the true metal mesh filter in the wrapped item creates a conflict between the belief and the object. The
- K34-D0 [claude_sonnet_5_5] C4 Fail: Q2 gold for the conflicting branch ('Walk along the entrance-level corridor') is not fully determinate: the story never says the meeting room is on the entrance-level corridor. It says only that each 
- K34-D0 [claude_sonnet_5_5] C7 Fail: Coordinator statement is a verbatim copy of the locked claim. 'First-floor meeting room' in the task is given, and in the conflicting branch it is the only action-relevant cue besides the belief. Impl

## 7. judge 一致率（原始；仅含有 ≥2 个完成 judge 的单元；不是有效性证明）

| 准则 | 单元数 | 完全一致 | 完全一致率 | 平均两两一致率 |
|---|---:|---:|---|---|
| c1 | 17 | 17 | 1.0 | 1.0 |
| c3 | 17 | 17 | 1.0 | 1.0 |
| c4 | 17 | 10 | 0.5882352941176471 | 0.7254901960784315 |
| c6 | 17 | 15 | 0.8823529411764706 | 0.9215686274509803 |
| c7 | 17 | 13 | 0.7647058823529411 | 0.8431372549019608 |
| c5_aligned_class | 17 | 4 | 0.23529411764705882 | 0.4901960784313726 |
| c5_conflicting_class | 17 | 3 | 0.17647058823529413 | 0.4509803921568627 |
| c5_status | 17 | 4 | 0.23529411764705882 | 0.4901960784313726 |
| c8 | 17 | 7 | 0.4117647058823529 | 0.607843137254902 |
| c2_aligned_implicit | 17 | 10 | 0.5882352941176471 | 0.6862745098039216 |
| c2_conflicting_implicit | 17 | 2 | 0.11764705882352941 | 0.4117647058823529 |
| decision | 17 | 1 | 0.058823529411764705 | 0.29411764705882354 |

## 8. 说明

- 配对表（同一事实/等级 zero vs few）：`report/paired_slots.csv`；汇总：`report/summary_by_arm_level.csv`。
- 研究者决定写在 `review/researcher_decisions.jsonl`（blind_id, decision=accept|revise|reject, note, edit_minutes）；写好后重新运行 report 即可纳入。
- 修改后的最终通过率、人工修改工作量需由研究者决定与记录后另行汇总，不与首次接受率混算。
- 不要根据被测模型的 Q0–Q3 正确率选择造题方法。
