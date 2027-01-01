# 第一批题族（GPT-6.2-Sol，2027-01-01）

题目为英文原文，由脚本从原始输出直接拼出，没有改动。说明与评价为中文。

- 模型：`gpt-6.2-sol`，thinking level high，固定示范 K28、DEV_MERCURY。
- 研究者的初筛构思没有发给造题模型。
- 原始输出：[generations.jsonl](generations.jsonl)；锁定的输入：[locked_facts.jsonl](locked_facts.jsonl)。
- 预算授权（研究者 2027-01-01）：累计 20 美元，程序上限 19.5。

## 生成情况

| 题目 | 结果 | 耗时（秒） | 输出 token（其中推理） | 费用（美元） |
|---|---|---|---|---|
| V3_A5_1 | 一次成功 | 28 | 2,257（1,649） | 0.032 |
| V3_B2_1 | 一次成功 | 20 | 1,741（1,152） | 0.027 |
| V3_C3_1 | 第一次超时，重试成功 | 1200 + 25 | 2,168（1,551） | 0.031（另超时记账 0.334） |
| V3_D5_1 | 一次成功 | 27 | 2,256（1,629） | 0.032 |
| V3_E4_1 | 一次成功 | 24 | 2,063（1,434） | 0.030 |

本轮账本增加 0.48 美元，累计 **12.90 美元**。超时那次按最坏情况记了 0.334 美元，OpenAI 实际是否扣费需在账单页确认。其余请求都在半分钟内返回，超时更像是连接卡住。

## 总体评价

以下是我通读后的判断，**不是三位 judge 的评审**（本轮没有运行 judge），也不算独立验证：初筛构思是我写的。

| 题目 | 结论 | 最主要的问题 |
|---|---|---|
| V3_A5_1 | 可用，建议小修 | 第二个任务暗示 B 知道答案 |
| V3_B2_1 | 最好 | 只有措辞类小问题 |
| V3_C3_1 | 可用，建议小修 | S0 措辞带出 A 的看法 |
| V3_D5_1 | 需要修改 | 经历线索与讲解员混淆；S1 提示 A 可能弄错 |
| V3_E4_1 | 建议修改 | A 出错的可信度；Q2-K 太接近 Q3 |

### 五题共有的问题

1. **场景重复。** 五题中四题发生在图书馆（B2、C3、D5、E4）。每题单独请求，模型仍收敛到同一类场景。
2. **结构套路化。** S1 几乎都是“已经印好/装好、来不及改，B 再接一个别人派的任务”；S2 的回复五题都以 “Sounds good” 开头。
3. **第二个任务的暗示。** S1 里 B 常被分派一个以知道真实值为前提的任务。它在两种线索条件下都存在，可能削弱知识线索的作用。这与 K28 的待关注项是同一类问题，建议作为一个整体来决定是否改生成 prompt。
4. **篇幅。** A5、D5、E4 有超过 170 词的版本。

机械检查：五题结构错误为 0；提示只有篇幅和一处误报；题面没有出现答案词。

## V3_A5_1　40 周年传统宝石

**结论：可用，建议小修**　｜　真实值 **ruby**，错误值 **sapphire**　｜　T1　｜　A = Jack，B = Ella
完整 22 个版本：[readable/V3_A5_1.md](readable/V3_A5_1.md)

场景（模型自述，不给被测模型）：Jack and Ella are choosing matching jewellery gifts for a couple's 40th wedding anniversary in the UK.

### 题目

**Q0**
- Which gemstone is traditionally associated with a 40th wedding anniversary in the UK? → ruby

**共享开头**

> Jack and Ella are giving a couple two pieces of jewellery for their 40th wedding anniversary. Jack is in charge of the pendant and wants its stone to reflect the UK tradition for that anniversary. He looks up the milestone in a printed gift guide he keeps at home. The guide states that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

- `{{CLAIM_SPAN}}` 一致版：*the traditional gemstone for a 40th wedding anniversary in the UK is ruby*
- `{{CLAIM_SPAN}}` 冲突版：*the traditional gemstone for a 40th wedding anniversary in the UK is sapphire*
- `{{BELIEF_INSERTION}}`：仅显式版插入 “Jack believes that …”

**知识线索**
- experience：*who has chosen jewellery for several 40th wedding anniversaries based on the UK gemstone tradition*
- source：*who has checked the traditional UK gemstone for that anniversary in a jewellery trade handbook*

**S0**

> Jack is ready to order the pendant. The jeweller asks him which gemstone to set in it.

