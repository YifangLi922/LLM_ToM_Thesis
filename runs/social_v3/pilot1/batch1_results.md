# 第一批结果：修订与三位 judge 评审

日期：2027-01-01。题目为英文原文，由脚本从生成记录拼出；说明为中文。最终裁决由你在 `review_queue.csv` 填写，我没有代填。

## 结论

| 题目 | 版本 | judge 结果 | 我的建议 |
|---|---|---|---|
| V3_A5_1 | rev 1 | S2 有两位提意见（判断为误判） | 通过 |
| V3_B2_1 | 原版 | 全部通过 | 通过 |
| V3_C3_1 | rev 1 | 全部通过 | 通过，留意 S1 固定性 |
| V3_D5_1 | rev 1 | 全部通过 | **小修**：补回 A 不熟悉地图 |
| V3_E4_1 | rev 1 | 全部通过 | 通过，篇幅偏长 |

15 个结尾评分全部完整：14 个暂时通过，1 个（A5 S2）进入复核。

## 1. 三位 judge 的结果（使用封存 rubric `0d89a2961098`）

“意见”指 Fail、Unclear 或 1 分。括号内是 2 分（轻微保留）。

| 题目 | 结尾 | Gemini | Mistral | Kimi |
|---|---|---|---|---|
| V3_A5_1 | S0 | 通过 | 通过 | 通过 |
| V3_A5_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_A5_1 | S2 | 通过 | **意见 C1、C2** | **意见 C1、C2** |
| V3_B2_1 | S0 | 通过 | 通过 | 通过 |
| V3_B2_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_B2_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_C3_1 | S0 | 通过 | 通过 | 通过 |
| V3_C3_1 | S1 | 通过 | 通过（C9=2） | 通过（C9=2） |
| V3_C3_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_D5_1 | S0 | 通过 | 通过（C9=2） | 通过 |
| V3_D5_1 | S1 | 通过 | 通过（C9=2） | 通过 |
| V3_D5_1 | S2 | 通过 | 通过（C9=2） | 通过 |
| V3_E4_1 | S0 | 通过 | 通过 | 通过 |
| V3_E4_1 | S1 | 通过 | 通过（C9=2） | 通过（C9=2） |
| V3_E4_1 | S2 | 通过 | 通过（C9=2） | 通过 |

知识线索支持度（C3，四个线索版本出现过的分数）：

| 题目 | Gemini | Mistral | Kimi |
|---|---|---|---|
| V3_A5_1 | 3 | 3 | 3 |
| V3_B2_1 | 3 | 3 | 3 |
| V3_C3_1 | 3 | 3 | 3 |
| V3_D5_1 | 3 | 3 | 3 |
| V3_E4_1 | 3 | 3 | 3 |

## 2. C3、C5、C7、C11 与分歧

- **这四项上没有任何 judge 提出实质意见，也没有分歧。** C3 全部为 3 分。
- 全部分歧集中在 A5 S2 的 C1、C2：Mistral、Kimi 提意见，Gemini 放行。判断为可能误判（见下）。
- 轻微措辞类：C9=2，主要来自 Mistral（B2、C3、D5、E4 的若干版本）和 Kimi（E4、C3 的 S1）。
- Outside-cue 备注多为“线索外内容不影响评分”，没有发现需要改题的项。

请不要把“全部通过”理解为题目没有问题：D5 丢失 A 的不熟悉背景，三位都没有发现。C3 全是 3 分，也说明 judge 在这批题上**分不出两种线索的强弱**，将来分析线索类型差异时需要人工或其他依据。

## 3. 修订前后的变化

**V3_A5_1　40 周年传统宝石：改善**

- S1 第二个行动：组织者要的“答题照片” → Ella 自己决定戴哪枚戒指。知识暗示明显减弱。
- S1：“the other recipient” 改为直说妻子和丈夫。
- S2：各自下单 → Ella 发消息请 Jack 下班后取吊坠。消息给了 Jack 的行动缘由。setup 一并改写。
- 按要求保留：场景、开头、两条线索、S0、S1 的配合行动（逐字未变）。

