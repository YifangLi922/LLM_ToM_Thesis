# Judge 误判与分歧记录（供后续分析 judge failure patterns）

只做记录。原始评分和 concerns 保留在 `reviews.jsonl` 和 `review_queue.csv`，研究者裁决不覆盖它们。

## 模式一：把冲突条件下“A 不改变信念”当成缺陷

隔离评审看到 A 有自己的（错误）来源、B 的消息没有说出具体值，于是判 A 不会采纳 B 隐含的正确值（C1=1、C2=Fail）。这正是冲突条件要构造的情况。

| 案例 | judge | 评分 | 研究者裁决 |
|---|---|---|---|
| V3_A5_1 S2（第一批） | Mistral、Kimi | C1=1、C2=Fail | 2027-01-01 判为误判，pass |
| V3_E1_1 S2（第二批） | Mistral（source 线索） | C1=1、C2=Fail | 2027-01-02 判为误判，pass |

## 保留分歧（非误判定性）

| 案例 | judge | 内容 | 研究者裁决 |
|---|---|---|---|
| V3_B3_1 S2 探索版 | Mistral（C6、C10、C11） | “I'll call a tour operator based there” 可能暗示 Charlotte 知道目的地 | pass；可能暗示某种理解，但不足以独立证明掌握正确知识。留作人工验证关注项 |

## 漏报（研究者或复核发现、三位 judge 全部放行）

| 案例 | 问题 | 处理 |
|---|---|---|
| V3_C5_1 首版 | 行动结构复制示范 DEV_MERCURY | 研究者要求结构修订 |
| V3_D4_1 | 独立行动牵强、S2 消息不起作用 | reserve |
| V3_C5_1 第 1 次修订 S2 | “the matching audio description” 有歧义 | Claude Code 复核发现，研究者要求修订 |

## 第三批（2027-01-02，研究者尚未裁决，以下为 Claude Code 复核意见）

| 案例 | judge | 内容 | 复核意见 |
|---|---|---|---|
| V3_B1_1 S2、V3_D1_1 S2 | Mistral（C7） | 要求 S2 的 Q2-K 有独立目标 | 疑似误读：独立目标是 S1 要求。rubric C7 的 Q2-K 定义未限定 S1，可能是来源 |
| V3_A4_1 S1 | 仅 Mistral 指出（C4、C7） | 照片内容与 A 的信念没有连接 | 成立；Gemini、Kimi 漏报 |
| V3_A3_1 S1 | 三位均放行（Mistral 仅 C9=2） | 长期用官方语言工作的人下载初学者课程 | 疑似漏报 |
| V3_E2_1 | 三位均放行 | experience 线索用了研究者要求避免的“船长” | 研究者侧要求，judge 看不到，不算 judge 失误 |

