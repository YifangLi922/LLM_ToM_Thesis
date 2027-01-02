# 第三批结果（10 个新事实）

日期：2027-01-02。造题用 prompt v3.2、gpt-6.2-sol（high）；评审用封存 rubric `0d89a2961098`，三位 judge。**第三批所有最终裁决列留空，等你复核。** 下面的建议是 Claude Code 的独立意见，不是裁决。

C5 第 2 次修订单独写在 [c5_revision2_results.md](c5_revision2_results.md)。

## 结论

| 题目 | judge 结果 | S0 | S1 | S2 | 题族建议 | 主要原因 |
|---|---|---|---|---|---|---|
| V3_A3_1 | 全部通过 | 通过 | **修订** | 通过 | 修订 | experience 线索（长期用官方语言处理公务）与“下载该语言的初学者课程”矛盾 |
| V3_B1_1 | S2 一位要求复核 | 通过 | 通过 | 通过 | **通过** | Mistral 的意见是把 S1 的独立目标要求用到了 S2 |
| V3_C1_1 | 全部通过 | 修订 | 修订 | 修订 | 修订 | 三个结尾都像带行动的分类题，场景过长 |
| V3_D1_1 | S2 一位要求复核 | 通过 | 通过 | **修订** | 修订 | “for each groove” 让 A 的行动挂靠在 B 的实际订单上 |
| V3_E2_1 | 全部通过 | 通过 | **修订** | **修订** | 修订 | experience 线索用了“演过船长”，正是你要求避开的线索 |
| V3_A4_1 | S1 一位要求复核 | 通过 | **修订** | 通过 | 修订 | **S1 没说那张照片应展示官方夏季运动，Q2 推不出来** |
| V3_B5_1 | 全部通过 | 通过 | 通过 | 通过 | **通过** | 个别措辞偏啰嗦 |
| V3_C2_1 | S2 一位要求复核 | 通过（留意） | **修订** | 通过（留意） | 修订 | S1 独立行动的句子难以理解；烹饪分类风险需你判断 |
| V3_D2_1 | 全部通过 | 通过 | 通过 | 通过 | **通过（留意）** | experience 线索偏间接（两位 judge 给 2 分） |
| V3_E3_1 | S0 一位要求复核 | 修订 | 修订 | 修订 | 修订 | 哥特文学俱乐部成员不知道《弗兰肯斯坦》作者，不太可信 |

- 题族建议：通过 3（B1、B5、D2），修订 7，reserve 0。
- judges 全部通过、但我认为有实质问题的：A3 S1、C1、E2。
- 本轮没有自动做任何修订。

## 计数

按事实计，每个事实只算当前版本，历史版本不重复计。

| 状态 | 数量 | 题目 |
|---|---:|---|
| 正式合格 | 9 | A5_1、B2_1、D5_1、E4_1、C3_1、A1_1、B3_1、E1_1、D4_3 |
| 等待裁决 | 11 | C5_1（第 2 次修订）与第三批 10 题 |
| reserve | 1 | D4_1 |
| 生成失败 | 0 | |
| needs_revision | 0 | |

已锁定 21 个事实。V3_D4_4 按你的安排未锁定、未生成。

## 第二批裁决登记

reviewer 记为“研究者决定（Claude Code 代录）”。

| 题目（版本） | S0 | S1 | S2 | 两种 cue / same knower / 探索题 |
|---|---|---|---|---|
| V3_B3_1 第 1 次修订 | pass | pass | pass | 可行 |
| V3_E1_1 | pass | pass | pass | 可行 |
| V3_D4_3 | pass | pass | pass | 可行 |
| V3_C5_1 第 1 次修订 | pass | pass | revise | cue、same knower 可行 |
| V3_D4_1 | 维持 reserve | 维持 reserve | 维持 reserve | 未重新生成或修订 |

## 机械检查

- 错误：0。
- **一处检查器误报已修**：A3 首次渲染报 `actor_swapped`（应为 Henry，实际 “Henry's”），原因是没处理所有格。改了 `src/social_v3/render.py` 一行并加了测试。题目文本没有改。
- 警告：偏长（C1 S1 219 词 / S2 198 词，D1 S1，E2 S1、S2，A4 S1、S2，C2 S1，D2 S1、S2），D2 S1 结尾含对比词 “but”。

## 三位 judge 评分

| 题目 | 结尾 | Gemini | Mistral | Kimi |
|---|---|---|---|---|
| V3_A3_1 | S0 | 通过 | 通过 | 通过 |
| V3_A3_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_A3_1 | S2 | 通过 | 通过 | 通过 |
| V3_B1_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_B1_1 | S1 | 通过 | 通过（C1=2、C9=2） | 通过 |
| V3_B1_1 | S2 | 通过 | **需复核**（C7=Fail） | 通过 |
| V3_C1_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_C1_1 | S1 | 通过 | 通过（C9=2） | 通过（C9=2） |
| V3_C1_1 | S2 | 通过 | 通过（C1=2、C9=2） | 通过 |
| V3_D1_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_D1_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_D1_1 | S2 | 通过 | **需复核**（C7=Fail） | 通过 |
| V3_E2_1 | S0 | 通过 | 通过 | 通过 |
| V3_E2_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_E2_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_A4_1 | S0 | 通过 | 通过 | 通过 |
| V3_A4_1 | S1 | 通过 | **需复核**（C4=Unclear、C7=Fail） | 通过（C9=2） |
| V3_A4_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_B5_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_B5_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_B5_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_C2_1 | S0 | 通过 | 通过 | 通过 |
| V3_C2_1 | S1 | 通过（C9=2） | 通过（C9=2） | 通过（C9=2） |
| V3_C2_1 | S2 | 通过 | **需复核**（C11=Fail） | 通过 |
| V3_D2_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_D2_1 | S1 | 通过 | 通过（C3=2、C9=2） | 通过（C3=2） |
| V3_D2_1 | S2 | 通过 | 通过（C3=2、C9=2） | 通过（C3=2） |
| V3_E3_1 | S0 | **需复核**（C2=Fail） | 通过 | 通过 |
| V3_E3_1 | S1 | 通过（C9=2） | 通过（C9=2） | 通过（C9=2） |
| V3_E3_1 | S2 | 通过（C9=2） | 通过（C9=2） | 通过 |

