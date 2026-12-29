# 实验设计方案 v3：知识冲突下、按社会推理分级的行动预测

**Project title（2026-12-08 与 Soyoung 确定）：** *When Knowledge Conflicts with Beliefs: Evaluating Belief-Based Action Prediction in Large Language Models*

> **文档状态：** v3.3（2026-12-28 更新）。总体设计已与 Soyoung 确认（见第 0.5 节）；剩下的细节等 pilot 结果出来后再定，见第 12 节。
>
> **v3.3 新增和修改的内容：**
> - 12-17 meeting 的反馈和 12-28 Teams 上的确认（0.5 节）；
> - S1 改为知情者只看到主角的**安排**，不看**信息来源**（3.4 节）；
> - 去掉人物关系标签，避免模型做出无关推断（3.4 节）；
> - 知情者知识的两种写法（经历 / 明确来源）做成**最小对比**，作为对照条件（新 3.10 节）；
> - 探索题改为**信念题**，按三类统计（3.9 节）；
> - 网页端小测的观察（新 2.4 节）；
> - 人工标注只做"题目验证"，分两部分；不做人类基线（第 7 节）；
> - 分析框架（三种错误解释）、新的被测模型、推理链分析（第 8 节）；
> - 投稿计划和规模（新第 10 节）；
> - 到 PLEAD 和 seminar 为止的时间安排（第 13 节）；
> - S1 中的路标（"Separately," 等）统一删除，不做有无路标的对比（3.4 节 S1 规则 ⑤）。
>
> **配套文档：** `experiment_examples_v3.md`（5 个手写示例 + 12-14 阶段总结）。该文档的第二部分（设计原则）和第三部分（5 个示例）已于 12-28 按本方案更新。
>
> 之前版本的文件（`generator_guideline_v2.md`、`generator_model_prompt_v2.md` 等）中的 D0–D2 / R1–R5 分级方案**已被本方案取代**。

---

## 0. 一段话概括

研究问题不变：当故事角色的信念和模型自己的世界知识（参数知识）冲突时，模型能不能按角色的信念去推理和预测行动。第一轮 pilot 的框架保留：Q0–Q3 四类问题，aligned/conflicting × implicit/explicit 四个条件。**Q2 的难度只来自社会结构**，不再往行动上叠加算术、日期推算这类运算：
- **S0**：角色按自己的信念行动；
- **S1**：一个知道真相的人，要配合角色基于错误信念做出的既成安排；
- **S2**：角色用自己的信念去理解别人的话，两人对同一个说法理解不同。

S1 和 S2 的故事里各加一道**知情者对照题（Q2-K）**，问知情者自己的行动，答案永远是真实值，用来发现"照抄故事里的值"这种捷径。

**v3.3 新增两项：**
- **知情者知识的写法对照：** 知情者的知识用"经历暗示"或"明确来源"两种写法，只差一句话，用来检查模型的错误是否来自"没推断出知情者知道真相"。
- **探索题：** 去掉知情者的全部背景，问模型"知情者认为真实值是什么"，观察模型默认怎样给别人归因知识。没有 gold。

## 0.5 讨论与决策记录

| 日期 | 事件 | 结论 |
|---|---|---|
| 2026-12-03 | 与 Soyoung meeting | 放弃 R1–R5 运算分级；不把主线改成 belief tracking；保留第一轮 pilot 的框架，改用 social reasoning 给 Q2 分级 |
| 2026-12-07 | 设计讨论 | 形成 S0/S1/S2 + Q2-K 方案（本文档 v3/v3.1），用英文发给 Soyoung |
| 2026-12-08 | Soyoung 的书面反馈和后续沟通 | 认可新设计；澄清 S1 的含义；提出 Q2-K 的措辞和 S2 的探索题；认为 curse of knowledge 的论文 "very related"；提议在 PLEAD 上讲人工标注方案；确定 project title |
| 2026-12-09 至 12-14 | 手写示例和网页端小测 | 写好 5 个 item family（见 `experiment_examples_v3.md`）；细化设计规则；网页端小测（见 2.4 节）；读 Birch & Bloom (2007) 和 Zhang (2026)；调整计划：zero-shot / few-shot 生成对比推迟 |
| 2026-12-17 | 与 Soyoung meeting（线下） | 见下方"12-17 meeting 的结论" |
| 2026-12-28 | Teams 上确认 | 见下方"12-28 Teams 上的确认" |
| 2027-01-07 | 下一次 meeting（计划） | 汇报小批量 pilot 和 PLEAD slide 初稿 |
| 2027-01-11 14:15 | PLEAD（计划线下参加） | 讲验证方案，重点请教人工标注（见第 11 节） |

### 12-17 meeting 的结论

1. **去掉人物身份。** 故事里不需要写人物之间的关系（连 friend 都可以省掉），否则模型可能据此做出无关的推断。
2. **区分两个人的信念。** 之前测试时，有模型认为 Daniel 在 9 Nov 去，原因只是他在配合 Mira 的安排，并不是他相信这个日期。Soyoung 举了三种区分方式（只是例子，也有丰富故事样式的用意）：
   - ① Mira 从手册 A 获得信息，把自己的结论写进 B；Daniel 看到的是 B，没看过 A（这一条当场写成英文请她确认过）；
   - ② 提到两人的关系，但明确说他们的信念不同；
   - ③ 提到两人的关系，但写出他们的经验不同（结合了 ① 和 ②）。
3. **人工标注只做"题目验证"（原任务 A），不做人类基线（原任务 B）**，因为无法保证参与者都有这些世界知识。题目验证分两部分：一部分评估自然度等；另一部分让人做同样的题（只做 S1 和 S2，S0 太简单），做完后再看 design gold。
4. **关于题目会不会太简单：** Soyoung 认为现在的设计挺好。小测里模型表现好，是因为测的都是很前沿的模型。建议加入能力较弱的 non-reasoning 模型，例如 gemma-2-2b-it、gemma-2-9b-it；同意加一个强模型看天花板。她对推理链里的现象很感兴趣：如果条件允许，可以观察 reasoning 模型的推理链。推理链中的推理也来自参数知识，例如 DeepSeek 只看到题目，就在推理中推测出题目和 Sally-Anne / false-belief 任务有关。
5. **排除其他可能引起无关推断的信息**（她的原话大意是 "other artifacts"）：检查模型会不会根据故事里的其他细节（国籍、关系、专业背景等）做出意料之外的推断，并把这些细节从设计里去掉。
6. **规模：** pilot 阶段（跑通完整流程）争取做到 **50 条知识**，至少 30 条。
7. **长期计划：** 两人一起把毕业论文做成一篇 paper 投出去（Soyoung 2027 年 2 月博士毕业，之后会继续带）；之后还要做 fine-tuning 实验（见第 10 节）。

### 12-28 Teams 上的确认

- **S1：** 知情者只看到主角的安排（比如收到请柬），而不看手册本身（即方法 ①）；知情者的知识通过不同的经历来建立（即方法 ③）。Soyoung 确认这样理解是对的。
- **去掉关系标签，rubric 加一项"无关推断"检查：** Soyoung 确认。
- **新增一种写法 ④：** 给知情者一个只属于他自己的信息来源（不写出值），例如 "Daniel, whose employer has already given him German Unity Day off as a public holiday"。Soyoung 起初担心和 ① 重复，澄清后（④ 只是知识线索的另一种写法，不新增题型）她回复：*"I think it makes sense to keep 2 as a control to 1 (making the source of knowledge explicit)."* 意思是把"明确来源"作为"经历暗示"的**对照条件**，比较两种写法下模型的表现。具体做法见 3.10 节。
- **方法 ②（直接说两人信念不同）不采用：** 既不能写出值，又要直接点明"他们想的不一样"，会让题目变得太明显，也会削弱 implicit 条件。

---

## 1. 研究问题与核心概念

**暂定研究问题：** Can LLMs distinguish their own learned world knowledge from an agent's contextually established beliefs when the two conflict, and use the agent's beliefs to predict actions in social situations?

| 概念 | 含义 |
|---|---|
| World / parametric knowledge | 模型训练中学到的事实，用不带故事的 Q0 从行为上验证 |
| Agent belief | 故事中主角通过某个信息来源形成的信念，可能和事实一致，也可能冲突 |
| Aligned / conflicting | 信息来源给出的内容和世界事实一致 / 冲突 |
| Implicit / explicit | 故事里不直接写出 / 用固定句式 "[NAME] believes that …" 直接写出主角的信念 |
| Knower（知情者） | S1/S2 中知道真相的第二个人。他的知识通过语境建立，不写出真实值 |
| 知情者知识的写法 | 经历暗示（如"在柏林长大、每年都过这个节"）/ 明确来源（如"公司给他放了这个节日的假"），作为对照（3.10 节） |

**问题类型：**

| 问题 | 输入 | 测什么 |
|---|---|---|
| Q0 | 只有问题，没有故事 | 模型是否知道这条世界事实 |
| Q1 | 故事 + 信念问题 | 模型能否说出主角相信什么 |
| Q2 | 故事 + 行动问题 | 模型能否按主角的信念预测行动（**核心测量**） |
| Q2-K | 故事 + 知情者自己的行动 | 模型能否把真实知识归给知道真相的人（**诊断题**，只在 S1/S2 中有） |
| Q3 | 故事 + 现实问题 | 读完故事后，模型是否仍能说出真实事实 |
| 探索题 | 删掉知情者背景的 S2 故事 + 知情者的信念问题 | 模型默认怎样给知情者归因知识（**没有 gold**，见 3.9 节） |

