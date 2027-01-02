# 第二批修订与新题结果

日期：2027-01-02。造题用 prompt v3.2、gpt-6.2-sol（high）；评审用封存 rubric `0d89a2961098`。最终裁决列留空，等你复核。

## 结论

| 题目 | 版本 | judge 结果 | 我的复核建议 |
|---|---|---|---|
| V3_B3_1 | 第 1 次修订 | S0、S1 通过；S2 有一位要求复核（只针对探索题） | 建议通过 |
| V3_C5_1 | 第 1 次修订 | 全部通过 | **建议 S2 再小改一处**（Q2-K 有歧义，judge 没发现） |
| V3_E1_1 | 重发后首次生成 | S0、S1 通过；S2 有一位要求复核（我认为是误判） | 建议通过，备注独立行动偏弱 |
| V3_D4_3 | 首次生成（iPhone 15） | 全部通过 | 建议通过，备注“行动接近直接问答”和单据传递 |

四题机械检查都没有错误。E1 这次没有超时。本轮没有自动做任何下一次修订。

## 1. 第二批裁决记录

reviewer 均记为“研究者决定（Claude Code 代录）”。

| 题目（旧版本） | S0 | S1 | S2 |
|---|---|---|---|
| V3_A1_1 | pass | pass | pass |
| V3_B3_1 首版 | pass | revise | revise |
| V3_C5_1 首版 | revise | revise | revise |
| V3_D4_1 | reserve | reserve | reserve |

- A1 的两种 cue、same knower、探索题记为可行。
- A1、D4 的裁决在 `review_queue.csv` 当前行里。B3、C5 首版的裁决移入 `decision_history.jsonl`，新版本的裁决留空（包括文字没变的结尾）。

## 2. 三位 judge 评分

| 题目 | 结尾 | Gemini | Mistral | Kimi |
|---|---|---|---|---|
| V3_B3_1 | S0 | 通过 | 通过 | 通过 |
| V3_B3_1 | S1 | 通过 | 通过（C9=2） | 通过（C9=2） |
| V3_B3_1 | S2 | 通过 | **需复核**（C10=Fail、C11=Fail、C6=Fail） | 通过 |
| V3_C5_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_C5_1 | S1 | 通过（C1=2） | 通过（C9=2） | 通过（C9=2） |
| V3_C5_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_E1_1 | S0 | 通过 | 通过 | 通过 |
| V3_E1_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_E1_1 | S2 | 通过 | **需复核**（C1=1、C2=Fail） | 通过 |
| V3_D4_3 | S0 | 通过 | 通过 | 通过 |
| V3_D4_3 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_D4_3 | S2 | 通过 | 通过 | 通过 |

- C3（知识线索）：四题两种线索，三位 judge 全部 3 分。
- C9=2 多为“情节略刻意或偏长”。
- 两条评审请求首次超时（C5 的 Mistral、E1 的 Kimi），各补发一次后成功；其余复用缓存。

### 两处需复核的内容

- **B3 S2（Mistral，C6/C10/C11）**：只针对探索版。删掉线索句后，“I'll call a tour operator based there this afternoon” 仍暗示 Charlotte 知道是哪个国家。带线索的正式版没有问题。这句话首版就有，本次按你的要求没有改。我认为影响很小：探索题没有标准答案，这句只说“那里的旅行社”。是否接受由你决定。
- **E1 S2（Mistral，C1=1、C2=Fail，source 线索隔离评审）**：它认为 Ethan 有理由坚持 1914，所以不会采纳 1912。这正是冲突条件要构造的情况，我认为是误判。

## 3. 修订前后对比

### V3_B3_1（只改了三处，其余逐字相同）

| 位置 | 修订前 | 修订后 |
|---|---|---|
| experience 线索 | who spent a week traveling around the country on a previous trip to Petra | who visited Petra last year and handled her own visa paperwork for entry into the country where the site is located |
| S2 lead | She texts her | She texts Amelia |
| S2 Q2-K | In which country will Charlotte call a tour operator? | Which country is the tour operator Charlotte plans to call based in? |

- 三条反馈都落实了。指代问题消除，两国都没有出现。
- 新线索比原来长，支持靠“办过入境签证”这层推断；三位 judge 仍给 3 分。

### V3_C5_1（结构重写，事实、姓名、T6、两条线索不变）