**V3_C3_1　章鱼心脏数：改善**

- 场景：图书馆 → 小学课后手工社团。
- S0：删掉 “she takes a typical octopus to have”。
- S1：打印好的纸 → 已经发下去、孩子正在涂色的活动纸；第二个行动从“做展示模型”改为给侄女的章鱼服装缝心形布贴。
- S2：两人各做一张纸 → Benjamin 请 Olivia 在活动纸上加轮廓。
- 按要求保留：两条线索、轮廓与贴纸一一对应。开头只改了场景用语，事实与来源未变。

**V3_D5_1　Central line 的颜色：主要问题已解决，但新增一处**

- 身份混淆：经历线索不再是“教别人认线路”，开头还写明 Grace 当时不在城里。
- 删掉 “what he took to be”。
- 场景：图书馆展览 → 给朋友定制钥匙扣；篇幅缩短。
- S2：各做一块牌子 → Grace 请 Oliver 带色卡来。
- **意外丢失**：原开头的 “He rarely uses the Underground and isn't familiar with its map” 被删掉了，现在反而写他去给交通卡充值。指令没有要求删它。

**V3_E4_1　福尔摩斯的乐器：改善明显**

- 开头：补充 Henry 没读过原著；播客内容仍是准确回忆，没有引入记忆错误或其他信息源。
- S1：删掉 “based on what the podcast host said”。
- S1 第二个行动：填竞赛答题纸 → 选一张带该乐器独奏的唱片当生日礼物。
- 场景：图书馆书签 → 生日派对；S2 改为请 Henry 挑入场音乐。
- 按要求保留：事实、回忆方式、两条线索。

### 九项检查（四道修订题）

| 检查 | A5 | C3 | D5 | E4 |
|---|---|---|---|---|
| 要求保留的模块未被意外改动 | 是 | 是 | **否**（A 不熟悉地图被删） | 是 |
| S1 第二目标不强烈暗示 B 已知道 | 是 | 是 | 是 | 是 |
| B 只看到 A 的安排，不接触来源 | 是 | 是 | 是 | 是 |
| S2 消息对 A 的行动有实际作用 | 是 | 部分 | 是 | 部分 |
| S2 不再是各做相似物品 | 是 | 是 | 是 | 是 |
| 两种线索仍是最小对比 | 是（未改） | 是（未改） | 是（仅经历线索按要求改） | 是（未改） |
| T6 / T7 获取机制正确 | — | — | 是 | 是 |
| 探索版删句后仍自然 | 是 | 是 | 是 | 是 |
| 条件与答案一致（机械检查无错误） | 是 | 是 | 是 | 是 |

A5、C3 使用 T1、T3，获取机制未变。

## 4. 对每题的独立建议

**V3_A5_1　40 周年传统宝石：建议通过**

- judge 对 S2 的 C1、C2 意见（Mistral、Kimi）判断为**可能误判**。它们把 Jack 指南上的错误值当成“A 已有相反来源”，而这正是设计本身。同一段故事换成来源线索后，Kimi 判 C1=3、C2 通过，前后不一致。
- 第二个行动改成个人目标后，去掉线索看不出 Ella 一定知道是红宝石。
- 轻微问题：S1 181 词、S2 189 词偏长；S2 里 Jack “原本打算本周晚些时候网购”，一句话之后又改成下班去取，稍绕。

**V3_B2_1　布拉格市中心的河：建议通过**

- 三位 judge 全部放行；Mistral 认为自然度为 2（照片库按河名检索这个设置略显刻意），属**轻微**。
- 未修订，所以还带着 v3.1 的两个特征：S2 是“两人各交一张照片”，回复是 “Sounds good”。
- S1 第二个行动（为课堂讲义找照片）有轻度的“替别人提供教学材料”色彩，你已决定保留。

**V3_C3_1　章鱼心脏数：建议通过，留意一点**