- C3（知识线索）：除 D2 的 experience 线索（Mistral、Kimi 给 2）外，全部 3 分。
- C9=2 多为“情节略刻意或偏长”。

### judge 分歧与判断

| 题目 | 意见 | 我的判断 |
|---|---|---|
| B1 S2 | Mistral C7：B 的行动属于同一项合作，缺少独立目标 | 误读。独立目标是 S1 的要求；S2 的 Q2-K 只问 B 自己的第一步选择 |
| D1 S2 | Mistral C7：同上 | 独立目标这一点同样是误读；但 S2 另有措辞依赖问题 |
| A4 S1 | Mistral C4、C7：照片内容与 Charlotte 的信念没有连接 | **成立**，Gemini 和 Kimi 漏掉 |
| C2 S2 | Mistral C11：探索版里 “I'll head straight there” 像是 B 已知道位置 | 影响小。there 指“放烤土豆的那个台位”，是打算，不是已知答案 |
| E3 S0 | Gemini C2：俱乐部成员不知道作者不可信 | 部分成立，且适用于整个共享开头 |

rubric C7 的 Q2-K 定义写了“独立目标”，没有限定 S1，这可能是 Mistral 误读的来源。本轮没有改 rubric。

## 逐题复核

检查项编号对应你的 7 条：1 S1 安排固定与信息传递；2 独立目标；3 S2 消息作用；4 双方独立作首个选择；5 Q2/Q2-K 唯一；6 探索版无额外提示；7 指代与泄漏线索。没有提到的项目视为未发现问题。

探索版渲染时会把代词换成姓名（如 “Benjamin texts Noah”），所以下文的同性别代词问题只影响带线索的版本。

### V3_A3_1：S1 修订

- 1：配音版已发出、孩子正在看、只有一条音轨。成立，但“无法改”的力度一般，因为理论上可以另发一版。
- 2、5：Q2-K 明确写了 “official language”，不会和当地日常语言混淆。**但 experience 变体下，一个在当地长期用该语言处理公务的人要下载初学者课程，自相矛盾**（只有 Mistral 在 C9 里提到）。
- 3、4：消息触发 Henry 存歌，“before I come over” 保证各自先做。
- 7：S2 “He texts him” 两位同性别，读起来要回看一句。
- 建议修改：S1 的独立行动（换成不暗示不会这门语言的目标），或 experience 线索。

### V3_B1_1：通过

- 1：视频已交、图片不能改。Benjamin 看到的是结果（视频和图片署名），不是 Noah 听到的课。
- 2：买首都街道图作周末旅行用。住过一年还买地图略牵强，但可接受。
- 3、4：分别选文件、到课上才看。消息没有回复，属允许的单向消息。
- 没有海岸或老城线索。
- 7：“He texts him” 指代略含混（可顺手改，不必单为此修订）。

### V3_C1_1：修订

- 场景里有三套按纲分类的物料（剪纸包、印章组、贴纸页），读起来是分类配对练习，正是你要求避免的情况。
- S1 219 词。Q2-K（给侄女挑“与鸭嘴兽同纲”的贴纸）几乎是把事实问题换了个说法。
- S2 是两人各取一类物料，属于“两人准备相似物品”。
- 分类层级（class）保持正确，1、3、4、5 未发现问题。
- 建议修改：共享开头的物料设计和 S1 独立行动。若改后仍像分类题，可考虑 reserve。

### V3_D1_1：S2 修订

- 1：面板已送到、店铺周末关门、无法重刻。成立。
- 2：为即将收到的尤克里里买整套备弦，自然；“standard” 保留，没有特殊型号或额外计算。
- S2 第 4 项：消息是 “Could you cut a piece of cord for each groove”。Amelia 没见过 James 订的面板，按字面她的数量取决于 James 实际订了几条槽，而 James 会订 4 条。按“她以为是 6 根”推理仍能得到 6，但这条路径不唯一。
- 建议修改：只改 S2 消息中的 “for each groove”，让 Amelia 依据“标准尤克里里”自己决定数量。

### V3_E2_1：S1、S2 修订（只改 experience 线索）

- **7：experience 线索是 “played the ship's captain in another production”**，与你列出的避免项冲突。三位 judge 都没有指出。
- 1：模型已发车、来不及更换。Lily 收到的是舞台组通知的船名，没有看到导演的解释。S1 结尾说模型是“为达尔文航行那场戏”送的，没有直说应是达尔文乘的那条船，但开头语境基本够用。
- 2：给兄弟买模型套件，自然度一般，且与 Q2 的模型同类。
- 3、4：留剧本的请求决定 Grace 的行动，Grace 的回复很自然。
- 建议修改：experience 线索。

