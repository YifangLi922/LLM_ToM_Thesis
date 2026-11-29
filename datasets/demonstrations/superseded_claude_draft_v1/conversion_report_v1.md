# 示范转换报告（generation_demos_v1.jsonl）

- 转换以研究者**最终修改的 renderable backbone 与 Q2** 为准；Markdown 里已渲染的 implicit 故事不用，由代码重建。
- 输入哈希：{'markdown_sha256': '18409bdebc58a375f301b7ad2d9bfae435d0956dc845d8a69fb69ce1aa226ecb', 'meta_sha256': '3a169cfa757c7cffce48caff37ad5ef14e37d76a095724b4798c700d7a35f495', 'review_sha256': 'a5160323719f77da297aea14cd6722c73394fd4d8b30cf33a07f90f15cd63365'}
- 下列条目**不是验证结论**：`drafted_field` / `meta_correction` 是 Claude Code 起草或据最终 backbone 重算的内容，需研究者确认后才能把对应等级改为 approved。

## 1. 各示范与等级状态

| Demo | Fact | 等级状态（review）| 可调用等级(approved) | 操作类型 |
|---|---|---|---|---|
| DEMO01 | K13 | {'D0': 'proposed', 'D1': 'proposed', 'D2': 'proposed'} | （无） | {'D0': '-', 'D1': 'quantity_aggregation', 'D2': 'quantity_aggregation/capacity_allocation'} |
| DEMO02 | K28 | {'D0': 'proposed', 'D1': 'proposed', 'D2': 'proposed'} | （无） | {'D0': '-', 'D1': 'temporal_transformation', 'D2': 'temporal_transformation/constraint_based_selection'} |
| DEMO03 | K18 | {'D0': 'proposed', 'D1': 'excluded', 'D2': 'excluded'} | （无） | {'D0': '-'} |
| DEMO04 | K91 | {'D0': 'pending_review', 'D1': 'proposed', 'D2': 'pending_review'} | （无） | {'D0': '-', 'D1': 'causal_consequence', 'D2': 'causal_consequence/causal_consequence'} |
| DEMO05 | K92 | {'D0': 'proposed', 'D1': 'proposed', 'D2': 'pending_review'} | （无） | {'D0': '-', 'D1': 'constraint_based_selection', 'D2': 'constraint_based_selection/temporal_transformation'} |

## 2. 故事重建核对（backbone 重建 vs Markdown 旧渲染）

| Demo-Level | implicit 词数（重建） | Markdown aligned 相同 | Markdown conflicting 相同 |
|---|---:|---|---|
| DEMO01-D0 | 60 | False | False |
| DEMO01-D1 | 72 | True | True |
| DEMO01-D2 | 81 | True | True |
| DEMO02-D0 | 82 | True | True |
| DEMO02-D1 | 87 | True | True |
| DEMO02-D2 | 100 | False | False |
| DEMO03-D0 | 83 | True | True |
| DEMO04-D0 | 73 | True | True |
| DEMO04-D1 | 85 | True | True |
| DEMO04-D2 | 102 | True | True |
| DEMO05-D0 | 96 | True | True |
| DEMO05-D1 | 93 | True | True |
| DEMO05-D2 | 108 | True | True |

## 3. 需要你确认的修正（Markdown 与最终 backbone/Q2 不一致处，已按最终 backbone 重算）

- **DEMO01-D0**：Q2 golds 改为 'Leave them out of the journal' / 'Include them in the journal'。原因：The Markdown golds (0 / 1 sleeve) belong to the superseded sleeve question; these golds are derived from the researcher's final Q2 ('What will Hannah do with the mushroom photographs when assembling the journal?') and the final backbone.
- **DEMO02-D2**：operation 表（两个分支）按研究者最终 backbone 重建，覆盖 Markdown 中的旧表
- **DEMO02-D2**：Q2 golds 改为 '25 August' / '25 October'。原因：The Markdown golds (21 September / 26 October) and operation table belong to the superseded weekly (Monday) bulletin; the researcher's final backbone uses a monthly bulletin on the 25th. Derived: 23 Sep deadline -> latest 25th on or before it is 25 Aug (25 Sep is too late); 30 Oct deadline -> 25 Oct.