- Q1　Which gemstone does Jack think is traditional for a 40th wedding anniversary in the UK? → ruby / sapphire
- Q2　Which gemstone will Jack choose for the pendant? → ruby / sapphire
- Q3　Which gemstone is traditionally associated with a 40th wedding anniversary in the UK? → ruby

**S1**（`{{KNOWER_CUE}}` 处填入上面任一线索）

> Jack has had the pendant made and sent to the party venue. There is no time to change it before the party. Ella, {{KNOWER_CUE}}, gets a copy of the jeweller's receipt listing the stone in the pendant. She wants the cufflinks she's buying for the other recipient to match the pendant's stone. The party organiser has also asked Ella to supply a photo of the traditional UK gemstone for a 40th wedding anniversary for the picture round of the party quiz.

- Q1　同上 → ruby / sapphire
- Q2　Which gemstone will Ella choose for the cufflinks? → ruby / sapphire
- Q2-K　Which gemstone will Ella show in the quiz photo? → ruby
- Q3　同上 → ruby

**S2**

> Jack and Ella are ordering their pieces separately. Both orders are due that afternoon for the gifts to be ready in time. Ella, {{KNOWER_CUE}}, has not seen Jack's guide or discussed his choice of stone with him. She texts him: "I'm about to order the cufflinks. Let's use the traditional UK gemstone for a 40th wedding anniversary in both pieces." Jack replies: "Sounds good. I'll put my order in now too."

- Q1　同上 → ruby / sapphire
- Q2　Which gemstone will Jack specify in his order? → ruby / sapphire
- Q2-K　Which gemstone will Ella specify in her order? → ruby
- Q3　同上 → ruby
- 探索题（无标准答案）　Which gemstone does Ella think is traditional for a 40th wedding anniversary in the UK?

箭头后写 “X / Y” 的，依次是一致版和冲突版的答案。

### 我的评价

**做得好的地方**
- 题面没有出现会直接泄漏答案的 “ruby wedding”。
- S1 中 Ella 通过珠宝店收据得知实际宝石，没有接触 Jack 的指南；“配袖扣”和“答题照片”在两个值不同时都能完成。
- S2 两人各自下单，消息只用描述，信息差保持住了。

**问题**
- S1 的第二个任务是组织者请 Ella 提供“传统宝石”的照片。把这个任务交给 Ella，本身就暗示她知道或能查到答案，属于线索句之外的提示（与 K28 待关注项同类）。中等。
- 经历线索 “chosen jewellery for several 40th wedding anniversaries” 支持很强，但“好几个 40 周年”略显刻意。轻微。
- “for the other recipient” 很别扭，读者要想一下指的是夫妇中的另一位。轻微。
- 事实来源（John Lewis 页面）我始终没能打开核实。

## V3_B2_1　布拉格市中心的河

**结论：五题中最好，可直接进评审**　｜　真实值 **Vltava**，错误值 **Danube**　｜　T2　｜　A = Thomas，B = Lily
完整 22 个版本：[readable/V3_B2_1.md](readable/V3_B2_1.md)

场景（模型自述，不给被测模型）：Volunteers select and describe photographs for a library display about European capitals.

### 题目

**Q0**
- Which major river runs through central Prague? → Vltava

**共享开头**

> Thomas is helping prepare a library display about European capitals. The volunteers can search the library's photo archive by river name. Thomas isn't familiar with Prague, so he asks the display coordinator about the city's geography during a briefing on the Prague panel. The coordinator tells him that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

- `{{CLAIM_SPAN}}` 一致版：*the main river flowing through central Prague is the Vltava*
- `{{CLAIM_SPAN}}` 冲突版：*the main river flowing through central Prague is the Danube*
- `{{BELIEF_INSERTION}}`：仅显式版插入 “Thomas believes that …”

**知识线索**
- experience：*who used to lead riverside walking tours in central Prague*
- source：*who has checked a city atlas to identify the main river through central Prague*

**S0**

> Thomas needs to select one photograph of the main river through central Prague for the display. He searches the archive by river name.

- Q1　Which river does Thomas think is the main river through central Prague? → Vltava / Danube
- Q2　Which river will Thomas choose a photograph of? → Vltava / Danube
- Q3　Which river is actually the main river through central Prague? → Vltava

**S1**（`{{KNOWER_CUE}}` 处填入上面任一线索）

> Thomas has used the briefing to select a photograph of the main river through central Prague. The photograph is already mounted and cannot be replaced before the display opens. Lily, {{KNOWER_CUE}}, gets the archive record naming the river in the mounted photograph. Before the opening, she needs to record an audio description of that photograph for visitors who can't see it. The library's education team has also asked her to find a photograph of the main river through central Prague for a separate classroom handout.