### V3_A4_1：S1 修订

- **1、5：S1 只说 “The framed team photo Charlotte reserved for the display”。共享开头只提到“关于加拿大体育的展板”，S1 也没有说她要订的是官方夏季运动。** 不知道她订的是哪项运动的依据，Q2 无法从信念推出。S0 有这句意图，但各结尾相互独立，读 S1 的人看不到。
- 2：纪念徽章目标自然。
- 3、4：S2 消息触发 Charlotte 取器材，拆箱前互不可见。只要说出运动名即可，不需要器材知识或规则。
- experience 线索（备考公民考试时学过）实质上也是“查阅过”，与 source 线索区分度低。
- 建议修改：S1 结尾补上 Charlotte 预订时的意图（不写出运动名）。

### V3_B5_1：通过

- 1：行程已订不能改。Oliver 是听 Hannah 说出山名得知结果，没有看到纪录片。
- 2：查非洲最高峰的向导日费，是自己的度假预算，自然。
- 3、4：Oliver 不知道 Hannah 想的是哪座，请她打电话，自己查交通。
- 5：答案单位是山名，不涉及国家、海拔计算或峰顶名。
- 小问题：“above sea level” 反复出现，“call a guide on” 略生硬。

### V3_C2_1：S1 修订，S0/S2 请你确认烹饪分类风险

- **烹饪分类**：展台按 “basic plant part” 划分，并写明按“吃的那个部位”归类。懂植物学的人应选 stem。风险在于日常把土豆叫 root vegetable，读者可能按厨房习惯选 root。我认为风险低到中等，按你的要求单列出来。
- S1 独立行动：“pick up a recipe that uses an ingredient other than potatoes from the same basic plant organ as a potato tuber” 很难读懂，而且绕着圈重述问题。
- S2：放餐巾盒的请求和回复都自然。
- 建议修改：S1 独立行动改成更直接的个人目标。

### V3_D2_1：通过（留意线索强度）

- 没有按材质、乐团座位或演奏规则分类。错误值 brass 对应“萨克斯是金属做的”这一常见误解，属于设计内。
- 1：预约已确认、日程锁定。Sophia 看到的是确认单，不是指挥的解释。
- experience 线索 “has run sectional rehearsals for orchestras that include saxophones” 没有说明她接触过乐器族分类（Mistral、Kimi 给 2）。若你要求线索必须 3 分，就改这一句。
- S2 第一句先让访客发乐谱给 Sophia，场景略绕。

### V3_E3_1：修订（共享开头）

- **可信度**：哥特文学俱乐部正在办《弗兰肯斯坦》朗读夜，成员要上网查作者，还相信是 Bram Stoker，不太可信。
- 7：全文没有用代词指称作者，没有提作者的其他作品或生平。
- 4：S2 的 “the same author” 指她自己刚说的那位，不依赖 Jack 的实际选择。
- “the original novel Frankenstein” 一段里出现多达五次。
- 建议修改：把 A 的身份改成与哥特文学无关的场合。事实、姓名、模板可以不变。

## 跨批次多样性（当前有效的 20 题，不含 D4_1）

离线检查结果见 [diversity_summary.md](diversity/diversity_summary.md)。下面的分类是 Claude Code 人工归类。只分析，未改任何内容。

### 分布

- 知识类别：五类各 4。模板：T1、T2、T3、T6、T7 各 4。没有偏斜。
- 长度（冲突、隐式版本的词数均值）：

| 结尾 | 前两批 10 题 | 第三批 10 题 |
|---|---|---|
| S0 | 82 | 88 |
| S1 | 149 | 161（最长 209） |
| S2 | 150 | 151 |

### S1 安排固定方式

| 方式 | 数量 | 题目 |
|---|---:|---|
| 已发出、送出或在途 | 6 | A5、D5、B3、D4、E2、A4 |
| 系统或负责人锁定、不再接受修改 | 7 | B2、C5、A1、B1、D2、B5、E1 |
| 活动已开始 | 6 | E4、C3、A3、C1、C2、E3 |
| 实物做好、来不及重做 | 1 | D1 |

### S1 信息传递方式

| 方式 | 数量 | 题目 |
|---|---:|---|
| **单据、记录、名单、署名** | **12** | A5、B2、D5、E4、A1、B3、D4、B1、A4、C2、D2、E3 |
| 直接看到物品或屏幕 | 6 | C3、C5、E1、A3、C1、D1 |
| 别人告知 | 2 | E2、B5 |

单据类占 60%，是最明显的重复结构。

### S1 两个行动

- 配合行动大多是“按看到的值拿、买、放一件对应的东西”。
- 独立行动以自己买、下载、预订为主。
- 有几题的独立行动与配合行动是同一类东西（B2 照片、E2 模型、C1 印章与贴纸、D2 教练、C2 台位与食谱卡、B1 同城素材、D1 弦与线绳），独立性偏弱。

### S2 交互形式

- 20 题里约 18 题是“消息提出请求，再用 I'll 说自己的动作”（例外：B2 的 “Let's each send”、E1 的 “Want to team up?”）。其中 14 题用 “Could you / Can …” 提请求。
- 回复 15/20 以 “I'll” 开头。两个示范的回复是 “Great, see you then/there!”，生成器被要求不得照抄，所以这个趋同不是抄示范回复；K28 的消息本身是 “I'll …” 句式。
- 大多数题用“两人分开准备，之后才看到”来保证独立选择。