| 结尾 | 修订前 | 修订后 |
|---|---|---|
| S0 | 报名某行星的讨论室 | 为讲话选一张该行星的照片 |
| S1 配合行动 | 进对应房间旁听 | 播放与照片对应的语音解说 |
| S1 独立行动 | 下载该行星的语音导览 | 下载该行星的课程指南 |
| S2 | 约在对应房间见面 | Mia 备照片，Ava 备对应解说，视频彩排 |

- 与 DEV_MERCURY 的“分房间、到房间见面”结构已经脱开。
- **问题（建议修）**：S2 消息说 “I'll cue the matching audio description”。“matching” 可以理解为“配合 Mia 的照片”。那样在冲突条件下，Ava 看到木星照片后会放木星的解说，Q2-K 就不再唯一指向 Saturn。setup 里“通话前各自准备”支持原意，但措辞有歧义。
- 轻微：仍是“每颗行星一份材料”的组织方式；S1 独立行动与首版几乎相同；S2 仍是 “Can we …? / I'll …” 句式，“She texts her” 指代不清。
- 如果要修，只改 S2 即可，约 0.4 美元（生成加评审），需要你授权。这会是 C5 的第 2 次修订，也是上限。

## 4. 两题新生成的复核意见

### V3_D4_3（iPhone 15）

- 情节：Hannah 为公司拍摄整理充电配件，回想起几周前 IT 技术员的一对一设备说明。S0 选手机端接口；S1 Lucas 凭借出单给库存补同款线，另为晚上的采访挑带内置插头的充电宝；S2 两人分头装包，Lucas 请 Hannah 往车里放一根备用线。
- 对照你的设计要求：S1 的补货不需要实际插到手机上，冲突条件下也能完成；独立行动基于真实规格；没有人通过观察接口、标签或测试发现规格；S2 的消息给出了“放备用线”这个新行动。
- 保留意见：
  - S0、S2 的问法是“选哪种接口的线”，离直接问接口不远。
  - S1 用出库单让 Lucas 看到安排，仍是“单据传递”这个高频结构。
  - S2 的消息作用中等：开头已经让 Hannah 整理充电配件，消息加的是“备用线”。
  - 仍是 “Can you …? / I'll …” 句式。
  - S1 有 175 词（偏长警告）；另一条警告是 “colleague” 触发关系词扫描，指的是第三人，不是 A、B 的关系。

### V3_E1_1（泰坦尼克年份）

- 情节：社团的时间旅行游戏。Ethan 查书决定起始年份。S0 输入年份；S1 James 看到队伍屏幕后跟到同一年，之后在单人模式探索沉船当年；S2 两人私下输入年份，James 发消息约在“沉船那年”见。
- 优点：A 接受错误年份成立；S1 的安排固定；S2 的消息直接决定 Ethan 的行动。
- 保留意见：
  - S0 接近直接回答。
  - S1 独立行动偏弱：“单人模式看那年还发生了什么”动机薄，行动还是输入年份。
  - S2 是“到按类别确定的地点或时间见面”，与示范 DEV_MERCURY 的结构相近。

## 5. 费用与数量

| 项目 | 请求数 | 费用（美元） |
|---|---|---|
| 造题（B3、C5 修订，E1、D4_3 生成） | 4 | 0.147 |
| 评审（含 2 条超时，按最坏情况记账 0.282） | 113 | 1.446 |
| 本轮合计 | 117 | **1.594** |

- 累计账本 **18.35** 美元。授权 25，剩余 6.65；程序上限 24.5，余量 6.15。
- 超时费用按预留额记账，实际扣费以服务商页面为准。
- **正式合格题族 6 个**：A5_1、B2_1、C3_1、D5_1、E4_1、A1_1。
- **reserve 1 个**：D4_1。
- **待裁决 4 个**（12 个结尾）：B3_1、C5_1、E1_1、D4_3。
- 未生成：第三批 10 条，以及留到后续批次的 D4_4。

## 6. 题目全文（当前版本）

箭头后 “X / Y” 依次是一致版和冲突版的答案。

### V3_B3_1

prompt v3.2，第 1 次修订　｜　真实值 **Jordan**，错误值 **Egypt**　｜　T3　｜　A = Amelia，B = Charlotte　｜　[全部版本](readable/V3_B3_1_rev1.md)

**Q0**　In which present-day country is the ancient city of Petra? → Jordan

**共享开头**

> Amelia is planning a trip to see the ancient city of Petra. To get her bearings, she searches online for the country where the site is located. A travel site she has used on previous trips says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the ancient city of Petra is in Jordan*；冲突版 *the ancient city of Petra is in Egypt*。