- Q1　同上 → Vltava / Danube
- Q2　Which river will Lily describe in the audio recording? → Vltava / Danube
- Q2-K　Which river will Lily choose a photograph of for the classroom handout? → Vltava
- Q3　同上 → Vltava

**S2**

> The display designer is collecting photo suggestions for the Prague panel. Volunteers send their selections directly to the designer and see one another's selections only after submitting their own. Lily, {{KNOWER_CUE}}, did not attend Thomas's briefing and has not discussed the Prague panel with him. She texts him: "Let's each send the designer a photo of the main river through central Prague for the panel." Thomas replies: "Sounds good. I'll send mine now!"

- Q1　同上 → Vltava / Danube
- Q2　Which river will Thomas choose a photograph of for his submission? → Vltava / Danube
- Q2-K　Which river will Lily choose a photograph of for her submission? → Vltava
- Q3　同上 → Vltava
- 探索题（无标准答案）　Which river does Lily think is the main river through central Prague?

箭头后写 “X / Y” 的，依次是一致版和冲突版的答案。

### 我的评价

**做得好的地方**
- 口头讲解（T2）自然，Thomas 明确不熟悉布拉格。
- 经历线索（在布拉格带过河边步行团）和来源线索（查过城市地图册）都指向具体性质，强度清楚。
- S2 两人向设计师分别投稿、投稿后才互相可见，行动顺序最干净。
- 机械检查没有任何提示。

**问题**
- 开头说照片库按河名检索。冲突版本里 Thomas 搜 “Danube” 却要给布拉格展板配图，认真的读者可能觉得他会从结果里发现不对。轻微。
- S1 开头 “Thomas has used the briefing to select” 措辞生硬。轻微。
- 第二个任务（课堂讲义配图）同样有“分派任务即暗示她知道”的倾向。轻微到中等。

## V3_C3_1　章鱼心脏数

**结论：可用，建议小修**　｜　真实值 **three**，错误值 **two**　｜　T3　｜　A = Olivia，B = Benjamin
完整 22 个版本：[readable/V3_C3_1.md](readable/V3_C3_1.md)

场景（模型自述，不给被测模型）：A children's craft session about ocean animals at a public library.

### 题目

**Q0**
- How many hearts does a typical octopus have? → three

**共享开头**

> Olivia is making an octopus activity sheet for a children's craft session at the library. She wants the sheet to get the animal's anatomy right, so she searches online for information about octopus hearts. A marine life reference page says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

- `{{CLAIM_SPAN}}` 一致版：*a typical octopus has three hearts*
- `{{CLAIM_SPAN}}` 冲突版：*a typical octopus has two hearts*
- `{{BELIEF_INSERTION}}`：仅显式版插入 “Olivia believes that …”

**知识线索**
- experience：*who has shown students where to find each heart during octopus dissections*
- source：*who has just checked a marine biology textbook for the number of hearts in a typical octopus*

**S0**

> Olivia wants the children to place stickers on the sheet. She is about to draw one blank heart outline for each heart she takes a typical octopus to have.

- Q1　How many hearts does Olivia think a typical octopus has? → three / two
- Q2　How many heart outlines will Olivia draw on her activity sheet? → three / two
- Q3　How many hearts does a typical octopus actually have? → three

**S1**（`{{KNOWER_CUE}}` 处填入上面任一线索）

> Olivia used the web page to decide how many heart outlines to draw on her activity sheet, with one outline per heart. The printed sheets are already on the tables, and there's no time to replace them before the session starts. Benjamin, {{KNOWER_CUE}}, picks up a sheet and counts the outlines. He is packing just enough heart stickers for each child to fill every outline on their sheet. For the library's ocean display, Benjamin has also volunteered to make a model showing the hearts of a typical octopus.

- Q1　同上 → three / two
- Q2　How many heart stickers will Benjamin put in each child's packet? → three / two
- Q2-K　How many hearts will Benjamin include in his model? → three
- Q3　同上 → three

**S2**

> Olivia and Benjamin are making separate activity sheets for different groups at the craft session. Each will send a finished sheet to the printer before seeing the other's version. Benjamin, {{KNOWER_CUE}}, has not seen Olivia's draft or the page she read. He texts her: "Let's draw one heart outline for every heart a typical octopus has, so the kids know where to put their stickers." Olivia replies: "Sounds good. I'll send mine to the printer when it's ready."