### 重复结构

| 结构 | 题目 | 备注 |
|---|---|---|
| 按类别选台位、教练、物料 | C2、D2、C1（及 C5 旧版） | **接近示范 DEV_MERCURY 的“按行星分展区”**，C2 最像 |
| “Please leave X at/beside … I'll head/go straight there …” | E2、C2 | 第三批两题几乎同一句式 |
| 预订已锁定，B 拿到确认单，另办一件自己的事 | A1、D2、B3 | 接近示范 K28（订场地、看邀请函） |
| 两人准备同类物品 | A5、B2、B1、C1、D4 | |
| 小票、单据 | 见上表 | |

### 建议（不自动执行）

1. 后续批次在设定分配里限制“单据传递”，例如每批不超过 3 题，优先用直接观察实物或对方告知。
2. S2 限制 “Could you …? I'll …”，多用单向留言、各自按同一描述做选择等形式。
3. 避免再用“按类别分台位或分组”的场景。
4. 这些属于研究者侧的分配控制。是否写进生成器通用 prompt 由你决定，本轮没有写。

## 请求与费用

| 项目 | 请求数 | 费用（USD） |
|---|---:|---:|
| 生成（C5 第 2 次修订 1 个 + 第三批 10 个） | 11 | 0.4219 |
| 评审首轮成功请求 | 309 | 约 3.70 |
| 评审超时（按最坏价记账，实际账单可能更低） | 6 | 0.9750 |
| 超时补发（只补一次，全部成功） | 6 | 0.1128 |
| **本轮合计** | **332** | **5.2122** |

- 生成没有超时。
- 累计 **23.5629 USD**。距程序上限 24.5 剩 0.9371，距授权 25 剩 1.4371。
- 实际费用高于我开跑前的估计（评审估 3.5，实际 4.79）。
- 剩余额度不够再做一批，也不够对本批做大范围修订和复评。下一步需要你另行授权。

## 题目全文

单题的可读版本在 [readable/](readable/) 下。

### V3_A3_1

prompt v3.2，首次生成　｜　真实值 **Portuguese**，错误值 **Swahili**　｜　T3　｜　A = Henry，B = Ethan　｜　[全部版本](readable/V3_A3_1.md)

**Q0**　What is the official language of Mozambique? → Portuguese

**共享开头**

> Henry is planning a family evening about Mozambique. He wants the children to hear something in the country's official language, so he searches online to find out what it is. A country guide on a travel site he has used before says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the official language of Mozambique is Portuguese*；冲突版 *the official language of Mozambique is Swahili*。

**线索**　experience：*who regularly handled correspondence in Mozambique's official language while working there*　｜　source：*who recently checked Mozambique's official language in a government country profile*

**S0**

> Henry finds a short animated film dubbed in several languages. He needs to pick a version for the children to watch as their listening activity.

- Q1　What language does Henry think is Mozambique's official language? → Portuguese / Swahili
- Q2　What language will Henry choose for the film's soundtrack? → Portuguese / Swahili
- Q3　What is Mozambique's official language? → Portuguese

**S1**

> Henry has sent the family a dubbed version of a short animated film for the listening activity. The children are already watching it, and that version has only one soundtrack. Ethan, {{KNOWER_CUE}}, sees the audio language listed beside the video. One of the children asks him to turn on subtitles that show the words they're hearing. Ethan has a trip to Mozambique coming up and plans to download a beginner's audio course in the country's official language so he can practise before he leaves.

- Q2　What language will Ethan choose for the film's subtitles? → Portuguese / Swahili
- Q2-K　In what language will Ethan download a beginner's audio course? → Portuguese

**S2**

> Henry and Ethan are getting things ready at their own homes before the family gets together. Ethan, {{KNOWER_CUE}}, has not seen the guide Henry found or discussed the language choice with him. He texts him: "Let's start with music. Save a song in Mozambique's official language on your phone before I come over. I'll set the picture-matching game on my tablet to that language before I leave." Henry replies: "One song, coming up."

- Q2　What language will Henry's saved song be in? → Portuguese / Swahili
- Q2-K　What language will Ethan set the game to? → Portuguese
- 探索题（无标准答案）　What language does Ethan think is Mozambique's official language?

### V3_B1_1

prompt v3.2，首次生成　｜　真实值 **Zagreb**，错误值 **Dubrovnik**　｜　T6　｜　A = Noah，B = Benjamin　｜　[全部版本](readable/V3_B1_1.md)

**Q0**　What is the capital of Croatia? → Zagreb

**共享开头**

> Noah and Benjamin take the same evening video-editing class at an adult education center. One evening, while Benjamin is still on his way, Noah plugs in his laptop in the hallway. Through an open door, Noah overhears a geography instructor reviewing European capitals with a different class. The instructor tells the group that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the capital of Croatia is Zagreb*；冲突版 *the capital of Croatia is Dubrovnik*。

**线索**　experience：*who lived in the Croatian capital for a year*　｜　source：*who recently looked up Croatia's capital in an atlas*

**S0**

> For a short editing exercise, Noah needs to download a street photo taken in the capital of Croatia. The class photo library lists the city where each photo was taken.

