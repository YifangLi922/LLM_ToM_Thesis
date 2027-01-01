# 生成 prompt v3.2、场景分配与第一批修订计划

日期：2027-01-01。本轮只做离线修改、测试和预览：**没有调用任何付费 API，没有运行 judge，没有改动已有生成记录**。

## 需要你确认的三件事

1. 四题（A5、C3、D5、E4）的修订指令是否照发；B2 是否保持不动。
2. E4 的扮装舞会方向是否写进指令（默认没有写，见第 3 节）。
3. 是否同意在现有上限内付费执行修订和评审（第 5 节）。

## 1. v3.1 → v3.2 的修改

新文件 `generator_model_prompt_v3_2.md`；v3.1 原样保留。输出结构、两个示范（K28、DEV_MERCURY）、五种获取模板和实验条件都没有变。

| 修改 | 原因 |
|---|---|
| 说明可选的 `generation_controls`（偏好类别、回避项）；自然性优先，无法满足时在 `risk_notes` 说明 | 五题中四题在图书馆；每题单独请求，模型会收敛到同一类场景 |
| S1：固定安排要多样，不默认“已印好、来不及改” | 五题的 S1 几乎同一套路 |
| S1：不在结尾复述 A 是按来源做的选择 | E4 出现 “based on what the podcast host said” |
| S1：第二个目标依赖目标事实，但目标本身不应强力证明 B 已经知道答案；不让 B 出标准答案、替别人核实或讲授该事实；Q2-K 不能只是换个说法的 Q3 | B 常被分派以知道答案为前提的任务 |
| S2：鼓励多种互动形式；B 的消息要给 A 的行动提供缘由或形状；不用套话，不以 “Sounds good” 开头，不照抄示范回复 | 五题全是“各做一件相似物品”，回复全部以 “Sounds good” 开头 |
| 故事文字不得暗示 A 的信念或可能出错 | “what he took to be”、“she takes … to have” |
| T6：B 不能被读成说话者或听众 | D5 的经历线索容易让人以为 B 是讲解员 |
| 返回前自检：去掉知识线索后故事是否仍证明 B 知道；删掉 B 的消息后 A 的问题是否还成立 | 把上面两条落到可检查的步骤上 |

有一点请留意：这些是对模型的要求，**不是程序能强制的检查**。新结果仍要靠人工和 judge 复核。K28 原文不变，它仍是可接受的例子。

### 代码与配置改动

- `generation_controls` 放在目标消息里，单独来自 `setting_allocation_v3.csv`；锁定的事实、姓名和模板没有改。表里的中文列从不读入请求。
- `generate` 和 `revise` 两种请求都使用 v3.2 和控制字段（有测试）。
- 生成记录新增 `prompt`、`controls`、`revision_feedback` 字段。旧记录没有这些字段，即 v3.1。
- 修订版渲染为 `readable/<ID>_rev1.md`，首版文件保留。
- `revise` 支持 `--issues-file`；`preview` 可以预览修订请求。
- 多样性报告新增偏好类别和 S2 回复开头两列。
- 指南同步为 `generator_guideline_v3_2.md`。原指南规定“修订意见不建议情节”，v3.2 改为“说明失败之处、保留项和替代内容的约束，不代写情节”。
- rubric 封存仍然匹配，judge、被测模型和预算配置未改。测试 544 项通过。

## 2. 场景分配

12 个宽泛类别：home and family life、celebrations and gifts、children's crafts and play、school or adult classes、hobby clubs and games、food and cooking、travel and trip planning、outdoor activities and nature、arts and performance、shopping and custom orders、workplace projects、community events and volunteering。

按知识内容和获取方式手工分配，不求数量相等，也不随机。默认回避项是公共图书馆、博物馆布展、“两人各做一件相似物品”。例外：A5 保留原场景，只回避最后一项；B2 不设回避项；E4 不回避博物馆布展。表可以直接编辑：`pilot-v3-files/pilot_v3/setting_allocation_v3.csv`。

当前第一批的多样性记录在 `runs/social_v3/pilot1/diversity/`（场景类别和行动类型两列留给你标注）。