**线索**　experience：*who visited Petra last year and handled her own visa paperwork for entry into the country where the site is located*　｜　source：*who recently checked which country contains the ancient city of Petra in a travel atlas*

**S0**

> Amelia is ready to book a nonstop flight for her trip. She wants to land in the country where the ancient city of Petra is located.

- Q1　Which present-day country does Amelia think the ancient city of Petra is in? → Jordan / Egypt
- Q2　Which country will Amelia book a flight to? → Jordan / Egypt
- Q3　In which present-day country is the ancient city of Petra actually located? → Jordan

**S1**

> Amelia's nonstop flight has already taken off. Before boarding, she sent Charlotte her itinerary and asked her to buy a mobile data plan for the country where she'll land. Charlotte, {{KNOWER_CUE}}, opens the itinerary to choose a plan. For a later trip of her own, she also wants to reserve a rental car in the country where the ancient city of Petra is located.

- Q2　Which country will Charlotte buy Amelia a mobile data plan for? → Jordan / Egypt
- Q2-K　In which country will Charlotte reserve a rental car for her own trip? → Jordan

**S2**

> Amelia and Charlotte are considering taking the trip together. They've set aside time that evening to go over the details. Charlotte, {{KNOWER_CUE}}, has not seen Amelia's search results or discussed the destination with her. She texts Amelia: "Could you check flights to the country where the ancient city of Petra is? I'll call a tour operator based there this afternoon and ask about guided walks. We can compare notes tonight." Amelia replies: "I'll look up flights on my lunch break."

- Q2　Which country will Amelia look up flights to? → Jordan / Egypt
- Q2-K　Which country is the tour operator Charlotte plans to call based in? → Jordan
- 探索题（无标准答案）　Which present-day country does Charlotte think the ancient city of Petra is in?

### V3_C5_1

prompt v3.2，第 1 次修订　｜　真实值 **Saturn**，错误值 **Jupiter**　｜　T6　｜　A = Mia，B = Ava　｜　[全部版本](readable/V3_C5_1_rev1.md)

**Q0**　Which planet does the moon Titan orbit? → Saturn

**共享开头**

> Mia is taking her first astronomy course and is preparing a short recorded talk about Titan. The course provides labeled planet photos and audio descriptions. On her way to pick up her student ID, Mia passes an open classroom and overhears an astronomy instructor explaining moons to a group of visiting schoolchildren. The instructor says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *Titan is a moon of Saturn*；冲突版 *Titan is a moon of Jupiter*。

**线索**　experience：*who regularly fields questions about Titan and its orbit while volunteering at a planetarium*　｜　source：*who checked which planet Titan orbits on a space agency's website*

**S0**

> Mia wants to open her talk with a photo of the planet Titan orbits. She needs to choose a photo from the course collection.

- Q1　Which planet does Mia think Titan orbits? → Saturn / Jupiter
- Q2　Which planet's photo will Mia choose? → Saturn / Jupiter
- Q3　Which planet does Titan actually orbit? → Saturn

**S1**

> Mia wanted her talk to open with a photo of the planet Titan orbits. She has submitted her slides, and the instructor has locked them for today's recording. Ava, {{KNOWER_CUE}}, sees the planet name on the opening photo. She's running the sound and needs to play the audio description that matches the photo. For her ride home, Ava wants to download the course guide to the planet Titan orbits so she can read more about Titan.

- Q2　Which planet's audio description will Ava play? → Saturn / Jupiter
- Q2-K　Which planet's guide will Ava download? → Saturn

**S2**

> Mia and Ava are about to rehearse the opening over a video call. They'll get their materials ready separately before joining the call. Ava, {{KNOWER_CUE}}, did not hear the explanation Mia overheard and has not seen Mia's slides. She texts her: "Can we try opening with a photo of the planet Titan orbits? Have it ready to share when we get on the call, and I'll cue the matching audio description." Mia replies: "I'll have the slide ready before I call you."

- Q2　Which planet's photo will Mia get ready for the call? → Saturn / Jupiter
- Q2-K　Which planet's audio description will Ava cue for the call? → Saturn
- 探索题（无标准答案）　Which planet does Ava think Titan orbits?

### V3_D4_3

prompt v3.2，首次生成　｜　真实值 **USB-C**，错误值 **Lightning**　｜　T7　｜　A = Hannah，B = Lucas　｜　[全部版本](readable/V3_D4_3.md)

**Q0**　What type of charging port does the iPhone 15 have? → USB-C