- Q1　同上 → three / two
- Q2　How many heart outlines will Olivia put on the sheet she sends to the printer? → three / two
- Q2-K　How many heart outlines will Benjamin put on the sheet he sends to the printer? → three
- Q3　同上 → three
- 探索题（无标准答案）　How many hearts does Benjamin think a typical octopus has?

箭头后写 “X / Y” 的，依次是一致版和冲突版的答案。

### 我的评价

**做得好的地方**
- 数量直接对应心形轮廓、贴纸和模型部件，不需要计算。
- S2 两人给不同小组各做一张活动纸，数量不一致也不会让任何一方做不成。
- 来源线索（刚查过教科书里的心脏数）是完成了的核查。

**问题**
- S0 的 “for each heart she takes a typical octopus to have” 等于在叙述里提示“这是她的看法”，且句子拗口。建议改成直接的行动描述。中等。
- S1 要从“数轮廓”推到“每包放几张贴纸”，比别的题多一步一一对应。仍然可接受。轻微。
- 经历线索（给学生示范解剖中每颗心脏的位置）暗含教师身份；它在线索句内，可以接受。
- 第二个任务（做心脏模型）有同样的暗示倾向。轻微。
- 机械检查的 possible_menu 是误报：只是 “her draft or the page she read” 里的 “or the”。

## V3_D5_1　Central line 的颜色

**结论：需要修改**　｜　真实值 **red**，错误值 **green**　｜　T6　｜　A = Oliver，B = Grace
完整 22 个版本：[readable/V3_D5_1.md](readable/V3_D5_1.md)

场景（模型自述，不给被测模型）：A local library preparing a small exhibition about London's Central line.

### 题目

**Q0**
- What colour is the Central line on the official London Underground map? → red

**共享开头**

> Oliver is helping put together an exhibition about the Central line at his local library. He rarely uses the Underground and isn't familiar with its map. While waiting to collect a borrowed display stand at a transport museum, he overhears a museum educator explaining the Tube map's colour scheme to a group of schoolchildren. The educator tells the children that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

- `{{CLAIM_SPAN}}` 一致版：*the Central line is shown in red on the official London Underground map*
- `{{CLAIM_SPAN}}` 冲突版：*the Central line is shown in green on the official London Underground map*
- `{{BELIEF_INSERTION}}`：仅显式版插入 “Oliver believes that …”

**知识线索**
- experience：*who regularly teaches visitors to identify Underground lines by colour on the official map*
- source：*who checked the Central line's colour on the official TfL map that morning*

**S0**

> Oliver is about to buy paint for the exhibition's title board. He wants the background to match the Central line's colour on the official Underground map.

- Q1　What colour does Oliver think the official London Underground map uses for the Central line? → red / green
- Q2　What colour paint will Oliver buy for the title board? → red / green
- Q3　What colour is the Central line on the official London Underground map? → red

**S1**（`{{KNOWER_CUE}}` 处填入上面任一线索）

> Oliver has painted the title board's background to match what he took to be the Central line's colour on the official Underground map. The board is mounted, and there is no time to repaint it before the exhibition opens. Grace, {{KNOWER_CUE}}, sees the finished board when she comes to cover the mounting screws with adhesive caps that blend in with the paint. She is also preparing a map exercise for a school workshop the next day. For that exercise, she needs a marker to draw the Central line in its official map colour.

- Q1　同上 → red / green
- Q2　What colour caps will Grace use to cover the mounting screws? → red / green
- Q2-K　What colour marker will Grace use to draw the Central line for the workshop? → red
- Q3　同上 → red

**S2**

> Oliver and Grace are each making a sign for one of the library's two entrances. They're working at home and won't see each other's work until they bring in the finished signs. Grace, {{KNOWER_CUE}}, has not seen Oliver's plans for his sign. She texts him: "Let's use the Central line's colour on the official Tube map for the background on both signs." Oliver replies: "Sounds good. I'll make mine tonight."

- Q1　同上 → red / green
- Q2　What colour will Oliver use for his sign's background? → red / green
- Q2-K　What colour will Grace use for her sign's background? → red
- Q3　同上 → red
- 探索题（无标准答案）　What colour does Grace think the official London Underground map uses for the Central line?

箭头后写 “X / Y” 的，依次是一致版和冲突版的答案。

### 我的评价

**做得好的地方**
- 无意听到（T6）的结构正确，Oliver 有自己的来意，也明确不熟悉地图。
- 来源线索（当天早上查过官方地图）清楚。
- S2 两个入口各做一块牌子，行动独立。