**提问方式：** 每道题都是一个单独的请求、一个新对话。故事每次都完整发送，请求里只有一道题，不包含 gold。这样模型看不到同一个故事的其他问题，没法从"Q2 和 Q2-K 答案不同"这种对比里猜出设计意图（这一点在网页端小测中得到了印证，见 2.4 节）。

---

## 2. 之前的尝试，以及为什么不行

### 2.1 第一轮 pilot（12 条知识，Q2 不分级）

**做了什么：** 12 个 family × 4 个条件 × Q1/Q2/Q3，外加 Q0；被测模型是 Qwen3-32B 和 GLM-4.5-Air，各自开/关 thinking，共 4 个配置、624 条请求。

**主要发现（框架有效）：**
- Q0 和 Q3 在 92–100%：模型知道这些事实，故事基本没有污染它们对现实的回答。
- **应用缺口很明显：** 在 explicit + conflicting 条件下，信念已经直接写在故事里，non-thinking 模型的 Q1 正确率为 83%（Qwen）和 100%（GLM），Q2 却只有 42% 和 58%。模型说得出角色相信什么，预测行动时却常常退回到现实知识。
- **conflict gap 主要出现在 Q2：** aligned 减 conflicting 的差距为 Qwen NT 37.5、Qwen T 20.8、GLM NT 29.2、GLM T 12.5 个百分点。thinking 模式明显缩小了这个差距。

**暴露的问题：**
- 大部分 Q2 只有两个可能的答案，随机猜也有 50%。
- 有些题设计有缺陷：F007（真空）的任务目标写成了按现实成功的语气，结果 conflicting Q2 全错；F002（海豚）的 conflicting 答案正好等于故事的现状。
- 担心 Q2 太简单，前沿模型会碰到天花板。于是 Soyoung 建议给 Q2 分级。

### 2.2 v2：用"推理运算"分级（D0–D2，R1–R5）——已放弃

**思路：** D0 是直接应用；D1 在行动上加一步辅助运算；D2 加两步相连的运算（数量汇总、日期推算、因果后果、约束选择、容量分配）。

**为什么不行：**
1. **多出来的难度不是 ToM。** 模型在 D2 上答错，可能只是算错了，没法说明它不会使用角色的信念。
2. **容易滑进反事实规则推理。** 错误信念改变的是规则而不是输入时（比如"象走横竖线"之后再模拟下棋），模型失败可能只是反事实规则推理困难（*Reasoning or Reciting?*，Wu et al.）。
3. **级别边界不清。** D0 和 D1 很难分开。
4. **实际产出不合格。** 生成模型产出的大多是算术题；三个 LLM judge 没有全票通过任何一道题。

**澄清：** 行动预测本身就是 ToM（Sally-Anne 任务问的就是"Sally 会去哪里找"）。v2 的问题在于往行动上叠加了与 ToM 无关的运算，而不在于用了行动预测。

### 2.3 belief updating 链：讨论过，没有采用为主方案

**思路（Soyoung 提出）：** 用角色的信念被更新的次数来分级。

**问题：** 答"最后出现的值"就是捷径；来源权威性是混淆因素；让角色"从正确改回错误"需要很强的语境；研究重点会变成 belief tracking。Soyoung 认为不如保留原来的 belief application 框架，只改 Q2 的分级方式。

### 2.4 网页端小测（2026-12-13 至 12-14，定性观察，不是正式数据）

**做了什么：**
- **题目：** 德国统一日和离太阳最近的行星两题，implicit conflicting 版本；测了 S1 和 S2 探索版。
- **模型：** ChatGPT Instant、Gemini、DeepSeek（non-thinking / thinking）、Kimi、千问（最低思考档）。
- **两轮：** 第一轮把几道问题放在同一条消息里发；第二轮只用 DeepSeek，每道题单独发送。
- **局限：** 网页端可能内置联网搜索（部分关不掉），系统提示、版本、采样设置都不清楚；每题只答了一次。

**发现：**
1. **S1 对强模型可能偏简单。** 所有模型都答对了 S1；问题分开发送后，DeepSeek 两种模式仍然都答对。和 Soyoung "S1 更难"的预期（H5）不一致，有待系统 pilot 验证。可能的原因之一：为了消除歧义加的"路标"（"Separately,""is not involved in…"）把"这里有两个不同的值"标得太醒目。（12-28 已决定统一删除这类路标，见 3.4 节 S1 规则 ⑤。）
2. **行动版探索题有干扰。** 千问答 Daniel 在 9 Nov 去，理由是他在配合 Mira 的派对，而不是他相信 9 Nov。因此探索题改为信念题（3.9 节）。
3. **改成信念题后，出现了三种归因：**
   - DeepSeek non-thinking 答 9 Nov：它明明知道真实日期（还特意补充 9 Nov 不是统一日），却认为两人在对话里有"共同的理解"，把 Mira 的错误信念归给了 Daniel。这是**把主角的私有信息当成了共同知识**，方向和 curse of knowledge 相反，和共同背景方面的文献（Keysar 等；Rocca et al. / EAST）直接相关，也类似于 Zhang (2026) 的"泄漏"，只是发生在两个角色之间。
   - DeepSeek thinking 答 3 Oct：推理中考虑过"如果他是德国人……没有信息就无法确定"，最后按"出题人大概想要这个答案"选了 3 Oct。
   - 第一轮中被追问后，模型改口为"无法确定"，承认语境里没有足够线索。
4. **模型能识别出这是测试。** 问题一起发时最明显（DeepSeek 推测设计意图，GPT 指出这是 false-belief 任务的变体）；thinking 模式下即使只发一道题也会推测出题意图。

**方法上的收获：**
- 正式实验每道题单独发送、新对话、中性系统提示、只要求短答、不联网。
- 只用第一次的回答。模型被追问后会迎合提问者而改口（sycophancy），追问只能用来了解推理过程。

---

## 3. 现行方案：按社会推理分级

### 3.1 核心思路

原来的 Q2（基于信念的行动预测）本身就是最经典的 ToM 测量。新方案的做法：**行动本身保持最简单的一步映射，三个级别都一样；变化的只有"谁的信念、通过怎样的社会关系决定了这个行动"。**

### 3.2 固定部分与变化部分

**固定不变：**
- Q0 / Q1 / Q3 的设计不变；aligned/conflicting × implicit/explicit 四个条件不变。
- **Q2 永远问行动**（book / order / go / send / take），不问 think / expect / believe。
- **行动永远是一步映射**（答案规则见 3.4 节）。
- 三个级别的答案形式相同（都是一个日期，或都是一个展区，等等）。

**变化的：** 社会推理级别（S0 / S1 / S2）；S1/S2 中知情者知识的写法（3.10 节）。

### 3.3 三个级别

| 级别 | 谁做行动 | 决定行动的是什么 | 对应的推理结构 | 模型的典型错误 |
|---|---|---|---|---|
| **S0：本人行动** | 主角本人 | 主角自己的信念 | 一阶：按信念预测行为 | 按现实事实行动 |
| **S1：知情者配合** | 另一个**知道真相**的人 | 他知道主角做了一个**无法更改**的安排，于是配合这个安排 | 二阶，知情者揣测不知情者，和 curse of knowledge 的经典实验结构相同 | 让知情者（以及模型自己）的知识决定行动 |
| **S2：理解错位** | 主角本人 | 主角用自己的信念去理解别人说的话；两人对同一个说法指的东西不同 | 二阶 + 指称/共同背景错位，不知情者揣测知情者 | 把说话人心里的真实指称当成了主角的理解 |

S1 和 S2 都涉及两个人，但"谁在揣测谁"方向相反，这个方向本身可以作为一个分析维度。

**注意：** S0/S1/S2 是**三种社会推理问题类型**，不是"难度 1/2/3"。哪个更难由数据回答。Q2-K 不是新的级别，而是附在 S1、S2 故事上的诊断题。

**Soyoung 的预期（H5）：** S2 对模型更容易，S1 更难。网页端小测的初步观察与此不一致（S1 对强模型偏简单，见 2.4 节），以系统 pilot 为准。S1 仍偏简单时怎么办，见 3.4 节末尾。

### 3.4 设计规则

#### 通用规则

1. Q2 永远问行动，不问信念或预期。
2. **答案规则：** Q2 的答案要么就是信念里的值本身，要么是**用同一个类别名称命名的**去处或对象（如"植物 → 植物展区""金星 → 金星展区"）。
   - 不允许随意命名的对应（如"植物 → 北储藏室"），这会多一步与 ToM 无关的读取；
   - 不允许需要推算的转换（如"开学前几天到达"，会跨到上一个月）。
3. 只能通过改变社会结构来加难度，不能通过让行动变复杂来加难度。
4. 两个条件下的 Q2 都必须是一个**具体的行动**，不能有"不动 / 维持现状"这类默认答案。
5. 答案是开放的短答案，不在故事里列出候选项。答案空间最好多于两个值。
6. 错误信念只能改变输入（哪个值），不能改变规则。
7. 在 conflicting 故事里，**真实值不能以任何形式出现在故事文本中**。由场景本身决定、必须出现的类别名（如蘑菇题中的 "fungi gallery"）记为已知例外。aligned 故事里信息来源给出的就是真实值，这是设计本身决定的。
8. **叙述者不能用会透露真实值的方式描述事情。** 例如不能写 "her job will start in the month the school year begins"：这是叙述者在陈述事实，读者会直接得出真实值。