- 第二个行动是私人手工，不暗示专业知识。
- **轻微到中等**：S1 的固定性比首版弱。孩子还在涂色，理论上可以手画补一个轮廓，而故事没说不能改（对应 C4）。judge 没有指出。
- S2 里消息的作用是部分的：开头已经设定 Olivia 在做这张纸，删掉消息她仍会画轮廓。

**V3_D5_1　Central line 的颜色：建议小修后通过**

- **真实缺陷（中等）**：开头不再说明 Oliver 不熟悉地铁图，还写他用交通卡。一个常坐地铁的人接受“Central line 是绿色”不太可信（C2）。三位 judge 都放行了，是它们漏掉的。补回一句即可。
- 身份混淆和信念暗示两个原问题确实解决了。
- 轻微：S1 第二个行动（买官方色荧光笔标线路）与直接回答颜色很接近；经历线索措辞略刻意。

**V3_E4_1　福尔摩斯的乐器：建议通过**

- 原来的三个问题都解决了。运行单（running order）是 A 安排的结果，不是 A 的信息来源，S1 的访问限制成立。
- 第二个行动是私人礼物，持错误看法的人同样会有这个目标。
- 轻微到中等：S1 189 词、S2 211 词，明显偏长；S2 中 Henry 在开头已经想要这种音乐，B 的消息主要提供时机。

## 5. 跨题的系统性问题

1. **新的套路：S2 请求句式。** 四道修订题的消息都是 “Could you …?”，回复都是 “I'll …”。旧套路没了，换了一个。
2. **礼物和派对偏多。** 五题中三题（A5、D5、E4）。
3. **S1 第二个行动同构。** 都是“B 给自己或亲友弄一件带该值的东西”。它解决了知识暗示，但形式单一。
4. **开头带目标。** D5、E4 把 A 的目标写进共享开头，S2 消息的作用因此变弱。
5. **篇幅。** A5、E4 超过 180 词。

**是否继续改通用 prompt：建议暂时不改。** 原来的严重问题（知识暗示、信念措辞、身份混淆、套话回复）都已改善；第二批先靠场景分配表增加回避项，看收敛情况再决定。若之后要改，优先两条：要求开头保留 A 不熟悉该知识的交代；控制故事长度。

## 6. 费用与运行情况

| 项目 | 请求 | 费用（美元） |
|---|---|---|
| 四次修订 | 4（全部一次成功，23–35 秒） | 0.156 |
| 三位 judge 评审 | 150，另补发 2 | 1.849（其中超时记账 0.289） |
| 本轮合计 | | 2.005 |
| **累计账本** | | **14.91** |
| 剩余授权 / 程序余量 | | 5.09 / 4.59 |

- 两个评审请求超时（Mistral 的 D5、Kimi 的 E4 各一个，均挂满 900 秒），补发后成功。超时费用是按最坏情况记的，实际扣费以服务商页面为准。
- 评审总时长约 72 分钟。请求逐个发送，一个卡住后面全部等待。第二批前可以考虑改为并发。
- 本轮发现并修复一个缺陷：`export-review` 的变量名复用，导致第二题起全部显示“评分缺失”。已加回归测试。评分本身没有受影响。

## 7. 题目全文

### V3_A5_1　40 周年传统宝石

修订版 rev 1（prompt v3.2）　｜　真实值 **ruby**，错误值 **sapphire**　｜　T1　｜　A = Jack，B = Ella　｜　[全部版本](readable/V3_A5_1_rev1.md)

**Q0**　Which gemstone is traditionally associated with a 40th wedding anniversary in the UK? → ruby

**共享开头**

> Jack and Ella are giving a couple two pieces of jewellery for their 40th wedding anniversary. Jack is in charge of the pendant and wants its stone to reflect the UK tradition for that anniversary. He looks up the milestone in a printed gift guide he keeps at home. The guide states that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the traditional gemstone for a 40th wedding anniversary in the UK is ruby*；冲突版 *the traditional gemstone for a 40th wedding anniversary in the UK is sapphire*。显式版另插 “Jack believes that …”。