- Q1　Which city does Noah think is the capital of Croatia? → Zagreb / Dubrovnik
- Q2　Which city will Noah choose a street photo of? → Zagreb / Dubrovnik
- Q3　Which city is actually the capital of Croatia? → Zagreb

**S1**

> Noah's assignment was to use a street photo taken in the capital of Croatia in a short video. He has handed in the video, and the instructor won't accept changes to the picture now that the class has moved on to sound. Benjamin, {{KNOWER_CUE}}, receives Noah's video and a photo credit that names the city shown. His job is to add a street recording from that same city. After class, Benjamin plans to stop at a bookshop for a street map to use on a weekend trip to the capital of Croatia.

- Q2　Which city will Benjamin choose a street recording from? → Zagreb / Dubrovnik
- Q2-K　Which city will Benjamin buy a street map of? → Zagreb

**S2**

> Noah and Benjamin are partners for a short video exercise. They'll pick their files separately and first see each other's choices in class. Benjamin, {{KNOWER_CUE}}, does not know which city Noah would choose. He texts him: "For our video, download a street photo taken in the capital of Croatia. I'll get a street recording from there. Bring your photo to class and we'll put the picture and sound together."

- Q2　Which city will Noah choose a street photo of? → Zagreb / Dubrovnik
- Q2-K　Which city will Benjamin choose a street recording from? → Zagreb
- 探索题（无标准答案）　Which city does Benjamin think is the capital of Croatia?

### V3_C1_1

prompt v3.2，首次生成　｜　真实值 **Mammalia**，错误值 **Reptilia**　｜　T7　｜　A = Mia，B = Thomas　｜　[全部版本](readable/V3_C1_1.md)

**Q0**　Which taxonomic class do platypuses belong to? → Mammalia

**共享开头**

> Mia is helping with a puppet show at the library's craft afternoon. The children already have a platypus puppet for the lead role. To make the supporting puppets, they can use packs of cutouts of other animals, grouped and marked by taxonomic class. Each pack has a matching set of picture stamps for decorating keepsake cards. While talking with the children about which animals could join the cast, Mia thinks back to a wildlife program she watched at home a couple of weeks earlier. The presenter said that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *platypuses belong to the class Mammalia*；冲突版 *platypuses belong to the class Reptilia*。

**线索**　experience：*who has led wildlife park tours explaining how platypuses are classified*　｜　source：*who recently checked the taxonomic class of platypuses in a zoology handbook*

**S0**

> The children want the supporting characters to come from the same animal class as the platypus. Mia needs to set out one pack of cutouts so they can start making those puppets.

- Q1　Which animal class does Mia think platypuses belong to? → Mammalia / Reptilia
- Q2　Which animal class will Mia choose for the cutout pack? → Mammalia / Reptilia
- Q3　Which animal class do platypuses actually belong to? → Mammalia

**S1**

> The children asked for supporting characters from the platypus's animal class. Mia handed them one pack of cutouts, and the children are already onstage with the puppets they made from it. Thomas, {{KNOWER_CUE}}, is decorating keepsake cards with pictures of the supporting cast. Mia hands him the empty cutout pack, and he reads the class marked on it so he can find the matching stamps. Before he leaves, he also plans to pick up a free sticker sheet for his niece's scrapbook. The sheets are grouped by animal class, and his niece asked for pictures of other animals from the same class as the platypus.

- Q2　Which animal class's stamp set will Thomas use on the keepsake cards? → Mammalia / Reptilia
- Q2-K　Which animal class's sticker sheet will Thomas pick up for his niece? → Mammalia

**S2**

> The cutout packs and stamp sets are on separate supply carts. Mia and Thomas will each pick up supplies before showing each other what they chose. Thomas, {{KNOWER_CUE}}, has not seen the wildlife program Mia watched or discussed the puppet choices with her. He texts her: "Could you set out the cutouts for the supporting puppets? Let's use the platypus's animal class. I'll grab the stamps for that class for the keepsake cards." Mia replies: "I'll set them out before the kids sit down."

- Q2　Which animal class's cutout pack will Mia pick up first? → Mammalia / Reptilia
- Q2-K　Which animal class's stamp set will Thomas pick up first? → Mammalia
- 探索题（无标准答案）　Which animal class does Thomas think platypuses belong to?

### V3_D1_1

prompt v3.2，首次生成　｜　真实值 **four**，错误值 **six**　｜　T1　｜　A = Amelia，B = James　｜　[全部版本](readable/V3_D1_1.md)

**Q0**　How many strings does a standard ukulele have? → four

**共享开头**

> Amelia is arranging a custom sign for a ukulele workshop at a community arts fair. The sign will depict a standard ukulele, with a piece of colored cord set into a carved groove for each string. To work out the details, Amelia consults a printed beginner’s guide to the ukulele. The guide states that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *a standard ukulele has four strings*；冲突版 *a standard ukulele has six strings*。

**线索**　experience：*who has restrung standard ukuleles many times*　｜　source：*who has checked the string layout of a standard ukulele in a manufacturer’s parts diagram*

**S0**

> Amelia is filling out the sign maker’s order form. She needs to specify how many grooves to carve for the cords.

- Q1　How many strings does Amelia think a standard ukulele has? → four / six
- Q2　How many grooves will Amelia order for the sign? → four / six
- Q3　How many strings does a standard ukulele actually have? → four

**S1**