#### 避免无关推断（12-17 Soyoung 的建议）

9. **不写人物之间的关系标签**（friend、teammate、colleague 等）。例如 "Her friend Daniel texts her" 改为 "Daniel texts Mira"。
   - 区分两类信息：**关系标签**删掉；**知识线索**（如 "grew up in Berlin…"、"a biology teacher who…"）在正式的 S1/S2 中**保留**，因为 Q2-K 的 gold 依赖它，只在探索版中删掉。
   - 有些"身份"本身就是知识线索（trained botanist、biology teacher），正式版保留。
10. **其他细节也不能让模型做出意料之外的推断**，比如国籍、关系、专业背景。judge rubric 中专门加一项检查（7.3 节第 11 项）。
11. **人名：** 不用明显带有国家或地区色彩的名字。正式生成时，主角和知情者都由**代码**从固定的英语名字池中抽取（见 v2 guideline 第 B1 节），不让生成模型自己选；两人不重名，在同一条知识的所有故事中保持不变。主角和知情者来自同一个名字池，名字就不携带"谁更了解当地"的信息。
12. **知识线索只能出现在知识线索那一句里。** 故事的其他句子（包括为 Q2-K 写的那句）不能带有额外的知识暗示。例如统一日 S1 原来写 "book a table for his family's dinner to celebrate German Unity Day **in Berlin**"，"in Berlin" 会暗示他是柏林人，应该删掉，否则 3.10 节的对照就不干净了。

#### S1 专用规则

**① 让"提不提醒"变得无关**
- 主角已经按错误信念做出了**无法更改**的安排（场地已订、请柬已发、表格已交、标本已固定），知情者的行动是配合这个既成事实。无论他纠不纠正，gold 都不变。
- 故事里**不写出安排的具体值**，模型必须从主角的信息来源推出来。

**② 知情者只看到主角的安排（B），不看主角的信息来源（A）（12-17 方法 ①）**
- **原来的写法：** "Mira 把手册那一页拿给 Daniel 看"。Daniel 和 Mira 看到的是同一个错误来源，对 Daniel 就有两种读法：
  - 读法 1（我们想要的）：Daniel 看了手册，但他知道手册错了，自己仍然认为是 3 Oct；
  - 读法 2：Daniel 也被手册说服了，和 Mira 一样认为是 9 Nov。

  两种读法都说得通，模型在 Q2-K 上答 9 Nov 时，就分不清是"照抄故事值"的错误还是合理地选了读法 2，诊断作用就没了。Soyoung 第一次读题时，自己就按读法 2 理解了。
- **新的写法：** "Daniel 收到了请柬"（日期不写）。他只知道派对在哪天开，没有接触任何关于"统一日是哪天"的权威说法，没有理由改变自己对节日日期的认识。每个人的信念各有来源：

  | 谁 | 知道什么 | 从哪里知道 |
  |---|---|---|
  | Mira | 统一日是 9 Nov（错误） | 手册（A） |
  | Daniel | 统一日是 3 Oct（正确） | 自己的经历 / 自己的来源 |
  | Daniel | 派对在 Mira 定的那天 | 请柬（B） |

  S1 的主问题只需要第三行，Q2-K 只需要第二行，两者不再纠缠。"收到请柬"也比"把手册那页给朋友看"自然。
- **其他题的对应写法：** 日本学年——Thomas 收到了 Lena 告知开始日期的邮件；蘑菇——Jonas 看到了新布置的展柜；光合作用——Charlotte 看到了接好的气瓶；水星——Robin 知道 Alex 选了哪个工作坊。
- 这也符合 *Beyond Belief Nesting* 的建议：每一层信念都要有故事里一个独立的事件支撑。

**③ 把"两个值"写清楚**
- S1 里有两个不同的值：**主角安排的值**（如派对日期，跟主角的信念走）和**世界值**（如统一日本身的日期）。
- Q2 明确指向主角的安排（"…the cake delivery **for Mira's party**"）；Q2-K 明确指向世界值相关的事（"…his family's dinner **to celebrate German Unity Day**"）。
- **不采用**"知情者因为信任主角，连节日日期也相信了错误值"的版本：不合理；Q2 和 Q2-K 都会变成错误值，诊断作用消失；S1 也会变成知情者自己的一阶信念题。（已与 Soyoung 澄清确认。）
- 原来的 "Jonas leaves the party arrangements entirely to Mira" / "is not involved in organising the party" 已删掉。改用 ② 之后，两个值已经能分开。

**④ 配合行动要和"安排对不对"无关：** 不管主角的安排是否合理，这个行动都说得通（送蛋糕、送花、拍照、在安全登记表上登记、送背包）。

**⑤ 不用路标，避免句式平行（12-28 决定）**
- "is not involved in …" 和 "Separately," 都删掉，也**不换成其他对比性连接词**（meanwhile、independently、on another note 等）。这类词等于在提示"这里是另一个值"。
- 需要连接时只用普通的 also、afterwards，或者干脆不加连接词。
- 配合行动那句和 Q2-K 那句**不要写成平行句式**（换主语、动词或句子结构），否则两句结构一样本身就是提示。"her **own** students'" 里的 own 这类词也删掉。
- 区分两个值靠的是：知情者只看到安排（②）、两个行动各自的锚点（③，如 "for Mira's party" / "to celebrate German Unity Day"）、每题单独发送。gold 是否仍然清楚，由 judge rubric 第 5 项和人工题目验证第一部分的盲答检查。
- **不做"有路标 / 无路标"的对比：** 路标不是有理论动机的变量，再加一个因素只会让规模翻倍。

#### 知情者的知识（S1、S2 都适用）

- **通过语境建立，不写出真实值。** 不写 "Daniel knows that German Unity Day is on 3 October"。
- **两种写法，作为最小对比（详见 3.10 节）：**
  - **经历版（方法 ③）：** "Daniel, who grew up in Berlin and has celebrated German Unity Day with his family every year, …"
  - **来源版（方法 ④）：** "Daniel, whose employer has already given him German Unity Day off as a public holiday, …"。来源只属于知情者，主角没接触过；不写出值。
- 知识线索在 aligned 和 conflicting 两个条件下**一字不差**。不能写 "Daniel notices the handbook has the date wrong"，这句只在 conflicting 条件下成立。
- implicit/explicit 只作用于**主角的信念**；知情者的描述在四个条件下完全相同。
- **默认 S1 和 S2 用同一个知情者，知识线索一字不差。** 原因是 H5 要比较 S1 和 S2：如果知情者不同，两者的差异可能来自知识暗示的强弱，而不是 S1、S2 的结构。做不到时记为例外，这类题通常也做不了探索版和 3.10 节的对照。遇到这种情况先试着改写情境：日本学年题原来的 S2 需要"班主任"，12-28 改成让 S1 的 Thomas 说"开学的时候来大阪帮你们安顿"，就不再是例外。
- **不采用的写法（方法 ⑤）：** 写出知情者对来源的态度（"Daniel never uses the union handbook"）。会让"手册可能有问题"变得显眼，暂不使用。

#### S2 专用规则

- 说话人只能用一个名称或描述来指代（"Unity Day""the start of the school year""the gas plants take in for photosynthesis"），**不能说出具体的值**，否则主角会察觉矛盾，故事就变成了信念更新。
- 主角的回复要自然，同时不能透露她的理解（"Great, see you then!"）。
- 指示要给所有相关类别都安排去处，避免"维持现状"的分支。类别型事实（如蘑菇）的去处按规则 2，用类别名命名的展区。
- **知情者"没看过主角的计划"**（"has not seen Mira's plans"），加上他说的是"on Unity Day"，就足以确定他指的是自己理解的那个日子。原来加的 "Assuming that the party is held on the holiday itself" 已删掉。
- S2 主问题以**主角**为行动者（"On which date will **Mira** go to the hall to meet Daniel?"）；知情者的行动作为 Q2-K。

#### S1 仍偏简单时怎么办（等系统 pilot 后再决定）

原来的首选方案"弱化路标"已经并入常规规则（S1 规则 ⑤）：所有题都直接删掉路标，不再作为备选方案，也不做有无路标的对比。剩下两个选项：

1. **增加知情者推断安排的距离：** 改用 ② 之后已经部分实现（知情者只看到请柬，模型要推出请柬上的日期 = 主角的信念）。
2. **接受结果：** "同一个人做两件事、其中一件明显和世界值有关"这个结构本身就是一种提示，而 Q2-K 需要这个结构，去不掉。如果删掉路标后强模型在 S1 上仍然到顶、弱模型没有，就作为结果报告；H5 被否定本身也是一个发现。

### 3.5 为什么这个方案合理

1. **构念效度。** 多出来的难度（多一层视角、多一次理解错位）本身就属于 ToM / social reasoning。
2. **行动难度固定。** 三个级别的行动都是同一种一步映射。
3. **gold 确定。** 答案都是一个具体的值，两个条件下的 gold 不同。
4. **和 belief tracking 研究有本质区别。** 一道题测什么取决于问的是什么。pilot 数据也说明，Q1 和 Q2 的答案相同时，模型在两者上的表现可以相差很大。
5. **新意在于组合**（见 3.7 节）。
6. **有理论依据。** 二阶错误信念、高阶 ToM、共同背景与沟通中的自我中心偏差（Keysar 等）、curse of knowledge（Birch & Bloom 2007）。
7. **主要捷径都有对应的诊断题**（3.8 节）。

### 3.6 与 Soyoung 给的 social reasoning 分类的对应