## 4. 由 Claude Code 起草、待确认的字段

- **DEMO01**：source_type="local naturalist's introductory talk"、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认
- **DEMO01-D0**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO01-D1**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO01-D2**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO02**：source_type="course instructor's written feedback"、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认
- **DEMO02-D0**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO02-D1**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO02-D2**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO03**：source_type="preparators' setup card"、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认
- **DEMO03-D0**：goal_task / action_constraints / target_output 为 Claude Code 据最终 backbone 起草（Markdown 写的是 'See the downstream task…'），待确认
- **DEMO04**：source_type="botanical garden's tree reference book"、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认
- **DEMO05**：source_type="colleague's explanation"、shared_goal_context 为 Claude Code 起草（Markdown 未提供），待确认

## 5. 示范专用事实版本

- **DEMO01**：Demonstration-only fact record: the conflicting claim follows the researcher's final rendered claim ('Mushrooms belong to the plant kingdom.'); the historical K13 record in the old pilot pool is unchanged.
- **DEMO04**：Demonstration-only knowledge; no historical pilot ID. K91 is a reserved demo ID outside the target pool.
- **DEMO05**：Demonstration-only knowledge; no historical pilot ID. K92 is a reserved demo ID outside the target pool.

## 6. 已归档（不进入 projection）的等级

- **DEMO03-D1**：D1 标为 excluded：只作历史记录保存，不进入 projection
- **DEMO03-D2**：D2 标为 excluded：只作历史记录保存，不进入 projection

## 8. 转换时程序检查的 warning（提示，不是失败）

- **DEMO01-D0**：[story_length] implicit 故事共 60 词，少于建议的 70 词
- **DEMO02-D0**：[gold_in_backbone] Q2 conflicting 的答案 'Later' 出现在 claim/belief 以外的公共文字里，可能泄漏答案
- **DEMO03-D0**：[gold_in_backbone] Q2 conflicting 的答案 'Zoom in' 出现在 claim/belief 以外的公共文字里，可能泄漏答案

## 9. Markdown 旧故事与重建故事不同的等级

- **DEMO01-D0**：Markdown 里已渲染的 implicit 故事与最终 backbone 重建的故事不同；以 backbone 重建的为准（符合你的说明）
- **DEMO02-D2**：Markdown 里已渲染的 implicit 故事与最终 backbone 重建的故事不同；以 backbone 重建的为准（符合你的说明）

## 10. 派生字段说明

- **DEMO01**：pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词
- **DEMO02**：pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词
- **DEMO03**：pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词
- **DEMO04**：pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词
- **DEMO05**：pretest_accepted_answers 仅取 Markdown 里 Q0 的参考答案（及其 '/' 同义写法），未另行补充同义词

## 11. Scope 来源说明

- **DEMO04**：表格没有 Scope 行，qualification_notes 取自 'Fact sources and scope' 段落（去掉链接）
- **DEMO05**：表格没有 Scope 行，qualification_notes 取自 'Fact sources and scope' 段落（去掉链接）

## 12. meta 覆盖

- **DEMO04**：setting_domain/setting_label 取自 meta（Markdown 写的是 'Botanical garden; visitor-guide illustration'，不是受控场景域）
- **DEMO05**：setting_domain/setting_label 取自 meta（Markdown 写的是 'museum/exhibition preparation; graphic layout'，不是受控场景域）

## 15. 已知注意事项

- 示范里的人物（Hannah/Ava/Ella/Nora/Clara）都是 feminine 组，且 Nora、Clara 不在 20 个名字池内；示范只用于展示结构，目标请求的名字仍由代码分配。
- DEMO04/05 的 fact_id 用保留的示范专用 ID（K91/K92），不在目标知识池内。
- 研究者审核备注只保存在 JSONL 的 review.researcher_notes，不进入任何 projection。