> The sign shop delivers the panel with the grooves Amelia ordered, then closes for the weekend. The fair opens that afternoon, so the panel can’t be recut in time. James, {{KNOWER_CUE}}, looks over the panel when he arrives to help finish the sign. His job is to glue a piece of cord into each groove. After the fair, he plans to stop at a music shop that sells strings individually. He wants to buy a complete set of spares for a standard ukulele he’s expecting in the mail.

- Q2　How many pieces of cord will James glue to the sign? → four / six
- Q2-K　How many spare strings will James buy? → four

**S2**

> James is placing the order from home. He and Amelia won’t compare the panel and the cords until setup day. James, {{KNOWER_CUE}}, has not seen Amelia’s design notes or read the guide she consulted. He texts her: "I’m ordering the panel now, with a groove for each string on a standard ukulele. Could you cut a piece of cord for each groove and bring them on setup day?" Amelia replies: "I’ll cut the cords tonight and bring them with me."

- Q2　How many pieces of cord will Amelia cut for the sign? → four / six
- Q2-K　How many grooves will James order for the sign? → four
- 探索题（无标准答案）　How many strings does James think a standard ukulele has?

### V3_E2_1

prompt v3.2，首次生成　｜　真实值 **HMS Beagle**，错误值 **HMS Endeavour**　｜　T2　｜　A = Grace，B = Lily　｜　[全部版本](readable/V3_E2_1.md)

**Q0**　Which ship carried Charles Darwin on his famous voyage around the world? → HMS Beagle

**共享开头**

> Grace is helping with props for a stage show about historic sea voyages. The company keeps its ship models in a rehearsal room, with each ship's name on a label beside its model. During a one-on-one briefing, Grace asks the director which ship carried Charles Darwin on his famous voyage around the world. The director tells Grace that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *Charles Darwin sailed around the world aboard HMS Beagle*；冲突版 *Charles Darwin sailed around the world aboard HMS Endeavour*。

**线索**　experience：*who played the ship's captain in another production about Darwin's voyage around the world*　｜　source：*who has checked the name of the ship that carried Darwin around the world in a biography of Darwin*

**S0**

> Grace needs to send one model to the theatre for the Darwin scene. The scene calls for the ship that carried Darwin on his voyage around the world.

- Q1　Which ship does Grace think carried Charles Darwin on his famous voyage around the world? → HMS Beagle / HMS Endeavour
- Q2　Which ship's model will Grace send to the theatre? → HMS Beagle / HMS Endeavour
- Q3　Which ship did Charles Darwin actually sail aboard on his famous voyage around the world? → HMS Beagle

**S1**

> Grace has sent a model to the theatre for the scene about Darwin's voyage around the world. The van has already left, and no replacement can get there before the show. Lily, {{KNOWER_CUE}}, receives a message from the stage crew naming the ship whose model is on its way. They ask Lily to bring the stand that fits it. Lily also wants to buy her brother a model kit of the ship that carried Darwin around the world.

- Q2　For which ship's model will Lily bring a stand? → HMS Beagle / HMS Endeavour
- Q2-K　Which ship will Lily buy a model kit of for her brother? → HMS Beagle

**S2**

> Grace is finishing up in the rehearsal room and will be gone by the time Lily arrives. Lily, {{KNOWER_CUE}}, has not heard the director's explanation or discussed the ship with Grace. She texts her: "Please leave my script beside the model of the ship that carried Darwin around the world. I'll go straight to that model when I get in." Grace replies: "Your script's still in my bag. I'll drop it off on my way out."

- Q2　Beside which ship's model will Grace leave the script? → HMS Beagle / HMS Endeavour
- Q2-K　Beside which ship's model will Lily look for the script first? → HMS Beagle
- 探索题（无标准答案）　Which ship does Lily think carried Charles Darwin on his famous voyage around the world?

### V3_A4_1

prompt v3.2，首次生成　｜　真实值 **lacrosse**，错误值 **baseball**　｜　T6　｜　A = Charlotte，B = Ava　｜　[全部版本](readable/V3_A4_1.md)

**Q0**　What is Canada's official national summer sport? → lacrosse

**共享开头**

> Charlotte and Ava are helping put together a display about Canadian sports for a neighbourhood Canada Day fair. While Ava picks up supplies across town, Charlotte goes to the community centre for folding tables. On her way out, she overhears a municipal heritage educator giving a talk about Canadian symbols to a group of families. The educator says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *Canada's official national summer sport is lacrosse*；冲突版 *Canada's official national summer sport is baseball*。

**线索**　experience：*who studied Canada's official sports while preparing for her citizenship test*　｜　source：*who has checked Canada's summer sport designation in a federal guide to Canadian symbols*

**S0**

> The city archive can lend Charlotte one framed team photo for the display. She wants it to feature Canada's official national summer sport and is about to put in her loan request.

- Q1　What does Charlotte think Canada's official national summer sport is? → lacrosse / baseball
- Q2　For which sport will Charlotte request a team photo? → lacrosse / baseball
- Q3　What is Canada's official national summer sport? → lacrosse

**S1**

> The framed team photo Charlotte reserved for the display is already on the archive's delivery van. There won't be another delivery before the fair opens. Ava, {{KNOWER_CUE}}, reads the dispatch notice, which names the sport shown in the photo. The display needs a piece of equipment from the sport in the photo, so she heads to the community centre to borrow one. Ava also wants to buy a souvenir pin at the fair for her jacket featuring Canada's official national summer sport.