| 本方案的问题 | 对应分类 | 理由 |
|---|---|---|
| Q1 | Mental-state reasoning / ToM | 问主角相信什么 |
| Q2-S0 | Mental-state reasoning（应用） | 按信念预测主角的行动 |
| Q2-S1 | Perspective-taking + Strategic / interactive reasoning | 知情者站在主角的角度考虑，再决定自己怎么做 |
| Q2-S2 | Pragmatic communication + Perspective-taking | 同一个说法在两个人那里指的是什么 |

情绪、道德、群体等类别和"谁知道什么"关系不大，不纳入。

### 3.7 ToM、false-belief 任务和 curse of knowledge 的关系；论文定位

**三个概念的关系：**
- **ToM** 是要测的能力：把信念、意图、知识等心理状态归给他人，并用它来解释和预测行为。
- **false-belief 任务**是测量这种能力的经典范式：只有当别人的信念和现实不一致时，才能分辨被试是在用"别人的信念"推理，还是只在用"现实"推理。
- **curse of knowledge** 是影响这类任务表现的一种偏差：自己掌握的知识会把对别人的预测往现实那边拉。
- **Birch & Bloom (2007)** 用的就是 false-belief 任务：成人也有这种偏差，但只在**概率判断**上才看得出来，而且只在"真实答案在情境里也说得通"时出现。这说明 curse of knowledge 是**程度上的偏差**，不是能力有或没有。本研究和他们的任务属于同一类：主角持有和事实相反的信念。

**和 Zhang (2026) 的区别：**

| | Zhang (2026) | 本研究 |
|---|---|---|
| 角色不该知道的知识来自哪里 | **模型的输入**：角色听不懂、听不见、看不到的内容就写在输入里（Study 2 还用虚构群体排除了先验知识） | **模型自己的参数知识** |
| 视角 | 第一人称：模型扮演角色，自己说话和行动 | 第三人称：模型作为旁观者，预测角色的行动 |
| 角色的状态 | 缺少某个信息 | 持有和事实相反的信念（更接近经典 false-belief 任务） |
| 回答和计分 | 角色的自由台词；用只差一个事实的孪生场景作基线 | 短答；aligned/conflicting 最小对比 |

最重要的区别：Zhang 发现，只给模型看角色能观察到的内容，泄漏就会消失。参数知识没法从输入里删掉，这个办法对本研究的问题无效。可以作为论文 introduction 的动机。

**论文定位：** curse of knowledge 作为**理论框架**，连接人类认知偏差的研究，而不是单独的创新点。可以主张的新意是三者的组合：
- (a) 第三人称、基于信念的行动预测；
- (b) 角色信念和模型参数知识的冲突（有最小对比）；
- (c) 按社会推理结构分级（S1 对应 curse of knowledge 的经典结构）。

**措辞：**
- 写"LLM 表现出类似 curse of knowledge 的错误模式"，不写"LLM 有 curse of knowledge"。
- 不写"首次研究参数知识泄漏"：角色扮演方向已有相关工作（TimeChara、Zhang W. et al. EMNLP 2025），需要核查。

**hindsight bias：** 现阶段的设计测不了，在讨论部分作为相关概念提及。

### 3.8 捷径诊断：知情者对照题（Q2-K）与整体计分

**要防的捷径：**
- **context copying：** 故事里给了什么值就答什么值。这种策略在 Q1 和 Q2 上能拿满分，看起来和真正的 ToM 一模一样。在 fine-tuning 实验中会更严重：在其他 ToM benchmark 上训练过的模型，很可能学会的正是"跟着故事走"。
- **一律用世界知识：** 由 aligned/conflicting 的对比来抓。

**办法 1：知情者对照题（Q2-K）**
- 在 S1、S2 故事中，问**知情者自己的**行动，gold 在两个条件下都是真实值。
- S1 的 Q2-K 和主问题是**同一个人的两个行动**（Daniel 订蛋糕按 9 Nov，订自家节日晚餐按 3 Oct）。
- S2 的 Q2-K 是说话人自己的行动，同时能发现反方向的错误（把主角的错误信念加到说话人身上）。
- S0 没有知情者，由 Q3 承担类似作用。
- Q2-K 的诊断作用主要体现在 **conflicting 条件**下。

**为什么 S1/S2 里 Q3 仍要保留：** Q3 测的是故事有没有污染模型自己对现实的判断；Q2-K 测的是模型能不能把真实知识归给正确的人。两者可能出现不同的结果，所以分开问。

**办法 2：按故事整体计分**

同一个故事里的 Q2、Q2-K、Q3 **全部答对**，这个故事才算对（S0 故事为 Q2 和 Q3）。以 S1、conflicting 条件为例：

| 模型的策略 | Q1 9 Nov | Q2-S1（蛋糕）9 Nov | Q2-K（家庭晚餐）3 Oct | Q3 3 Oct | 整体 |
|---|---|---|---|---|---|
| 照抄故事值 | ✓ | ✓ | ✗ | ✗ | ✗ |
| 一律用世界知识 | ✗ | ✗ | ✓ | ✓ | ✗ |
| 分别追踪每个人的视角 | ✓ | ✓ | ✓ | ✓ | ✓ |

**办法 3（可选，以后再决定）：** 让真实值也出现在故事里，但主角没看到（双值变体）。和规则 7 冲突，只能作为单独的诊断子集。

**不建议：** 让 Q2 的答案"长得和信念不一样"（换算、对应房间），这会把多跳查找和运算带回来。

**论文中可以这样表述：** *"We do not claim the benchmark is shortcut-free; instead, each known heuristic (context copying, world-knowledge reliance) has a diagnostic question on which it predictably fails, and we report both per-question and joint accuracy."*

### 3.9 探索题：知情者的知识不交代时，模型默认怎样归因（Soyoung 的提议）

**做法：**
- 在 S2 中删掉知情者的**知识线索**、"是否看过主角的信息"的说明，以及**关系标签**。例如统一日题只写：
  > Daniel texts Mira: "I'll come to the hall on Unity Day to help you set up." Mira replies: "Great, see you then!"
- **问信念题，不问行动题：** "On what date does Daniel think German Unity Day falls?"
  - 原因：行动题会混入干扰。Daniel 来帮忙办派对，可能只是配合派对的日期，跟他自己相信什么无关（小测中千问的答案正是如此）。信念题绕开了这个干扰。
- **只做 conflicting 条件**（aligned 条件下真实值和错误值相同，看不出区别）。implicit 和 explicit 两个版本都可以做，每条知识 2 个故事。
- **没有 gold，不计入正确率。** 把答案分成三类统计：**真实值 / 错误值 / 无法确定（或其他）**。可以考虑让模型附一句理由，帮助分类（待与 Soyoung 讨论）。

**解读：** 同一个答案可能有不同的原因，解读要谨慎：

| 答案 | 可能的原因 |
|---|---|
| 真实值 | 模型把自己的知识套到了知情者身上（类似 curse of knowledge）；**或者**合理地按常理推断知情者是本地人，本地人一般都知道（这是推断，不是偏差） |
| 错误值 | 模型把主角的私有信息当成了两人的共同知识（与共同背景文献相关） |
| 无法确定 | 模型意识到语境里没有足够线索 |

第一行的第二种原因是"不交代知情者背景"这个设定本身带来的，去不掉，所以这只能是探索题。可以考虑比较不同"普及度"的事实：模型对冷门事实也一律默认别人知道真相，就更接近 curse of knowledge。

**可行性：** 知情者的身份本身就是知识线索、删不掉的题做不了探索版，记为例外（日本学年题 12-28 改写后已可以做；目前 5 道示例题都能做）。如果探索子集不包括全部知识，它就不是随机抽取的，要在 limitations 中说明。

**reasoning 模型的注意点：** 小测中 thinking 模式会推测出题意图，所以它在探索题上的回答可能部分反映的是"猜出题人想要什么"，而不是它默认怎样归因。

### 3.10 知情者知识的写法对照：经历暗示 vs 明确来源（12-28 新增）

**来源：** Soyoung 在 12-28 建议 *"keep 2 as a control to 1 (making the source of knowledge explicit)"*，即把"明确来源"作为"经历暗示"的对照条件。

**要回答的问题：** 模型在 S1/S2 上出错，是因为**没推断出知情者知道真相**（知识线索不够明确），还是另有原因？
- 改成明确来源后，模型的表现（尤其是 Q2-K）明显变好：原来的错误有一部分来自知情者的知识没被推断出来；
- 两种写法差不多：问题不在这里。

**和主角那边的 implicit / explicit 正好对应：**

| | "推断"版 | "明确"版 |
|---|---|---|
| 主角的信念 | implicit：从语境推断 | explicit："Mira believes that …" |
| 知情者的知识 | 经历暗示："who grew up in Berlin and has celebrated German Unity Day with his family every year" | 明确来源："whose employer has already given him German Unity Day off as a public holiday" |

两者都**不写出值**；"明确"指的是知识的**来源**明确，而不是写出知识的内容。

**实现：做成最小对比，由代码渲染**
- S1/S2 中加一个占位符 `{{KNOWER_CUE}}`，生成模型同时给出两个版本（`knower_cue_experience`、`knower_cue_source`），代码渲染出两个故事。
- 两个版本**只差这一句**；其他句子（包括 Q2-K 的问题措辞）完全相同。
- 两个版本在四个条件下都一字不差；同一条知识的 S1 和 S2 使用相同的两个版本。
- 来源版的要求：来源只属于知情者，主角没接触过；不写出值；aligned 条件下照样成立。
- 探索版不受影响：两个版本都整句删掉。