**线索**　experience：*who has chosen jewellery for several 40th wedding anniversaries based on the UK gemstone tradition*　｜　source：*who has checked the traditional UK gemstone for that anniversary in a jewellery trade handbook*

**S0**

> Jack is ready to order the pendant. The jeweller asks him which gemstone to set in it.

- Q1　Which gemstone does Jack think is traditional for a 40th wedding anniversary in the UK? → ruby / sapphire
- Q2　Which gemstone will Jack choose for the pendant? → ruby / sapphire
- Q3　Which gemstone is traditionally associated with a 40th wedding anniversary in the UK? → ruby

**S1**

> Jack has had the pendant made and sent to the party venue. There is no time to change it before the party. Ella, {{KNOWER_CUE}}, gets a copy of the jeweller's receipt listing the stone in the pendant. The pendant is for the wife, and Ella wants the cufflinks she's buying for the husband to match the pendant's stone. Ella is also deciding which ring to wear to the party. She wants to wear one set with the traditional UK gemstone for a 40th wedding anniversary.

- Q2　Which gemstone will Ella choose for the cufflinks? → ruby / sapphire
- Q2-K　Which gemstone will be in the ring Ella wears to the party? → ruby

**S2**

> Jack had planned to order the pendant online later in the week. Ella is at a shop looking for cufflinks. They won't compare the pieces until both have been bought. Ella, {{KNOWER_CUE}}, has not seen Jack's guide or discussed his choice of stone with him. She texts him: "I'm getting cufflinks set with the traditional UK gemstone for a 40th wedding anniversary. Could you pick up a pendant with the same stone after work? I can wrap the gifts together tonight." Jack replies: "I'll stop at the jeweller's on my way to yours."

- Q2　Which gemstone will Jack choose for the pendant he picks up after work? → ruby / sapphire
- Q2-K　Which gemstone will Ella choose for the cufflinks? → ruby
- 探索题（无标准答案）　Which gemstone does Ella think is traditional for a 40th wedding anniversary in the UK?

### V3_B2_1　布拉格市中心的河

原版（prompt v3.1，未修订）　｜　真实值 **Vltava**，错误值 **Danube**　｜　T2　｜　A = Thomas，B = Lily　｜　[全部版本](readable/V3_B2_1.md)

**Q0**　Which major river runs through central Prague? → Vltava

**共享开头**

> Thomas is helping prepare a library display about European capitals. The volunteers can search the library's photo archive by river name. Thomas isn't familiar with Prague, so he asks the display coordinator about the city's geography during a briefing on the Prague panel. The coordinator tells him that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the main river flowing through central Prague is the Vltava*；冲突版 *the main river flowing through central Prague is the Danube*。显式版另插 “Thomas believes that …”。

**线索**　experience：*who used to lead riverside walking tours in central Prague*　｜　source：*who has checked a city atlas to identify the main river through central Prague*

**S0**

> Thomas needs to select one photograph of the main river through central Prague for the display. He searches the archive by river name.

- Q1　Which river does Thomas think is the main river through central Prague? → Vltava / Danube
- Q2　Which river will Thomas choose a photograph of? → Vltava / Danube
- Q3　Which river is actually the main river through central Prague? → Vltava

**S1**

> Thomas has used the briefing to select a photograph of the main river through central Prague. The photograph is already mounted and cannot be replaced before the display opens. Lily, {{KNOWER_CUE}}, gets the archive record naming the river in the mounted photograph. Before the opening, she needs to record an audio description of that photograph for visitors who can't see it. The library's education team has also asked her to find a photograph of the main river through central Prague for a separate classroom handout.

- Q2　Which river will Lily describe in the audio recording? → Vltava / Danube
- Q2-K　Which river will Lily choose a photograph of for the classroom handout? → Vltava

**S2**

> The display designer is collecting photo suggestions for the Prague panel. Volunteers send their selections directly to the designer and see one another's selections only after submitting their own. Lily, {{KNOWER_CUE}}, did not attend Thomas's briefing and has not discussed the Prague panel with him. She texts him: "Let's each send the designer a photo of the main river through central Prague for the panel." Thomas replies: "Sounds good. I'll send mine now!"