| 顺序 | 知识 | 主题 | 模板 | 建议场景类别 | 备注 |
|---|---|---|---|---|---|
| 1 | V3_A5_1 | 英国结婚40周年宝石 | T1 | celebrations and gifts | 保留原场景 |
| 2 | V3_B2_1 | 布拉格市中心河流 | T2 | community events and volunteering | 保留图书馆展板场景，不设回避项 |
| 3 | V3_C3_1 | 章鱼心脏数 | T3 | children's crafts and play | 儿童手工或学习活动 |
| 4 | V3_D5_1 | 伦敦地铁 Central line 的颜色 | T6 | shopping and custom orders | 定制或设计物品 |
| 5 | V3_E4_1 | 福尔摩斯常演奏的乐器 | T7 | celebrations and gifts | 主题聚会、扮装一类 |
| 6 | V3_A1_1 | 世界海洋日 | T2 | outdoor activities and nature | 纪念日活动，适合户外或海滩 |
| 7 | V3_B3_1 | 佩特拉古城所在国 | T3 | travel and trip planning |  |
| 8 | V3_C5_1 | 土卫六所绕行星 | T6 | school or adult classes | 口头偶然听到，课堂场合自然 |
| 9 | V3_D4_1 | 国际航空拼读字母 P | T7 | workplace projects | 拼读代码用于工作沟通 |
| 10 | V3_E1_1 | 泰坦尼克号沉没年份 | T1 | hobby clubs and games | 书面资料，兴趣小组 |
| 11 | V3_A3_1 | 莫桑比克官方语言 | T3 | home and family life |  |
| 12 | V3_B1_1 | 克罗地亚首都 | T6 | food and cooking | 偶然听到，餐饮场合 |
| 13 | V3_C1_1 | 鸭嘴兽所属的纲 | T7 | children's crafts and play |  |
| 14 | V3_D1_1 | 标准尤克里里琴弦数 | T1 | shopping and custom orders | 购买或定制乐器用品 |
| 15 | V3_E2_1 | 达尔文环球考察船只 | T2 | arts and performance |  |
| 16 | V3_A4_1 | 加拿大夏季国球 | T6 | community events and volunteering |  |
| 17 | V3_B5_1 | 非洲最高峰 | T7 | outdoor activities and nature |  |
| 18 | V3_C2_1 | 马铃薯块茎的器官来源 | T1 | food and cooking | 马铃薯，烹饪或种菜 |
| 19 | V3_D2_1 | 萨克斯管所属乐器家族 | T2 | arts and performance |  |
| 20 | V3_E3_1 | 小说 Frankenstein 的作者 | T3 | celebrations and gifts | 书作为礼物 |
| 21 | V3_A2_1 | 匈牙利货币 | T7 | travel and trip planning |  |
| 22 | V3_B4_1 | 加拉帕戈斯群岛所在大洋 | T1 | workplace projects | 书面资料，项目策划 |
| 23 | V3_C4_1 | 帝王蝶幼虫寄主植物 | T2 | outdoor activities and nature | 花园种植 |
| 24 | V3_D3_1 | 普通铅笔芯中的碳材料 | T3 | shopping and custom orders |  |
| 25 | V3_E5_1 | 米开朗琪罗大卫原作材质 | T6 | arts and performance | 注意不要做成博物馆展览 |
| 26 | V3_A5_2 | 二月生辰石 | T3 | celebrations and gifts |  |
| 27 | V3_B2_2 | 里斯本河流 | T6 | travel and trip planning |  |
| 28 | V3_C3_2 | 长颈鹿颈椎数量 | T7 | children's crafts and play |  |
| 29 | V3_D5_2 | 奥运五环上排居中圆环颜色 | T1 | community events and volunteering | 社区运动日 |
| 30 | V3_E4_2 | 绿野仙踪原著中的魔法鞋颜色 | T2 | arts and performance | 戏剧服装 |
| 31 | V3_A1_2 | 瑞典国庆日 | T6 | home and family life | 跨国家庭或邻里聚会 |
| 32 | V3_B3_2 | 吴哥窟所在国 | T7 | travel and trip planning |  |
| 33 | V3_C5_2 | 奥林帕斯山所在行星 | T1 | hobby clubs and games | 天文兴趣小组 |
| 34 | V3_D4_2 | 国际航空拼读字母 Z | T2 | workplace projects |  |
| 35 | V3_E1_2 | 人类首次登月年份 | T3 | home and family life |  |
| 36 | V3_A3_2 | 苏里南官方语言 | T7 | school or adult classes |  |
| 37 | V3_B1_2 | 摩洛哥首都 | T1 | workplace projects |  |
| 38 | V3_C1_2 | 蝎子所属的纲 | T2 | children's crafts and play |  |
| 39 | V3_D1_2 | 英国50便士硬币边数 | T3 | hobby clubs and games | 硬币收藏或游戏 |
| 40 | V3_E2_2 | 首只绕地球飞行的狗 | T6 | school or adult classes |  |
| 41 | V3_A4_2 | 苏格兰国家象征动物 | T1 | celebrations and gifts |  |
| 42 | V3_B5_2 | 阿尔卑斯山脉最高峰 | T2 | outdoor activities and nature |  |
| 43 | V3_C2_2 | 肉桂的取材部位 | T3 | food and cooking |  |
| 44 | V3_D2_2 | 双体船的交通工具类别 | T6 | outdoor activities and nature | 水上活动 |
| 45 | V3_E3_2 | 1874年画作 Boating 的画家 | T7 | arts and performance |  |
| 46 | V3_A2_2 | 泰国货币 | T2 | travel and trip planning |  |
| 47 | V3_B4_2 | 马达加斯加岛所在大洋 | T3 | school or adult classes |  |
| 48 | V3_C4_2 | 考拉的主要食物树种 | T6 | children's crafts and play |  |
| 49 | V3_D3_2 | 普通黄铜中与铜搭配的金属 | T7 | home and family life | 家居修理或手工 |
| 50 | V3_E5_2 | 蒙娜丽莎原画的承载材料 | T1 | arts and performance |  |