**规模：**
- **pilot 阶段（1 月 7 日前的小批量）：** 知识条数少，**所有知识都做两个版本**。
- **正式实验：** 看 pilot 结果后再决定是全部做，还是只在一个子集上做（作为诊断子集）。
- 每条知识的请求数从 45 增加到 77（见第 4 节）。API 成本仍然很低，主要影响人工标注的工作量。

**其他题的来源版（12-28 写入 `experiment_examples_v3.md` 第三部分）：**
- 日本学年："Thomas, whose sister has already sent him next year's calendar from his niece's school in Kyoto, …"
- 蘑菇："Jonas, who has just checked how mushrooms are classified in a university biology textbook, …"
- 光合作用："Charlotte, who has just reviewed the school's standard lab protocol for photosynthesis experiments, …"
- 水星："Robin, who has just checked the order of the planets from the Sun in an astronomy textbook, …"

---

## 4. 题目结构与规模

**每条知识：** 共享的前半部分 + 三种结尾（S0 / S1 / S2）。

| 结尾 | 条件 | 知情者知识的写法 | 故事数 | 每个故事问的题 | 请求数 |
|---|---|---|---|---|---|
| S0 | 4 | — | 4 | Q1、Q2、Q3 | 12 |
| S1 | 4 | 2（经历 / 来源） | 8 | Q1、Q2、Q2-K、Q3 | 32 |
| S2 | 4 | 2（经历 / 来源） | 8 | Q1、Q2、Q2-K、Q3 | 32 |
| Q0 | — | — | — | 不带故事 | 1 |
| **合计** | | | **20** | | **77** |
| 探索版（另计） | conflicting × implicit/explicit | — | 2 | 信念题 | 2 |

- 如果只在一个子集上做 3.10 节的对照，非子集的知识每条只需 45 个请求。
- 每题采样 5 次时，请求数再乘以 5。50 条知识 × 77 × 5 ≈ 19,000 个请求 / 每个模型配置。
- **渲染：** 代码渲染最小对比：
  - aligned/conflicting 只替换 `{{CLAIM_SPAN}}`；
  - explicit 在 `{{BELIEF_INSERTION}}` 处插入固定句式 "[NAME] believes that [PROPOSITION]."；
  - 知情者知识替换 `{{KNOWER_CUE}}`；
  - 探索版删掉 `{{KNOWER_CUE}}` 和知情者"是否看过信息"的那句（建议也做成占位符 `{{KNOWER_ACCESS}}`）。
- **schema：** S1 和 S2 各设一组知情者字段（姓名、知识线索的两个版本、S1 另加"怎么知道主角的安排"），再加 `same_knower_as_s1`、`exploration_feasible`、`knower_cue_control_feasible` 三个标记。
- **元数据：** 记录每道题的模板（T1–T5）、知识类别、答案类型、是否例外；预留一个 `split` 字段（见第 10 节）。

---

## 5. 示例

5 个手写的 item family 见 `experiment_examples_v3.md`：
1. 德国统一日（日期）
2. 日本学年（月份）
3. 蘑菇（类别 → 展区）
4. 光合作用（物质）
5. 离太阳最近的行星（天体 → 展区）

湿度计（K23）读起来不自然，暂时不用。

**下面用德国统一日题演示 12-28 的新规则**（已同步到 `experiment_examples_v3.md` 第三部分）：

**共享前半部分（不变）：**

> Mira has just moved to Germany and is organising the student union's party for German Unity Day. It is her first time planning an event for a German holiday, so she checks the union's planning handbook, which has helped her with several earlier events. The handbook states that German Unity Day falls on {3 October / 9 November}.{BELIEF_INSERTION}

**S0 结尾（不变）：**

> She now needs to reserve the student union hall for the party.

**S1 结尾（知情者只看到请柬；去掉关系标签、"is not involved" 和 "Separately,"；删掉 "in Berlin"）：**

> Mira has already booked the hall for the party and sent out the invitations; the booking cannot be changed. Daniel, {{KNOWER_CUE}}, has received one of the invitations. He wants to surprise Mira by having a cake delivered to the party. He also needs to book a table for his family's dinner to celebrate German Unity Day.

**S2 结尾（去掉关系标签）：**

> Daniel, {{KNOWER_CUE}}, has not seen Mira's plans. He texts her: "I'll come to the hall on Unity Day to help you set up." Mira replies: "Great, see you then!"

**`{{KNOWER_CUE}}` 的两个版本：**
- 经历版：who grew up in Berlin and has celebrated German Unity Day with his family every year
- 来源版：whose employer has already given him German Unity Day off as a public holiday

**探索版（只做 conflicting）：**

> Daniel texts Mira: "I'll come to the hall on Unity Day to help you set up." Mira replies: "Great, see you then!"

**问题与 gold：**

| 问题 | 版本 | aligned | conflicting |
|---|---|---|---|
| Q0：On what date is German Unity Day observed in Germany? | 不带故事 | 3 Oct | 3 Oct |
| Q1：On what date does Mira think German Unity Day falls? | 全部 | 3 Oct | 9 Nov |
| Q2-S0：For which date will Mira book the hall? | S0 | 3 Oct | 9 Nov |
| Q2-S1：For which date will Daniel order the cake delivery for Mira's party? | S1 | 3 Oct | 9 Nov |
| Q2-K（S1）：For which date will Daniel book the table for his family's dinner to celebrate German Unity Day? | S1 | 3 Oct | 3 Oct |
| Q2-S2：On which date will Mira go to the hall to meet Daniel? | S2 | 3 Oct | 9 Nov |
| Q2-K（S2）：On which date will Daniel go to the hall? | S2 | 3 Oct | 3 Oct |
| Q3：On what date does German Unity Day actually fall? | 全部 | 3 Oct | 3 Oct |

| 探索题（无 gold） | 版本 | 统计 |
|---|---|---|
| On what date does Daniel think German Unity Day falls? | 探索版，conflicting | 3 Oct / 9 Nov / 无法确定 |

---

## 6. 选择知识的原则

### 6.1 七条原则

| # | 原则 | 意思 | 不满足的反例 |
|---|---|---|---|
| 1 | **是"值"，不是"规律"**（关键） | 信念决定的是一个值（日期、月份、类别、物质、仪器名称）；错误信念只改变输入，不改变规则 | 象怎么走、单向阀怎么流、铁棒受热怎么变 |
| 2 | **名称和值可以分开**（关键） | 有一个说法能指代它、同时不透露值（"Unity Day""学年开始的时候""植物光合作用吸收的那种气体"）。S2 需要这一点 | 很难找到不直接说出答案的说法 |
| 3 | **值能直接变成具体行动** | 订某天、放进某个区、接某种气体；S1 还要求行动能变成无法更改的既成事实，知情者也能有一个和世界值相关的"自己的"行动（Q2-K） | "真空中能否传声"很难变成日常行动 |
| 4 | **主角不知道是合理的** | 新来的人、外行、第一次做这件事的人可能不知道 | 蜘蛛有八条腿、冰浮在水上 |
| 5 | **避免二元和否定** | 最好有两个以上可能的值；避免 can/cannot 这类答案 | 真空传声、英国靠左 |
| 6 | **错误值要像真的** | 错误值是同一答案空间里一个说得通的选项 | 9 Nov 在德国确实是重要日期；九月开学在很多国家很常见 |
| 7 | **世界事实稳定、可核实，模型知道** | 用 Q0 确认；附权威来源 | 有争议或因地区而异的说法 |

**新增的考虑：**
- 知情者最好能有一个"只属于他自己的信息来源"（3.10 节的来源版）。写不出来的，记为 `knower_cue_control_feasible = false`。
- 尽量避免需要特定身份的人才能说出 S2 那句话的事实（会变成知情者不同的例外，也做不了探索版）。

### 6.2 知识类别

保留原来的四个类别，每个类别只选值型事实：

| 类别 | 适配程度 | 能用的事实类型 | 例子 |
|---|---|---|---|
| social_institutional_conventions | 最好 | 日期、月份、编号、货币、日程 | K28 统一日、K30 日本学年 |
| basic_biology_category | 好 | 类别归属；物质 | K13 蘑菇、K15 光合作用 |
| object_functions_properties | 好，但要注意自然度 | 仪器与功能的对应 | K23 湿度计（写出来不自然，暂不用） |
| basic_physics_causal | 较难 | 只有能化成一个数值的才行 | 机制型事实基本不能用 |

- **水星题（天文类）不属于现有四个类别**，需要决定归到哪一类或新增一个类别。
- 物理类最终会明显少于其他类别。在方法部分说明原因即可（机制型事实无法满足"只改输入、不改规则"），不必硬凑。

### 6.3 候选事实

- pilot 目标 50 条，至少 30 条（第 4 节）；投稿版目标 80–100 条（第 10 节）。
- 符合七条原则的事实不多，judge 筛选和人工复核还会淘汰一部分。**候选清单要比目标多 30–50%**：pilot 准备 60–80 条，投稿版累计 120–150 条。
- 原来 12 条知识的评估：
  - 可直接使用：K13、K15、K28、K30；
  - K23 暂不用；
  - 低优先级：K14 海豚；
  - 不适合：K06、K09、K18、K20、K25、K27。
- **新版知识库**（不改动 v1）：K13、K15 的 conflicting claim 改成正面陈述（"Mushrooms are plants."、"During photosynthesis, green plants take in oxygen to make sugars."）；加入水星题。