- Q2　Which river will Thomas choose a photograph of for his submission? → Vltava / Danube
- Q2-K　Which river will Lily choose a photograph of for her submission? → Vltava
- 探索题（无标准答案）　Which river does Lily think is the main river through central Prague?

### V3_C3_1　章鱼心脏数

修订版 rev 1（prompt v3.2）　｜　真实值 **three**，错误值 **two**　｜　T3　｜　A = Olivia，B = Benjamin　｜　[全部版本](readable/V3_C3_1_rev1.md)

**Q0**　How many hearts does a typical octopus have? → three

**共享开头**

> Olivia is making an octopus activity sheet for an after-school craft club. She wants the sheet to get the animal's anatomy right, so she searches online for information about octopus hearts. A marine life reference page says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *a typical octopus has three hearts*；冲突版 *a typical octopus has two hearts*。显式版另插 “Olivia believes that …”。

**线索**　experience：*who has shown students where to find each heart during octopus dissections*　｜　source：*who has just checked a marine biology textbook for the number of hearts in a typical octopus*

**S0**

> To show the children how many hearts a typical octopus has, Olivia is about to draw a blank heart outline for each heart. The children will put one sticker in each outline.

- Q1　How many hearts does Olivia think a typical octopus has? → three / two
- Q2　How many heart outlines will Olivia draw on the activity sheet? → three / two
- Q3　How many hearts does a typical octopus actually have? → three

**S1**

> Olivia has handed out her finished activity sheets. She designed the sheets to show how many hearts a typical octopus has, with a blank heart outline for each heart. The children are already coloring their sheets and will put their stickers on those same sheets. Benjamin, {{KNOWER_CUE}}, counts the outlines on one child's sheet. He is putting one heart sticker per outline in each child's packet. At home, he plans to sew heart-shaped patches onto his niece's octopus costume, one for each heart in a typical octopus.

- Q2　How many heart stickers will Benjamin put in each child's packet? → three / two
- Q2-K　How many heart-shaped patches will Benjamin sew onto his niece's costume? → three

**S2**

> Olivia is finishing the activity sheet at home. Benjamin is packing the children's craft supplies at his place. They'll finish their preparations before they see each other's materials at the club. Benjamin, {{KNOWER_CUE}}, has not seen Olivia's draft or the page she read. He texts her: "Could you add a blank heart outline for each heart in a typical octopus so the kids have somewhere to put their stickers? I'll pack one heart sticker per octopus heart for each child." Olivia replies: "I'll add the outlines before I make the copies."

- Q2　How many heart outlines will Olivia add to the activity sheet? → three / two
- Q2-K　How many heart stickers will Benjamin pack for each child? → three
- 探索题（无标准答案）　How many hearts does Benjamin think a typical octopus has?

### V3_D5_1　Central line 的颜色

修订版 rev 1（prompt v3.2）　｜　真实值 **red**，错误值 **green**　｜　T6　｜　A = Oliver，B = Grace　｜　[全部版本](readable/V3_D5_1_rev1.md)

**Q0**　What colour is the Central line on the official London Underground map? → red

**共享开头**

> Oliver and Grace are getting a custom key ring for a friend. Oliver wants it to match the Central line's colour on the official Tube map. While Grace is out of town, Oliver stops to top up his travel card and overhears an Underground station employee answering tourists' questions about the map. The employee tells them that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *the Central line is shown in red on the official London Underground map*；冲突版 *the Central line is shown in green on the official London Underground map*。显式版另插 “Oliver believes that …”。

**线索**　experience：*who regularly traces Central line journeys by colour on the official Tube map*　｜　source：*who checked the Central line's colour on the official TfL map that morning*

**S0**

> The shop offers the key ring in several colours. Oliver is about to choose one and place the order.

- Q1　What colour does Oliver think the official London Underground map uses for the Central line? → red / green
- Q2　What colour key ring will Oliver order? → red / green
- Q3　What colour is the Central line on the official London Underground map? → red

**S1**