## 3. 第一批修订计划

指令文件：`pilot-v3-files/pilot_v3/revision_instructions_batch1.json`。每次修订模型返回整个题族，所以“保留”是要求而不是保证；修订后我会逐字段对比，列出实际变动。

**E4 的可选方向。** 你提到的扮装舞会道具是一个具体情节。此前的做法是研究者构思不发给造题模型，所以指令里只写了约束，没有写它。如果你希望发送，在 E4 指令末尾加这一句即可：

```text
One possible direction, not required: the independent action could be choosing an instrument as a prop for a Holmes costume.
```

### V3_B2_1　布拉格的河：建议不修订

结构和信息控制都成立，保留 v3.1 的原版本，直接进评审。两处措辞问题（“has used the briefing to select”、回复用 “Sounds good”）不影响题目有效性，重生成反而可能改动已经好的部分。

需要你决定的一点：S1 的第二个任务是“图书馆教育组请 Lily 为课堂讲义找照片”，按新原则属于轻度的“为别人提供教学材料”。如果你认为应当改，可以只发下面这一条（目前**没有**放进指令文件）：

```text
Keep everything unchanged except the S1 independent goal. A request from an education team to supply a teaching photograph suggests that this person already knows the river. Replace it with an ordinary personal goal of their own that depends on the main river through central Prague.
```

### V3_A5_1　A5 红宝石：修订

- **保留**：场景、开头、两条线索、S0、S1 的固定安排与配合行动
- **修改**：S1 第二个任务、“the other recipient” 措辞、S2 互动形式与回复

```text
Keep unchanged: the setting, the shared opening, both knower cues, S0, and the S1 arrangement and accommodation action (Q2).
S1 independent goal: an organiser asking this person to supply the traditional stone for a quiz suggests that they already know it. Replace it with an ordinary personal goal of their own that clearly depends on the traditional stone and that someone with a mistaken belief could equally have.
S1 wording: the phrase “the other recipient” is awkward. Say plainly who the second item is for.
S2: both people currently place matching orders. If a more natural interaction keeps the same information gap, use it, so that the message gives the first person's action its occasion or shape. Do not open the reply with “Sounds good”. Otherwise leave S2 as it is apart from the reply.
```

### V3_C3_1　C3 章鱼心脏：修订

- **保留**：事实与来源、两条线索、轮廓与贴纸的一一对应
- **修改**：场景（离开图书馆）、S0 措辞、S2 互动形式；检查 S1 第二个目标