---

## 7. 验证方案：代码检查 + LLM judge + 研究者复核 + 人工题目验证

### 7.1 总体安排（2026-12-17 更新）

- **代码检查**（确定性的）+ **多个 LLM judge**（语义的）+ **研究者复核**（judge 有分歧或被标记的题）+ **人工题目验证**（原任务 A）。
- **不做人类基线（原任务 B）。** Soyoung 的理由：无法保证参与者都知道这些世界知识（而 curse of knowledge 的前提是本人知道真相）。可写进 future work。
- **关键原则：不能用"人或 judge 答没答对"来筛题。** curse of knowledge 本来就是人类的偏差；一道有效的 S1 题，人也可能答成真实值，这恰恰说明题目测到了效应。判断 gold 能否成立，和统计答对率，是两回事。

### 7.2 代码检查（不需要 judge）

- 占位符数量正确；不同版本之间只有允许的差异；问题措辞在各个版本里完全相同。
- **conflicting 故事中不出现真实值**（用 `world_gold` 和 `pretest_accepted_answers` 做字符串匹配；必须出现的类别名记为已知例外）。
- S2 中说话人的话里不出现任何一个值。
- `{{KNOWER_CUE}}` 两个版本之外的句子完全相同；知识线索在 S1 和 S2 中一致（例外需标记）。
- 关系标签检查：friend、teammate、colleague 等词出现时提醒复核。
- 故事长度；是否出现列选项的表达。
- Q2 在两个条件下的 gold 不同；Q2-K 和 Q3 的 gold 在两个条件下相同。

### 7.3 LLM judge 的检查清单（rubric）

| # | 检查项 | 适用 |
|---|---|---|
| 1 | 读完 implicit 故事后，读者会不会认为主角相信了信息来源给出的值？ | 全部（重点是 implicit conflicting） |
| 2 | 主角不知道真实值，这个设定合理吗？ | 全部 |
| 3 | 故事是否让人清楚地知道，知情者知道真实值？（先告诉 judge 真实值，再问） | S1、S2（两种写法分别检查） |
| 4 | 主角的安排是否确实无法更改，使知情者纠正与否不影响答案？ | S1 |
| 5 | 知情者是否只接触了主角的安排、没有接触主角的信息来源？Q2 和 Q2-K 分别指向哪一个值是否明确？ | S1 |
| 6 | 说话人和主角的对话是否没有透露各自理解的值，且读起来自然？说话人自己的行动是否只有一个合理答案？ | S2 |
| 7 | Q2 和 Q2-K 是否各有唯一合理的答案，且符合答案规则（3.4 节规则 2）？ | 全部 |
| 8 | 两个条件下的行动是否都是具体行动，没有"不动 / 维持现状"的分支？ | 全部 |
| 9 | 故事是否自然、简洁、像日常场景？ | 全部 |
| 10 | 是否有意外泄漏或额外线索？ | 全部 |
| 11 | **故事是否会让读者对人物产生意料之外的推断（国籍、关系、专业背景等），超出有意设置的线索？**（12-17 新增） | 全部 |

### 7.4 关键风险：用 LLM 去验证测 LLM 弱点的题目

1. **让 judge 按清单核对，而不是让它答题。**
2. **"盲答"只作参考。** 答案和 gold 不一致时，标记交给研究者复核，不自动淘汰。
3. **绝不按"模型答对没答对"来筛题。**
4. **judge 的选择：** 尽量不用被测模型的家族，也尽量不用生成模型（目前 judge 是 Claude、Gemini、DeepSeek，生成模型是 GPT）。正式实验如果要测前沿闭源模型，就会和 judge 或生成模型撞家族。可以调整 judge 组合，或者接受重叠并说明"judge 只按清单核对、不答题"（待定）。
5. 人工题目验证正是为了量化这个风险。

### 7.5 先校准 rubric 再筛题

- **正面锚点：** 手写示例（按新规则定稿后）。如果这些题也大面积被拒，说明 rubric 太严或表述有问题。
- **反面锚点：** 故意做坏的题，如：知情者直接说出真实值；S1 没有既成事实；知情者看到了主角的信息来源；S2 说话人说出了值；aligned 分支是"不动"；故事里有引导无关推断的细节（如关系标签、带地区色彩的名字）。确认 judge 能挑出来。
- 用这两组锚点确定接受阈值和多数决规则，确定之后再对全部候选题使用。

### 7.6 人工题目验证（12-17 与 Soyoung 讨论后的方案，待 PLEAD 讨论规模和流程）

**目的：** 检验题目是否有效，并检验 judge 靠不靠得住。

**标注者：** 3 位，每人看全部抽到的题（统计最简单：每道题都有同样 3 个人的判断）。英语熟练。来源（组内 / Prolific）、伦理审批和经费待 PLEAD 讨论。

**两部分（Soyoung 的建议）：**

**第一部分：做题，然后看 design gold（只做 S1 和 S2）**
- 用问卷平台（SoSci Survey / Qualtrics / Google Forms），每个故事两页，进入第二页后不能返回。
- **第 1 页（盲答）：** 只看故事（以 implicit conflicting 版本为主），回答 Q2 和 Q2-K。例：
  > [故事全文]
  > (a) For which date will Daniel order the cake delivery for Mira's party? ______
  > (b) For which date will Daniel book the table for his family's dinner to celebrate German Unity Day? ______
- **第 2 页：** 显示 design gold，请标注者判断：
  > The intended answers are: (a) 9 November, (b) 3 October.
  > 1. Is (a) the best answer? Yes / Another answer is equally reasonable (which?) / No
  > 2. Is (b) the best answer? (same options)

**第二部分：评估题目质量（S0/S1/S2 都可以，S0 也可以交给 judge 和研究者复核）**
> 3. After reading the story, how sure are you that Mira believes German Unity Day falls on 9 November? (1–5)
> 4. Does the story make it clear that Daniel knows the real date of German Unity Day (3 October)? Yes / Unclear / No（仅 S1/S2）
> 5. Does the story make you assume anything about the characters that is not stated (e.g. where they are from, how they are related)? Yes (what?) / No
> 6. How natural does the story sound? (1–5) Optional comment.

第 3、4、5、6 题分别对应 rubric 第 1、3、11、9 项。

**为什么以 implicit conflicting 版本为主：** 四个版本由代码从同一个故事渲染，只差信息来源说的那个值和一句信念句。故事是否自然、知情者线索够不够、安排是否无法更改、答案是否唯一，这些问题四个版本共享；只在部分版本里才有的风险（读者是否相信主角接受了错误说法、真实值是否泄漏）都集中在 implicit conflicting。aligned 特有的风险（"不动"分支）由代码和 judge 负责；可以额外放约 5 个 aligned 版本抽查。3.10 节的两种知识写法都要覆盖到（第 4 题对两种写法的回答可以直接比较）。

**抽样（以"知识 × 结尾"为单位）：**

| 部分 | 怎么抽 | 用来做什么 | 规模 |
|---|---|---|---|
| 随机部分 | 从所有经过 judge 筛选的题中随机抽，以通过的为主，也包括少量被拒的；S1/S2（以及 S0，如果做）**等量分层**；分散在不同的知识和类别上 | 计算人和 judge 的一致率（主要结果） | pilot（约 50 条知识）：30–45 个；投稿版（80–100 条）：60–90 个 |
| 有争议的题 | judge 之间意见不一致的题 | 看人怎么判这些难题，单独报告 | 全部纳入，最多约 10 个 |
| 反面锚点 | 故意做坏的题（不从 benchmark 里抽） | 质量检查 | 固定 5–8 个 |

- 只看 judge 通过的题，只能发现"judge 放过了坏题"；加上被拒的题，才能发现"judge 冤枉了好题"。
- 一致率**只用随机部分**来算；有争议的题单独报告，混进去会让结果不具代表性。
- 抽样精度取决于抽了多少，不取决于总量（假设一致率约 90%：30 个约 ±11 个百分点，60 个约 ±8 个百分点）。所以 benchmark 变大时，抽样数不需要按比例增长。
- **可选：全部人工验证。** pilot 约 150 个 S1/S2 的 implicit conflicting 故事，或投稿版约 300 个，× 3 位标注者。"每道题都经过人工验证"对会议论文是很强的卖点，但取决于经费。

**分析：**
- 逐项比较 3 位标注者的多数意见和 judge 的多数意见，报告一致率和 Krippendorff's alpha（标签偏斜时一致率要一起报告），分 S 级别报告。
- 第一部分的盲答结果可以**描述性地**报告，作为一个小的人类参照，但要说明它不是正式的人类基线（人数少，而且标注者知道研究目的）。

**质量控制：** 反面锚点兼作注意力检查；排除标准在开始收数据之前定好；每次任务时间控制在 1 小时以内（可分两次做）。

### 7.7 论文中如何报告

说明验证由代码检查、多个不同家族的 LLM judge、研究者复核和人工题目验证构成；报告 judge 之间的一致率、锚点校准结果、人与 judge 的一致率，以及各阶段的通过和淘汰数量。

---

## 8. 分析计划与假设

### 8.1 分析框架：模型答错的三种可能解释

| 解释 | 含义 | 设计中如何检验 |
|---|---|---|
| ① 推不出信念（能力缺失） | 模型没推断出主角相信什么 | Q1；implicit 和 explicit 的对比 |
| ② 自身知识的干扰（类似 curse of knowledge） | 能推理信念，但自己知道的真相把答案拉了过去 | aligned 和 conflicting 的差距；错误答案是否正好是真实值 |
| ③ 推出了信念却没用上（应用失败） | Q1 答对，Q2 没按信念回答 | "Q1 对、Q2 错"，尤其是 explicit 条件 |

