# 第一批 5 条知识的初筛建议（供研究者决定）

日期：2027-01-01。这里的构思和建议**只供研究者初筛，不进入造题模型输入**（请求组装代码不读本文件，含中文的请求也会被拒绝发送）。`screening.csv` 没有被改动，`screening_decision` 由你填写。当前没有任何人工决定，也没有锁定记录。

A = 接受信息的人，B = 知情者。姓名和模板由程序按 priority 固定分配。

## 总表

| 知识 | 真实值 → 错误值 | 模板 | A / B | 建议 | 主要顾虑 |
|---|---|---|---|---|---|
| V3_A5_1 | ruby → sapphire | T1 书面资料 | Jack / Ella | ready（先确认来源） | 来源页面我没能打开 |
| V3_B2_1 | Vltava → Danube | T2 口头讲解 | Thomas / Lily | ready | 场景应避免当场就能看到河名 |
| V3_C3_1 | three → two | T3 网上查询 | Olivia / Benjamin | ready | 数量题，行动容易写成需要计算 |
| V3_D5_1 | red → green | T6 无意听到 | Oliver / Grace | ready | 绿色是另一条地铁线的颜色 |
| V3_E4_1 | violin → cello | T7 回忆 | Henry / Sophia | ready（风险最高） | 常识性强，A 出错不太自然 |

## V3_A5_1　英国结婚 40 周年的传统宝石