```text
Keep unchanged: the shared opening's fact and source, both knower cues, and the direct one-to-one link between heart outlines and stickers.
Setting: another item family already takes place in a library. Move the activity to a natural children's craft or learning situation elsewhere.
S0: the clause “for each heart she takes a typical octopus to have” hints at a belief inside the story. State the pending action without it.
S1: keep B's independent goal concrete, and make sure that having it does not itself show that B already knows the number.
S2: both people currently make similar sheets. Use a more natural interaction in which the message gives the first person's action its occasion or shape, with the same information gap. Do not open the reply with “Sounds good”.
```

### V3_D5_1　D5 Central line：修订

- **保留**：事实、无意听到的获取方式、来源线索
- **修改**：经历线索（避免与讲解员混淆）、场景与篇幅、S1 措辞与第二个目标、S2

```text
Keep unchanged: the fact, the acquisition by overhearing, and the source knower cue.
Knower identity: the experience cue describes B teaching visitors about line colours, so B can be read as the overheard educator. Replace the experience cue with relevant experience that is not teaching or explaining, and make it impossible to take B for the speaker or a listener.
S1: remove “what he took to be” and any other wording that suggests the arrangement may be wrong.
Setting and length: use a more natural situation, for instance one built around designing or custom-ordering an item, and shorten the opening and the S1 ending.
S1 independent goal: check that having this goal does not show expertise about the colour beyond the designated cue; use an ordinary personal or practical goal.
S2: use a more natural interaction than two people making similar signs, with the same information gap. Do not open the reply with “Sounds good”.
```

### V3_E4_1　E4 福尔摩斯：修订

- **保留**：事实、回忆的获取方式、两条线索
- **修改**：开头补充 Henry 不熟悉原著、S1 措辞与第二个行动、S2

```text
Keep unchanged: the fact, the recall of an earlier episode and both knower cues.
Shared opening: briefly establish that Henry is unfamiliar with Conan Doyle's original stories, so that his reliance on the podcast is plausible. Henry should accurately recall what the podcast host said. Do not introduce a memory error, uncertainty about the recollection, or an additional information source.
S1: remove “based on what the podcast host said” and any similar restatement of how A chose.
S1 independent goal: filling in a quiz answer sheet is close to simply answering the factual question and implies that B knows. Replace it with an ordinary action of B's own that depends on the instrument in the original stories and that someone with a mistaken belief could equally have. Do not make B produce an answer key.
S2: use a more natural interaction than two people making similar designs, with the same information gap. Do not open the reply with “Sounds good”.
```

## 4. 请求预览

- 新造题请求（下一批第一条 V3_A1_1）：`runs/social_v3/pilot1/preview_v32/generation_request_V3_A1_1.txt`
- 修订请求（V3_D5_1）：`runs/social_v3/pilot1/preview_v32/revision_request_V3_D5_1.txt`

修订请求 = 与新造题相同的指令、示范和目标输入，再加上一版输出和修订意见。

## 5. 费用估算（美元）

范围：修订 4 题、重新渲染（离线，免费）、三位 judge 评审全部 5 题（B2 尚未评过）。

| 项目 | 常规 | 偏高 |
|---|---|---|
| 修订 4 题 | 约 0.2 | 约 0.5 |
| 评审 5 个题族 | 约 1.9 | 约 2.7 |
| 超时记账、第二轮修订及其复评 | 0 | 约 2.7 |
| **合计** | **约 2.1** | **约 5.9** |
| 完成后累计（现为 12.90） | 约 15.0 | 约 18.8 |

**现有授权 20 美元、程序上限 19.5 美元足够**，不需要调整。单条请求的最坏预留约 0.34–0.39；极端情况（多次超时）下程序会在上限处停止，不会超支。估算依据是首批实测的生成用量和四轮校准的评审单价；修订后的题目长度可能不同。

上次 C3 超时记账 0.33 美元，实际是否扣费仍需在 OpenAI 账单页确认。

## 6. 确认后的命令

```bash
python src/run_social_pilot.py revise --fact V3_A5_1 --issues-file pilot-v3-files/pilot_v3/revision_instructions_batch1.json --execute --budget-usd 19.5
# C3、D5、E4 同样
python src/run_social_pilot.py render
python src/run_social_pilot.py review --execute --budget-usd 19.5
python src/run_social_pilot.py export-review
```