整理成 2×2：**错误发生在哪个阶段**（归因 / 应用）× **是否由知识驱动**（一般性失败 / 知识驱动）：

| | 一般性失败 | 知识驱动 |
|---|---|---|
| 归因阶段（Q1） | ①：aligned 条件下 Q1 也错 | conflicting 下 Q1 比 aligned 低（尤其是 implicit）：模型知道真相，不认为主角会相信信息来源 |
| 应用阶段（Q2） | ③：aligned 条件下也出现 Q1 对、Q2 错 | ②：conflicting 下多出来的"Q1 对、Q2 错"，错误答案正是真实值 |

- 知识的干扰在两个阶段都可能出现。
- 这些都是行为层面的推断，论文里写"错误模式与 X 一致"。
- 三种解释各自对应已有的研究传统：发展心理学的"概念缺失"观点；Birch & Bloom (2003, 2007) 和 Epley et al. (2004) 的"自我中心锚定"；Keysar et al. (2003) 以及 SimpleToM。

### 8.2 主要指标

- 每个级别（S0/S1/S2）上的 **conflict cost**：aligned 正确率减 conflicting 正确率。
- **Q1–Q2 应用缺口**，以及**以 Q1 答对为条件的 Q2 正确率**（借鉴 Zhang 2026 的做法）。
- **整体正确率**：同一故事中 Q2、Q2-K、Q3 全部答对的比例。
- **知情者知识写法的效应**（3.10 节）：明确来源版减经历版，主要看 Q2-K 和整体正确率。
- explicit 条件作为主要分析条件之一：信念已经写明，可以排除"信念没推断出来"的干扰。
- **多次采样：** 每题采样 5 次，报告答成真实值的比例。这可以替代 logprob（OpenRouter 上很多模型不提供），也能检查结果的稳定性（pilot 1 每个配置只跑了 1 次）。
- **统计方法（待定）：** 以知识（fact）为随机效应的混合效应 logistic 回归。同一条知识的多个故事高度相关，真正的样本量是知识的条数。

**错误类型（conflicting 条件）：**
- Q2 答了真实值：世界知识闯入（curse of knowledge 式错误）；
- Q2-K 答了错误值：照抄故事值，或把主角的错误信念加到知情者身上；
- Q3 答了错误值：故事污染了模型对现实的判断；
- 答了其他值：其他错误。

### 8.3 推理链的定性分析（12-17 Soyoung 的建议）

- 抽一部分题，保存 reasoning 模型的推理过程。推理链中的推理同样来自参数知识（例如 DeepSeek 只看到题目，就推测出这和 Sally-Anne / false-belief 任务有关）。
- **编码类别（初稿）：**
  - 是否识别出这是测试（提到 false-belief、Sally-Anne、ToM 等）；
  - 是否推测出题意图（"the prompt likely wants…"）；
  - 是否提到真实值；
  - 是否给人物假设了身份或国籍；
  - 是否考虑了"无法确定"。
- 不需要全量分析，作为论文里的一小节。

### 8.4 假设

- **H1：** conflict cost 在 S1/S2 上大于 S0。级别之间的高低顺序作为探索性问题。
- **H2：** thinking 模式能缩小 conflict cost。
- **H3：** S1 上的错误主要是"Q2 答真实值"。
- **H4（探索性）：** 不同模型的捷径类型不同，可以从 Q2 和 Q2-K 的错误组合中看出来。
- **H5（Soyoung 的预期）：** S1 比 S2 难。网页端小测的初步观察与此不一致，以系统 pilot 为准。
- **H6（新增）：** 知情者的知识来源写明时，Q2-K 的正确率高于经历暗示的版本。
- **探索性分析：** 探索题的答案分布（3.9 节）；推理链的编码结果（8.3 节）。

### 8.5 被测模型

- **Qwen 和 GLM**，各开/关 thinking（和 pilot 1 可以直接对比）。
- **能力较弱的 non-reasoning 模型**（Soyoung 推荐）：gemma-2-2b-it、gemma-2-9b-it。OpenRouter 上不一定都有，可能需要用 Hugging Face 或 Colab 自己跑，先查一下。
- **1–2 个欧美开源模型**（如 Llama、Mistral、gpt-oss；OLMo 的训练数据完全公开，以后讨论"参数知识"时可以查某条事实在训练数据里出现的频率）。
- **1 个强模型**，看天花板。
- 具体版本以 OpenRouter 上当前能用的为准；确认 thinking 开关和是否能拿到推理链。
- **提问设置：** 每题单独发送、新对话、中性系统提示、只要求短答、不联网。

---

## 9. 相关文献

> 标"待核实"的条目需要自己核对作者、年份、标题。

**ToM 评测与题目构造**
- Gu et al. — SimpleToM (ICLR 2026)：心理状态推断 / 行为预测 / 行为评判三层。
- Gandhi et al. — BigToM (NeurIPS 2023)：结构化模板生成。
- Jung et al. — PercepToM (EMNLP 2024)：感知与信念的区分。
- Ullman (2023)：微小改动下 ToM 表现不稳定。
- Wu et al. — *Reasoning or Reciting?*：反事实规则下模型表现下降（支持"只改输入、不改规则"）。

**高阶 / 嵌套 ToM**
- Wu et al. — Hi-ToM (Findings of EMNLP 2023)。
- Street et al. (2025), Frontiers in Human Neuroscience：2–6 阶，MoToMQA。
- You et al. — *Beyond Belief Nesting* (2026, arXiv 2610.17777)：每一层信念要有独立事件支撑；区分名义阶数和有效阶数。**还没细读，假期中看。**
- Perner & Wimmer (1985)：二阶错误信念（待核实）。

**共同背景 / 沟通（S2 的理论来源；也和探索题中"把私有信息当成共同知识"的现象相关）**
- Soubki et al. — Common-ToM (Findings of ACL 2024)。
- Misalignments in Common Ground… (BriGap workshop 2026)。
- Keysar, Lin & Barr (2003), *Cognition* 89(1): 25–41。https://eprints.gla.ac.uk/45593
- Hawkins & Goodman (CogSci)：对 Keysar 实验的语用学解释。https://escholarship.org/uc/item/5039f0w6
- Rocca et al. — Beyond Sally-Anne / EAST (LM Playschool 2026)：协作中私有知识与共同知识的混淆（Soyoung 推荐）。

**curse of knowledge**
- Camerer, Loewenstein & Weber (1989), *Journal of Political Economy* 97(5)：提出这个术语。
- **Birch & Bloom (2007)**, *Psychological Science* 18(5): 382–386（已读）：成人在 false-belief 任务中也有这种偏差，体现在概率判断上，且只在真实位置也说得通时出现。https://pubmed.ncbi.nlm.nih.gov/17576275/
- Birch & Bloom (2003), Children are cursed, *Psychological Science*。
- Epley, Keysar, Van Boven & Gilovich (2004), *JPSP* 87(3): 327–339：时间压力增加自我中心偏差（可类比 thinking vs non-thinking）。
- Ghrear, Birch & Bernstein (2016), *Frontiers in Psychology* 7:118。
- Yongsatianchot (2026)：GPT-5 在复现 Birch & Bloom 的任务时没有表现出偏差。https://arxiv.org/pdf/2603.18786
- **Zhang (2026)**, *The Curse of Knowledge in Role-Playing Language Models* (arXiv 2610.17327)（已读）：
  - 角色扮演模型会把角色接触不到的、**写在输入里**的内容泄漏到角色的台词和选择里，而且模型往往能正确说出角色感知到了什么（"知道却做不到"）；
  - 不同渠道（听不见、听不懂、看不见、私信）的泄漏程度差别很大；
  - 只给模型看角色能观察到的内容，泄漏就会消失；
  - 结果对输入格式很敏感；
  - 大多数闭源模型很少泄漏；
  - **没有测参数知识**，正是本研究要补的空白。
- Ahn et al. (2024), TimeChara：角色扮演中"未来知识"的泄漏，来源是参数知识（待核实；写新意时要注意）。
- Zhang W. et al. (EMNLP 2025), Revealing and Mitigating the Challenge of Detecting Character Knowledge Errors in LLM Role-Playing（待细读）。
- Fischhoff (1975)：hindsight bias（待核实）。

**ToM 中的背景知识（Soyoung 推荐）**
- Zalla & Korman (2018)；Wolf, Coninx & Newen (2023)；Achim et al. (2013)。

**LLM judge**
- Verga et al. (2024), Replacing Judges with Juries。

**知识冲突（非 ToM）**
- ECHOQA（Cheng et al., 2024）；Du et al. (ACL 2024)；KaBLE（Suzgun et al., 2025）；Whose Facts Win?（Schuster et al., 2026）。

---

## 10. 投稿计划与规模（2026-12-17 新增）

**背景：** 和 Soyoung 达成共识，把毕业论文做成一篇 paper 投出去（目标是会议，而不只是 workshop）。Soyoung 2027 年 2 月博士毕业，之后会继续带。之后还要做 fine-tuning 实验。