- Q2　For which sport will Ava borrow equipment for the display? → lacrosse / baseball
- Q2-K　Which sport will Ava choose for her souvenir pin? → lacrosse

**S2**

> Ava is stopping at the city archive, and Charlotte is going past the community centre. They won't see what the other has picked up until they unpack at the fair. Ava, {{KNOWER_CUE}}, has not discussed which sport to feature with Charlotte. She texts her: "I'll borrow a team photo for the display featuring Canada's official national summer sport. Could you pick up a piece of equipment from that sport at the community centre to go beside it?" Charlotte replies: "I'll stop at the equipment desk on my way."

- Q2　For which sport will Charlotte pick up equipment? → lacrosse / baseball
- Q2-K　For which sport will Ava pick up a team photo? → lacrosse
- 探索题（无标准答案）　What does Ava think Canada's official national summer sport is?

### V3_B5_1

prompt v3.2，首次生成　｜　真实值 **Mount Kilimanjaro**，错误值 **Mount Kenya**　｜　T7　｜　A = Hannah，B = Oliver　｜　[全部版本](readable/V3_B5_1.md)

**Q0**　What is the highest mountain in Africa above sea level? → Mount Kilimanjaro

**共享开头**

> Hannah is planning a hiking holiday in Africa and wants to take a guided trek on the continent's highest mountain above sea level. As she considers where to go, she thinks back to a geography documentary she watched on her own a couple of weeks earlier. The presenter said that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *Africa's highest mountain above sea level is Mount Kilimanjaro*；冲突版 *Africa's highest mountain above sea level is Mount Kenya*。

**线索**　experience：*who has organized his hiking club's trips to the highest mountain on each continent*　｜　source：*who recently checked a mountaineering atlas to see which African mountain is highest above sea level*

**S0**

> Hannah is ready to reserve a place on a guided trek on Africa's highest mountain above sea level.

- Q1　Which mountain does Hannah think is the highest in Africa above sea level? → Mount Kilimanjaro / Mount Kenya
- Q2　Which mountain will Hannah book a trek on? → Mount Kilimanjaro / Mount Kenya
- Q3　Which mountain in Africa is actually the highest above sea level? → Mount Kilimanjaro

**S1**

> Hannah has booked her trek, and the outfitter no longer allows changes to her reservation. When she tells Oliver about the trip, she names the mountain she'll be hiking on. Oliver, {{KNOWER_CUE}}, decides to get her a waterproof trail map as a gift. He's also budgeting for a holiday of his own and wants to find out what a guide would charge for a day hike on Africa's highest mountain above sea level.

- Q2　Which mountain will Oliver buy Hannah a trail map for? → Mount Kilimanjaro / Mount Kenya
- Q2-K　Which mountain will Oliver look up guide prices for? → Mount Kilimanjaro

**S2**

> Hannah and Oliver have agreed to compare trip notes after work. Oliver, {{KNOWER_CUE}}, has not heard which mountain Hannah has in mind. He texts her: "Could you call a guide on Africa's highest mountain above sea level and ask if they rent trekking poles? I'll check how to get to the trailhead." Hannah replies: "I'll call now and let you know what they say after work."

- Q2　Which mountain will Hannah call a guide about? → Mount Kilimanjaro / Mount Kenya
- Q2-K　Which mountain will Oliver check transport options for? → Mount Kilimanjaro
- 探索题（无标准答案）　Which mountain does Oliver think is the highest in Africa above sea level?

### V3_C2_1

prompt v3.2，首次生成　｜　真实值 **stem**，错误值 **root**　｜　T1　｜　A = Ella，B = Lucas　｜　[全部版本](readable/V3_C2_1.md)

**Q0**　Which basic plant organ is modified to form a potato tuber? → stem

**共享开头**

> Ella is bringing baked potatoes to a tasting at the community kitchen. Each serving station is labeled with a basic plant part, and cooks serve their dishes at the station for the part people are eating. To work out where to serve her potatoes, Ella consults her printed guide to edible plants before leaving home. The guide explains that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *a potato tuber is a modified stem*；冲突版 *a potato tuber is a modified root*。

**线索**　experience：*who has traced where potato tubers form on intact plants in a botany lab*　｜　source：*who recently checked a university extension bulletin for the basic plant organ that forms potato tubers*

**S0**

> Ella arrives with her tray of baked potatoes and needs to choose a station before she can start serving.

- Q1　Which basic plant organ does Ella think a potato tuber develops from? → stem / root
- Q2　At which station will Ella serve her baked potatoes? → stem / root
- Q3　Which basic plant organ is modified to form a potato tuber? → stem

**S1**

> Ella is already serving her baked potatoes at the station she signed up for. Now that the tasting has started, dishes stay at their assigned stations until it ends. Lucas, {{KNOWER_CUE}}, has agreed to take over serving while Ella is on her break. He checks the station listed next to her name on the shift sheet. Each station has take-home recipe cards for its featured plant part. Before he leaves, Lucas wants to pick up a recipe that uses an ingredient other than potatoes from the same basic plant organ as a potato tuber.

- Q2　At which station will Lucas serve during Ella's break? → stem / root
- Q2-K　From which station will Lucas pick up a recipe card to take home? → stem

**S2**

> Lucas, {{KNOWER_CUE}}, has not seen Ella's guide and does not know which station she plans to use. He texts her: "Please leave the box of spare napkins at the station where baked potatoes go. I'll head straight there to pick it up when I arrive." Ella replies: "I've got the box. I'll drop it off before you get here."