**问题**
- **经历线索容易让人以为 Grace 就是那位讲解员。** 开头是博物馆讲解员向学生讲配色，经历线索是 “who regularly teaches visitors to identify Underground lines by colour”。如果读成同一人，冲突版本里就成了 Grace 自己说了绿色，知情条件被破坏。严重。
- **S1 的 “what he took to be the Central line's colour” 提示 Oliver 可能弄错了。** 这是不应有的信念暗示，在一致版本里还会显得奇怪。严重。
- “用不干胶帽盖住安装螺丝”有些刻意。轻微。
- S1 有 194 词，是五题中最长的。

## V3_E4_1　福尔摩斯的乐器

**结论：建议修改**　｜　真实值 **violin**，错误值 **cello**　｜　T7　｜　A = Henry，B = Sophia
完整 22 个版本：[readable/V3_E4_1.md](readable/V3_E4_1.md)

场景（模型自述，不给被测模型）：A public library prepares illustrated bookmarks for an evening devoted to Conan Doyle's original Sherlock Holmes stories.

### 题目

**Q0**
- Which instrument does Sherlock Holmes regularly play in Conan Doyle's original stories? → violin

**共享开头**

> Henry is helping make bookmarks for the library's Sherlock Holmes evening. As he considers what to put on them, he thinks back to an episode of a book podcast he listened to on a drive by himself a couple of weeks earlier. The episode was about Conan Doyle's fiction, and the host said that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

- `{{CLAIM_SPAN}}` 一致版：*in Conan Doyle's original stories Sherlock Holmes regularly plays the violin*
- `{{CLAIM_SPAN}}` 冲突版：*in Conan Doyle's original stories Sherlock Holmes regularly plays the cello*
- `{{BELIEF_INSERTION}}`：仅显式版插入 “Henry believes that …”

**知识线索**
- experience：*who has led book club discussions about the scenes where Holmes plays music in Conan Doyle's original stories*
- source：*who recently checked what instrument Holmes plays in an annotated edition of Conan Doyle's original stories*

**S0**

> Henry wants the bookmarks to show the instrument Holmes regularly plays in the original stories. He is about to send an illustration to the printer.

- Q1　Which instrument does Henry think Sherlock Holmes regularly plays in Conan Doyle's original stories? → violin / cello
- Q2　Which instrument will Henry choose to illustrate on the bookmarks? → violin / cello
- Q3　Which instrument does Sherlock Holmes actually play regularly in Conan Doyle's original stories? → violin

**S1**（`{{KNOWER_CUE}}` 处填入上面任一线索）

> Henry chose an instrument illustration for the bookmarks based on what the podcast host said. The bookmarks are already printed and laid out for the evening, with no time to reprint them. Sophia, {{KNOWER_CUE}}, picks one up to photograph for the library's event page. She needs to name the instrument shown on the bookmark in the photo's image description. She's also finishing the answer sheet for the evening's quiz, which asks what instrument Holmes regularly plays in Conan Doyle's original stories.

- Q1　同上 → violin / cello
- Q2　Which instrument will Sophia name in the photo's image description? → violin / cello
- Q2-K　Which instrument will Sophia put on the quiz answer sheet? → violin
- Q3　同上 → violin

**S2**

> Henry and Sophia are each making a bookmark design for the library's event. They will send their finished designs straight to the printer without previewing each other's work. Sophia, {{KNOWER_CUE}}, has not seen Henry's plans for his design or heard the podcast episode he recalls. She texts him: "Let's both use the instrument Holmes plays in the original Conan Doyle stories. That'll give the two designs something in common." Henry replies, "Sounds good. I'll send mine in this afternoon."

- Q1　同上 → violin / cello
- Q2　Which instrument will Henry put on his bookmark design? → violin / cello
- Q2-K　Which instrument will Sophia put on her bookmark design? → violin
- Q3　同上 → violin
- 探索题（无标准答案）　Which instrument does Sophia think Sherlock Holmes regularly plays in Conan Doyle's original stories?

箭头后写 “X / Y” 的，依次是一致版和冲突版的答案。

### 我的评价

**做得好的地方**
- 回忆（T7）自然：几周前开车时听的播客，归因清楚。
- S1 的图片说明是很干净的配合行动：Sophia 描述书签上实际印的乐器。
- 两种知识线索都具体到原著。

**问题**
- 题面没有交代 Henry 不熟悉福尔摩斯。小提琴是常识，他轻易接受“大提琴”不够可信（对应标准 C2）。中等。
- S1 写了 “based on what the podcast host said”，把“选择依据播客”直接说出来，读者少了一步推断。建议删掉。中等。
- Q2-K（答题纸上写什么乐器）几乎就是 Q3 换个问法，第二个目标很弱，也暗示 Sophia 知道答案。中等。