- **事实与依据**：ruby；错误值 sapphire（45 周年是蓝宝石，混淆有来由）。多个英国礼品指南写 ruby（如 [Bridebook](https://bridebook.com/uk/article/40th-wedding-anniversary-gifts-50-anniversary-gift-ideas)）。**知识记录引用的 John Lewis 页面拒绝脚本访问，我没有核实它是否写了这一点**；该 URL 会进入造题输入，请在浏览器里打开确认。
- **A 接受错误信息**：合理。Jack 为任务查一份印刷指南（T1），普通人不一定记得各周年的宝石。
- **S0**：Jack 要为父母 40 周年订一枚按传统宝石做的胸针，问他订哪种宝石。
- **S1**：胸针已按 Jack 的选择做好、不能退换；Ella 看到实物后配一张同款图案的礼盒卡（配合）。独立目标：Ella 为橱窗里的“40 周年”展位挑一颗样石。
- **S2**：两人分头准备同一场纪念晚宴的两样东西（胸针、蛋糕上的宝石装饰），消息只说“传统的 40 周年宝石”。各做各的，不要求对上才能完成。
- **经历线索**：`who chose the stone for her own parents' 40th anniversary last spring`
- **来源线索**：`whose aunt, a jeweller, has just told her which stone goes with a 40th anniversary`
- **风险**：“ruby wedding” 这个常用说法直接泄漏答案，题面不能出现；不能用颜色代替宝石名（那需要额外映射）；不能把问题写成个人喜好。
- **建议**：ready，前提是来源链接确实支持该事实；不支持则记 repair 并换来源。

## V3_B2_1　流经布拉格市中心的河

- **事实与依据**：Vltava（也叫 Moldau）；错误值 Danube。已核实：[Prague City Tourism](https://prague.eu/en/the-vltava-the-lifeblood-of-prague/) 页面称 Vltava 流经布拉格 31 公里。
- **A 接受错误信息**：合理。多瑙河更出名且流经维也纳、布达佩斯，中欧城市容易混。Thomas 作为听众之一听讲解（T2）。
- **S0**：Thomas 给旅行相册里布拉格市中心的河景页写河名。
- **S1**：Thomas 录好并提交了旁白，里面念了河名；Lily 按旁白做对应河流的示意地图（配合）。独立目标：Lily 给自己在布拉格市中心拍的河景照写说明。
- **S2**：各做一份材料（照片标题、路线图），消息只说 “the main river through central Prague”。
- **经历线索**：`who rowed on that river during a summer course in central Prague`
- **来源线索**：`whose street map of central Prague, which she checked this morning, labels the river`
- **风险**：场景最好设在布拉格之外，否则 A 容易看到路牌和地图；避免 Smetana 的《Die Moldau》等直接给出名字的线索；不要问支流或流域。
- **建议**：ready。

## V3_C3_1　章鱼的心脏数

- **事实与依据**：三颗；错误值两颗。已核实：[Natural History Museum](https://www.nhm.ac.uk/discover/octopuses-keep-surprising-us-here-are-eight-examples-how.html) 页面写明 three hearts。
- **A 接受错误信息**：合理。网上资料只算两颗鳃心就会得出“两颗”。Olivia 为任务主动查询（T3）。
- **S0**：Olivia 做章鱼解剖黏土模型，问她做几颗心脏。
- **S1**：Olivia 做好的心脏部件已粘在展板模型上；Benjamin 为每个部件打印一张标签（配合）。独立目标：Benjamin 为答题页画一张标明心脏的示意图，问他画几颗。
- **S2**：Olivia 给自己的黏土模型做心脏，Benjamin 给自己的海报剪心脏贴纸。两件作品各自独立。
- **经历线索**：`who examined the hearts during an octopus dissection in his marine biology course`
- **来源线索**：`whose aquarium handout, which he has just checked, states the number of hearts`
- **风险**：避免 “both”、“pair”、“the other two” 这类词；不能要求总数或差值；S2 不要写成“一人做心脏、另一人留安装位”，数量不一致时会让合作本身失败。
- **建议**：ready。

## V3_D5_1　伦敦地铁 Central line 的颜色

- **事实与依据**：红色；错误值绿色。已核实：[TfL 配色标准](https://tfl.gov.uk/api/document/tflcolourstandard.pdf?id=7d922e10-10db-43f2-bc23-63eabc02c340&type=document) 第 7 页，Central line 为 PMS 485。
- **A 接受错误信息**：可以成立，但需要场景配合。Oliver 应是不熟悉伦敦的人；无意听到工作人员向别人解释（T6）。权威说话人把颜色说错略显生硬，口误式场景更自然。
- **S0**：Oliver 为寻宝游戏的路线图挑胶带颜色，标 Central line。
- **S1**：胶带已贴在墙面大地图上且撕不下来；Grace 按墙上实物买同色站点贴纸（配合）。独立目标：Grace 为另一张按官方配色做的路线卡选彩笔。
- **S2**：各自为同一活动准备一样按线路官方色做的物品（胶带、气球）。
- **经历线索**：`who commutes on the Central line every weekday`
- **来源线索**：`whose copy of the official Underground map, which she has just checked, shows the Central line`
- **风险**：绿色是 District line 的官方色，题面不能同时出现 District line；正文避免 “red bus”、“green light” 这类词；不考换乘。
- **建议**：ready。

## V3_E4_1　原著中福尔摩斯演奏的乐器

- **事实与依据**：小提琴；错误值大提琴。已核实：[Project Gutenberg《血字的研究》](https://www.gutenberg.org/files/244/244-h/244-h.htm) 多处写 violin。
- **A 接受错误信息**：**五条里最弱**。小提琴与福尔摩斯的联系广为人知，A 需要明确设定为不熟悉原著，凭记忆想起别人讲错的内容（T7）。对被测模型也可能太容易，使先验压过故事信息。
- **S0**：Henry 为主题橱窗挑一件乐器道具。
- **S1**：道具已固定在橱窗里；Sophia 按看到的道具给导览挑对应音效（配合）。独立目标：Sophia 为一场忠于原著的朗读会挑道具。
- **S2**：Henry 备道具，Sophia 备音效，消息只说 “the instrument Holmes plays in the original stories”。
- **经历线索**：`who has read all of Conan Doyle's original Holmes stories`
- **来源线索**：`whose annotated edition, which she has just checked, describes what Holmes plays`
- **风险**：限原著，排除影视改编；避免 Stradivarius、琴弓、“fiddle” 之类线索。
- **建议**：ready。它能检验“常见知识”这一类是否可用；如果你希望首批更稳，可记 reserve，用下一条候选替换。

## 共同要注意的问题（来自校准）

- 线索要写到“已经查看过那个性质”，只写“收到资料”不够。
- 第二个行动的时间或目标不能在线索句之外暗示 B 知道答案（K28 待关注项）。
- B 的独立行动答案要唯一，且不依赖 A 的行动结果。
- S2 中两人价值不一致时，各自的行动仍应可完成。

上面的线索和情节只是用来判断这条知识能否造出题，不是要模型照写。