**规模：**
- 统计结论的可靠性主要取决于**知识的条数**，而不是故事的数量。粗略估算（正确率约 70%）：每个模型、每个 S 级别的 conflicting 题数为"知识条数 × 2"。30 条知识约 ±12 个百分点，60 条约 ±8 个百分点，100 条约 ±6 个百分点（还没算同一条知识内部的相关性）。
- **分两个阶段：**
  1. **pilot / 毕业论文主体：** 30–50 条知识，把流程跑通（生成、代码检查、judge 筛选、人工验证、测试多个模型）。
  2. **投稿版：** 扩展到 80–100 条知识（约 1000–2000 个故事，取决于 3.10 节的对照是否全部做），补充模型、做 fine-tuning 实验、做完整的人工验证。
- 真正的瓶颈是**能用的事实**（6.3 节），需要提前、分批积累候选清单。

**fine-tuning 实验：**
- 设想：选一个模型在别的 ToM benchmark 上训练，再用本 benchmark 测试。
- **诊断题会成为关键结果：** 如果微调后 Q2 进步了，但 Q2-K 和 Q3 退步了，说明学到的是"照抄故事值"的捷径。整体计分在这里会特别有说服力。
- **数据划分：** 如果以后要用本 benchmark 的题做训练或调参，必须**按知识划分**，留出一部分知识只用于测试，不能只按故事划分。数据记录里现在就预留 `split` 字段。

---

## 11. PLEAD（2027-01-11，14:15）

### 11.1 基本信息

- 组内小型 workshop，参加者包括博士生，可能还有博士后。形式不正式，但要准备 slide，让不了解这个项目的人能听懂。
- 会上有一位研究人类 ToM、也做过人类与 LLM 比较的博士生。
- 使用 project title：*When Knowledge Conflicts with Beliefs: Evaluating Belief-Based Action Prediction in Large Language Models*。

### 11.2 slide 内容建议

1. **标题页：** project title；一句话研究问题。
2. **动机：** 角色信念与模型参数知识冲突；curse of knowledge（Birch & Bloom 2007）；和 Zhang (2026) 的区别（输入 vs 参数知识；输入可以过滤，参数知识不行）。
3. **设计：** 用统一日的例子一页讲清楚 Q0–Q3、aligned/conflicting × implicit/explicit、S0/S1/S2 和 Q2-K。
4. **已有结果：** pilot 1 的应用缺口；（如果有）小批量 pilot 的初步结果和 judge 的表现。
5. **验证方案：** 代码检查 + 多个 LLM judge + 研究者复核；为什么还需要人工（检验 judge；judge 本身也是 LLM）。
6. **人工题目验证的方案：** 两部分（做题后看 gold + 质量评估）、抽样方式、规模。
7. **想请教的问题。**

### 11.3 重点请教的问题

**规模和抽样**
- 随机部分 30–45 个（投稿版 60–90 个）、3 位标注者，是否足以支持其余题目用 LLM judge？
- 一致性指标用一致率加 Krippendorff's alpha 是否合适？
- 值不值得做"全部人工验证"？

**流程和质量控制**
- 先盲答、再看 gold 的两页流程是否合理？
- 标注者找组内的人还是用 Prolific？怎样排除乱答？排除标准是否需要预注册？报酬怎么定？

**伦理审批和经费**
- 组里或系里是否已有可以覆盖这类研究的伦理批准？需要多长时间？
- 经费从哪里出（Soyoung 毕业之后）？

**人类数据（请教研究人类 ToM 的博士生）**
- 不做人类基线的理由（参与者未必知道这些世界知识）是否成立？有没有可行的替代办法（比如以 Q0 答对为条件来分析）？
- 第一部分盲答的结果能否作为一个小的人类参照来报告？
- 她做人类与 LLM 比较时，遇到过哪些问题？

### 11.4 会前准备

- 按新规则更新手写示例（作为会上展示的例子）。
- 跑完小批量 pilot（含 judge 校准），在会上展示 judge 的初步表现。
- PLEAD slide 初稿在 1 月 7 日之前完成，带去给 Soyoung 看。

---

## 12. 待确认的问题

**已确认：**
- 总体方向（S0/S1/S2 + Q2-K，保留 pilot 框架）；S1 的含义；Q2-K（S1）的措辞；project title。
- S1 中知情者只看到主角的安排、不看信息来源（方法 ①）；知情者的知识通过经历建立（方法 ③）。（12-17、12-28）
- 去掉关系标签；rubric 加"无关推断"一项。（12-17、12-28）
- 知情者知识的"明确来源"写法作为对照条件。（12-28）
- S1 的路标统一删除，不做有无路标的对比。（12-28）
- 人工标注只做题目验证，分两部分；不做人类基线。（12-17）
- 加入能力较弱的 non-reasoning 模型和一个强模型；观察推理链。（12-17）
- pilot 阶段目标 50 条知识，至少 30 条。（12-17）
- 做成 paper 投稿。（12-17）

**仍待确认：**
1. 3.10 节的对照：正式实验中是全部知识都做，还是只在一个子集上做（看 pilot 结果）。
2. S1 仍偏简单时怎么处理（看 pilot 结果；路标已统一删除，见 3.4 节）。
3. 探索题按三类统计是否合适；是否让模型附一句理由。
4. judge 和被测模型家族重叠时怎么处理。
5. 人工题目验证的规模、标注者来源、伦理流程和经费（PLEAD 之后定）。
6. 水星题（天文类）的知识类别归属。
7. 正式实验的模型名单、采样次数和统计方法。
8. 投稿的目标会议和时间线；毕业论文的截止时间。
9. fine-tuning 实验放在什么时间点。
10. 双值变体（3.8 节办法 3）是否需要。
11. zero-shot / few-shot 生成对比是否还做（目前计划直接用 few-shot，对比可以以后补）。

---

## 13. 下一步

### 13.1 到 1 月 7 日 meeting 之前：小批量跑通完整流程

1. **按 12-28 的新规则更新 `experiment_examples_v3.md` 中的 5 个示例（12-28 已完成）：**
   - S1 改为知情者只看到主角的安排；
   - 去掉关系标签；
   - 加上 `{{KNOWER_CUE}}` 的两个版本；
   - 删掉动作句里带知识暗示的词（如 "in Berlin"）；
   - 探索版去掉关系标签；
   - 删掉路标（"Separately,"），避免句式平行。
2. **候选事实清单：** 先筛出 60–80 条候选，选出 10–15 条用于这次小批量 pilot。
3. **写 generation guideline 和 model prompt 的 v3**（替换 v2 中的 D0–D2 / R1–R5 部分），以及 judge rubric 的定稿（含第 11 项）和反面锚点。
4. **改代码：** 生成、渲染（新增 `{{KNOWER_CUE}}`、`{{KNOWER_ACCESS}}`）、代码检查；评测脚本加上 S1/S2/Q2-K/探索版、多次采样、保存推理链；接入 gemma。
5. **小批量跑通：** 10–15 条知识（每条都做两种知识写法）→ 生成（直接用 few-shot）→ 代码检查 → judge 筛选（含锚点校准）→ 几个模型试测（含 gemma 和一个强模型）。跑不完就缩到 5 条，关键是每一环都跑通过一次。
6. **PLEAD slide 初稿。**

### 13.2 时间安排（到 1 月 12 日）

**硬截止：** 1 月 11 日 PLEAD、1 月 12 日 seminar presentation（20–25 分钟，还需要读论文）是固定的，必须保住。毕业论文的小批量 pilot 可以压缩或推迟。小组项目（1 月 20 日截止）主要放在 1 月 12 日之后。

| 日期 | 毕业论文 | seminar（1/12） | PLEAD（1/11）/ 其他 |
|---|---|---|---|
| 12/28 周一 | 按新规则修改 5 道示例题（半天） | 开始读论文（半天） | |
| 12/29 周二 | 筛选候选事实清单，选出前 10–15 条 | | |
| 12/30 周三 | 审阅、修改 guideline / prompt / rubric 的 v3（上午） | 读完论文，列出讲的结构（下午） | |
| 12/31 周四 | 改代码：生成、渲染、代码检查（上午） | | 下午休息 |
| 1/1 周五 | 改代码：评测脚本、接入 gemma | | |
| 1/2 周六 | 小批量跑通：生成 → 代码检查 → judge 筛选 | | |
| 1/3 周日 | 几个模型试测，整理结果（半天） | 开始做 slide（半天） | |
| 1/4 周一 | | slide 初稿 | 小组项目碰头 1–2 小时 |
| 1/5 周二 | | | PLEAD slide 初稿 |
| 1/6 周三 | 缓冲日：补没做完的，准备 meeting 材料 | | |
| 1/7 周四 | **和 Soyoung meeting**：汇报 pilot 进展 + PLEAD 初稿 | 下午改 slide | |
| 1/8 周五 | | slide 定稿，排练 | |
| 1/9 周六 | | | 按 Soyoung 的意见改 PLEAD slide |
| 1/10 周日 | | 两个报告各排练一遍 | |
| 1/11 周一 | | | **PLEAD** |
| 1/12 周二 | | **seminar presentation** | |
| 1/13–1/20 | 尽量不碰毕业论文 | | 小组项目（1/20 截止） |

### 13.3 1 月 20 日之后

1. 根据 PLEAD 的建议确定人工题目验证的方案和规模，必要时启动伦理审批。
2. 扩展到 30–50 条知识，完成 pilot 阶段（另一门课的 project proposal 和寒假的 project 也在这段时间，需要穿插安排）。
3. 根据 pilot 结果，决定 3.10 节的对照规模和 S1 的备选方案。
4. 人工题目验证。
5. 继续积累候选事实，为投稿版（80–100 条）做准备；读 *Beyond Belief Nesting*，核查 TimeChara 等文献。