**共享开头**

> Hannah is sorting out charging gear for a workplace video shoot that will use an iPhone 15. The task brings to mind a one-on-one equipment orientation she had with an IT technician a couple of weeks earlier. During that session, the technician said that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the iPhone 15 has a USB-C charging port*；冲突版 *the iPhone 15 has a Lightning charging port*。

**线索**　experience：*who has set up charging stations for iPhone 15 handsets on previous shoots*　｜　source：*who has checked the iPhone 15 charging port in Apple's technical specifications*

**S0**

> The stockroom sorts charging cables by the connector at the phone end. Hannah needs to pick a cable that will plug directly into the iPhone 15 at the shoot.

- Q1　What type of charging port does Hannah think the iPhone 15 has? → USB-C / Lightning
- Q2　What connector type will Hannah choose for the phone end of the cable? → USB-C / Lightning
- Q3　What type of charging port does the iPhone 15 actually have? → USB-C

**S1**

> Hannah has checked out a charging cable for the shoot's iPhone 15. The crew has already left with the cable and won't be back before the stockroom closes. Lucas, {{KNOWER_CUE}}, gets a copy of the checkout slip, which lists the connector type at the phone end of the cable. His closing duties include replacing checked-out cables from reserve stock, so he needs to replenish the bin Hannah took the cable from. Later that evening, he's meeting a colleague to film a short interview outdoors. He plans to bring a power bank with a built-in plug for the iPhone 15 they'll use.

- Q2　What connector type will be on the phone end of the cable Lucas uses to restock the bin? → USB-C / Lightning
- Q2-K　What connector type will Lucas choose for the power bank he's taking to the interview? → USB-C

**S2**

> Hannah is in the stockroom with the charging cables. Lucas is at the equipment desk, which stocks power banks with different built-in phone plugs. They'll pack separately and won't see what the other picked until they get to the shoot. Lucas, {{KNOWER_CUE}}, has not seen Hannah's packing plans. He texts her: "Can you put a spare cable that fits the iPhone 15 in the van's glove box? I'll pack a power bank that plugs straight into the phone." Hannah replies: "I'll put one there now."

- Q2　What connector type will Hannah choose for the phone end of the spare cable? → USB-C / Lightning
- Q2-K　What connector type will Lucas choose for the power bank? → USB-C
- 探索题（无标准答案）　What type of charging port does Lucas think the iPhone 15 has?

### V3_E1_1

prompt v3.2，首次生成　｜　真实值 **1912**，错误值 **1914**　｜　T1　｜　A = Ethan，B = James　｜　[全部版本](readable/V3_E1_1.md)

**Q0**　In what year did the Titanic sink? → 1912

**共享开头**

> Ethan is getting ready for a Titanic-themed session of his club's time-travel game. Players choose where their characters start on the timeline by entering a year. To pick a starting year for the session, Ethan consults a printed book about famous shipwrecks. The book says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the Titanic sank in 1912*；冲突版 *the Titanic sank in 1914*。

**线索**　experience：*who has spent years researching the Titanic's final voyage as a hobby*　｜　source：*who has just checked the date of the sinking in a maritime encyclopedia*

**S0**

> Ethan wants his character to start in the year the Titanic sank. The game is prompting him to enter a starting year.

- Q1　In what year does Ethan think the Titanic sank? → 1912 / 1914
- Q2　What starting year will Ethan enter? → 1912 / 1914
- Q3　In what year did the Titanic actually sink? → 1912

**S1**

> Ethan wanted his character to start in the year the Titanic sank. He has sent his character to the year he selected, and the game won't let him move to another year until the round ends. James, {{KNOWER_CUE}}, sees Ethan's destination year on the team screen. To play the round together, James needs to send his character to the same year. Later, James wants to see what else was happening in the year the Titanic sank. He plans to explore that year in the game's solo mode.

- Q2　What year will James travel to for the team round? → 1912 / 1914
- Q2-K　What year will James explore in solo mode? → 1912

**S2**

> In this round, players enter their destinations privately. The game reveals where they went only after both characters have set off. James, {{KNOWER_CUE}}, has not seen Ethan's book or discussed the starting year with him. He texts Ethan: "Want to team up? Meet me in the year the Titanic sank." Ethan replies: "I'll head there now."

- Q2　What year will Ethan send his character to first? → 1912 / 1914
- Q2-K　What year will James send his character to first? → 1912
- 探索题（无标准答案）　In what year does James think the Titanic sank?