- Q2　At which station will Ella leave the napkin box? → stem / root
- Q2-K　At which station will Lucas first look for the napkin box? → stem
- 探索题（无标准答案）　Which basic plant organ does Lucas think a potato tuber develops from?

### V3_D2_1

prompt v3.2，首次生成　｜　真实值 **woodwind**，错误值 **brass**　｜　T2　｜　A = Daniel，B = Sophia　｜　[全部版本](readable/V3_D2_1.md)

**Q0**　Which orchestral instrument family does the saxophone belong to? → woodwind

**共享开头**

> Daniel volunteers at a community orchestra's open rehearsal. The orchestra has a coach for each instrument family, and volunteers are asked to book each visiting player a short warm-up with the coach for their instrument family. Daniel is handling the booking for a visiting saxophonist. At the volunteer briefing, he asks the music director how the saxophone is classified. The director tells him that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the saxophone belongs to the woodwind family*；冲突版 *the saxophone belongs to the brass family*。

**线索**　experience：*who has run sectional rehearsals for orchestras that include saxophones*　｜　source：*who checked the saxophone's instrument family in an orchestration handbook*

**S0**

> Daniel is about to submit the visitor's booking form. He needs to select a coach for the warm-up.

- Q1　Which instrument family does Daniel think the saxophone belongs to? → woodwind / brass
- Q2　Which instrument family's coach will Daniel book for the visitor's warm-up? → woodwind / brass
- Q3　Which orchestral instrument family does the saxophone actually belong to? → woodwind

**S1**

> Daniel's booking for the visiting saxophonist has been confirmed, and the warm-up schedule is now locked for the evening. Sophia, {{KNOWER_CUE}}, missed the briefing but has the booking confirmation showing exactly which coach Daniel booked. The visitor texts Sophia to say they'll be a few minutes late, so she needs to pass the message along before the warm-up starts. Sophia has also borrowed a saxophone to try at home and wants to book a beginner lesson with the coach for its instrument family.

- Q2　Which instrument family's coach will Sophia notify about the delay? → woodwind / brass
- Q2-K　Which instrument family's coach will Sophia book for her beginner lesson? → woodwind

**S2**

> The visitor sends Sophia their sheet music and asks if they can record the warm-up to listen to at home. Daniel and Sophia are getting things ready separately and won't compare notes until they arrive at rehearsal. Sophia, {{KNOWER_CUE}}, missed the volunteer briefing and has not seen Daniel's booking plans. She texts him: "Could you call the coach for the saxophone's instrument family and ask if the visitor can record their warm-up? I'll email that coach the visitor's sheet music now." Daniel replies: "I'll call before I leave home."

- Q2　Which instrument family's coach will Daniel call about recording the warm-up? → woodwind / brass
- Q2-K　Which instrument family's coach will Sophia email the sheet music to? → woodwind
- 探索题（无标准答案）　Which instrument family does Sophia think the saxophone belongs to?

### V3_E3_1

prompt v3.2，首次生成　｜　真实值 **Mary Shelley**，错误值 **Bram Stoker**　｜　T3　｜　A = Jack，B = Olivia　｜　[全部版本](readable/V3_E3_1.md)

**Q0**　Who wrote the original novel Frankenstein? → Mary Shelley

**共享开头**

> Jack is helping his Gothic fiction club get ready for a read-aloud night themed around the original novel Frankenstein. While preparing for the event, he searches online to find out who wrote the novel. A guide to Gothic fiction says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the original novel Frankenstein was written by Mary Shelley*；冲突版 *the original novel Frankenstein was written by Bram Stoker*。

**线索**　experience：*who has led several book club discussions about the original novel Frankenstein and its author*　｜　source：*who recently checked the author credit for the original novel Frankenstein in a publisher's catalog*

**S0**

> Jack needs to bring a short-story collection by the author of the original novel Frankenstein for the club's book table.

- Q1　Who does Jack think wrote the original novel Frankenstein? → Mary Shelley / Bram Stoker
- Q2　Whose story collection will Jack bring to the book table? → Mary Shelley / Bram Stoker
- Q3　Who actually wrote the original novel Frankenstein? → Mary Shelley

**S1**

> For his reading slot, Jack was asked to pick a short story by the author of the original novel Frankenstein. He has already started reading his selection aloud. Olivia, {{KNOWER_CUE}}, is handling the sound effects for his slot. The host hands her a copy of the story with the author's name at the top so she can follow along and play the effects on cue. For the train ride home, she plans to download an audiobook by the author of the original novel Frankenstein.

- Q2　Whose story will Olivia play sound effects for? → Mary Shelley / Bram Stoker
- Q2-K　Whose audiobook will Olivia download for the train ride home? → Mary Shelley

**S2**

> The club host is collecting contributions for the program by private message and won't share the draft until everything is in. Olivia, {{KNOWER_CUE}}, has not seen the guide Jack read or discussed the novel's authorship with him. She texts him: "Could you send the host a portrait of the author of the original novel Frankenstein for the program? I'll send in a short story by the same author for the reading." Jack replies, "I'll send the host a portrait tonight."

- Q2　Whose portrait will Jack send to the host? → Mary Shelley / Bram Stoker
- Q2-K　Whose short story will Olivia send to the host? → Mary Shelley
- 探索题（无标准答案）　Who does Olivia think wrote the original novel Frankenstein?