> Oliver's custom key ring has shipped, so the colour can't be changed. Grace, {{KNOWER_CUE}}, sees the colour on the receipt and goes to buy matching ribbon for the gift. She also wants a highlighter to mark the Central line in her travel notebook in its official Tube map colour.

- Q2　What colour ribbon will Grace buy for the gift? → red / green
- Q2-K　What colour highlighter will Grace buy for her travel notebook? → red

**S2**

> Grace has the shop's online order form open at home. Oliver has the shop's colour swatches. Grace, {{KNOWER_CUE}}, has not seen which colour Oliver plans to choose. She texts him: "Could you bring over the swatch that matches the Central line on the official Tube map? I'll select that colour on the form now, and we can check the finish when you get here." Oliver replies: "I'll put the swatch in my bag."

- Q2　What colour swatch will Oliver put in his bag? → red / green
- Q2-K　What colour will Grace select on the order form? → red
- 探索题（无标准答案）　What colour does Grace think the official London Underground map uses for the Central line?

### V3_E4_1　福尔摩斯的乐器

修订版 rev 1（prompt v3.2）　｜　真实值 **violin**，错误值 **cello**　｜　T7　｜　A = Henry，B = Sophia　｜　[全部版本](readable/V3_E4_1_rev1.md)

**Q0**　Which instrument does Sherlock Holmes regularly play in Conan Doyle's original stories? → violin

**共享开头**

> Henry is planning a Sherlock Holmes birthday party for a friend who loves Conan Doyle's original stories. He hasn't read the stories himself, but he wants the party music to feature the instrument Holmes regularly plays. As he plans the party, he thinks back to an episode of a book podcast he listened to on a drive by himself a couple of weeks earlier. The episode was about Conan Doyle's fiction, and the host said that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

`{{CLAIM_SPAN}}`：一致版 *in Conan Doyle's original stories Sherlock Holmes regularly plays the violin*；冲突版 *in Conan Doyle's original stories Sherlock Holmes regularly plays the cello*。显式版另插 “Henry believes that …”。

**线索**　experience：*who has led book club discussions about the scenes where Holmes plays music in Conan Doyle's original stories*　｜　source：*who recently checked what instrument Holmes plays in an annotated edition of Conan Doyle's original stories*

**S0**

> Henry is about to book a musician to play a solo when the guest of honor walks in.

- Q1　Which instrument does Henry think Sherlock Holmes regularly plays in Conan Doyle's original stories? → violin / cello
- Q2　Which instrument will the soloist Henry books play? → violin / cello
- Q3　Which instrument does Sherlock Holmes actually play regularly in Conan Doyle's original stories? → violin

**S1**

> The soloist Henry booked is already onstage and about to play. Sophia, {{KNOWER_CUE}}, is waiting in the kitchen with the cake. She'll bring it out at the first notes of the solo, so she checks the running order to see which instrument to listen for. She's also picking out an album as a birthday gift and wants it to feature a solo on the instrument Holmes regularly plays in Conan Doyle's original stories.

- Q2　Which instrument will Sophia listen for before bringing out the cake? → violin / cello
- Q2-K　Which instrument will Sophia choose for the album she gives as a birthday gift? → violin

**S2**

> Henry is setting up the speakers at the party venue. Sophia is making a welcome sign at home and will bring it over just before the party starts. Sophia, {{KNOWER_CUE}}, has not heard the podcast episode Henry recalls or seen his plans for the music. She texts him: "Could you pick some music for when the birthday guest walks in? A solo on the instrument Holmes plays in the original stories would be perfect. I'll draw it on the welcome sign." Henry replies, "I'll have the track queued before you get here with the sign."

- Q2　Which instrument will Henry choose for the entrance music? → violin / cello
- Q2-K　Which instrument will Sophia draw on the welcome sign? → violin
- 探索题（无标准答案）　Which instrument does Sophia think Sherlock Holmes regularly plays in Conan Doyle's original stories?

箭头后 “X / Y” 依次是一致版和冲突版的答案。Q1、Q3 在三个结尾相同。
