# Pilot v3 候选知识初筛表

**用途**　从 50 条候选中挑出约 20 个完整的 item families。W 是真实世界值，F 是给主角的信息源所说的错误值。下面的链接用于核对 W。F 是研究者拟定的干扰值，可信度仍要检查。这里没有任何一条已通过 judge 或研究者复核。

## 先看哪几条

按编号左侧的顺序看前五条。每条先花一两分钟想清楚三个结尾，再决定是否值得生成。表中顺序已与 JSONL 对齐。前 5、20、30、40、50 条在五个主题和五个模板上各自等量。初筛后允许失衡，先补同类候补，无法合理补齐时记录差异。模板是建议值，锁定前可改。

| 顺序 | 事实 | S1 可以怎么写 | S2 需要检查什么 |
|---|---|---|---|
| 1 | 世界水日 | A 订下不可改期的场地。B 从确认单得知日期，当天送展板，另在世界水日当天发布公众倡议。 | 只说节日名，两人各自确定到场日期。不能让 B 看过确认单。 |
| 2 | 澳大利亚首都 | A 选定城市风景作直播背景，已锁定。B 看过锁定画面，须为同城画面配音，另为独立的首都知识题选图。 | 两人各自找首都的照片和地图。B 的话要给 A 一个新的任务。 |
| 3 | 鸭嘴兽的纲 | A 选定不可调整的展区。B 根据展区通知布置照明，还要为独立的分类课程选资料包。 | 各自按动物所属的纲选择展区与配套音轨。先确认展馆确实按纲分区。 |
| 4 | 气压计测量的量 | A 已选好锁定的仪表板图层。B 从预览得知图层，要为它录制说明，另为标准气压计选教学图。 | 两人只知道仪器名，独立选择测量量相关素材。若两个任务都像在背定义，退回。 |
| 5 | 《傲慢与偏见》的作者 | A 已定稿一张作家肖像海报。B 收到署名校样后为海报配传记音频，另为独立的小说阅读活动订作家传记。 | 用作品名约定准备作者肖像和生平卡，不能先看到书封或海报。 |

这些是检查可行性的构想，不能直接当成合格题或塞进模型提示。S1 的事实结果必须让 B 知道具体值，又不能在故事中把它写给读者看。S2 与 S1 是同一开头的不同结尾。

## 每条知识怎么决定去留

1. **事实与错误值**　点开来源。核实限定条件、英文表述和唯一答案。若链接只是辅助材料，另加直接依据。货币须按本轮日期复核。F 应与 W 同类型，且外行有合理理由接受。F 在故事里只能由信息源陈述，不能以旁白确认。
2. **行动**　分别代入 W 和 F。A 都有事可做吗？S1 中，即使 B 马上纠正 A，配合行动还必须进行吗？B 的另一行动有没有独立理由？S2 的措辞会不会使两人知道对方选了什么？
3. **人物和提示**　A 能不知道吗？B 的经历与独立来源各自靠谱吗？删掉背景整句后，B 有没有其他身份暗示？检查日期、地点、别名、形容词和引文泄漏。
4. **多样性**　同一条关系尽量最多两题。风速与风向、两种乐器若互为镜像，只留其一。多次出现同一错误值、同样的展厅或海报安排时，优先保留自然且互补的题。先排除和开发题同一事实的改写。
5. **落表**　为每条写 ready、repair 或 reserve 及一句原因。ready 才能锁定。候补批次 reserve 与筛选结果 reserve 分字段保存。备选可先通过初筛，仍按需启用。

## 五类如何取舍

| 主题 | 本轮处理 | 最常见的风险 |
|---|---|---|
| 社会制度与惯例 | 延续旧类。纪念日与货币各五条 | 当地活动日期可以变，收款币种也可变。须直接锚定法定或约定事实。 |
| 地理与地标 | 新增。首都与地标所在城市各五条 | 避免实际旅行、订票信息或地址直接纠错。 |
| 生物与天文 | 保留生物子类。用天体属性归属吸收原来物理类中合适的值型事实 | 分类层级混用、专业度太高或复制水星题。 |
| 仪器、乐器与符号 | 缩窄原物品功能类，试验固定对应关系 | 最需要检查自然度。若别扭，先从这组让出名额。 |
| 文学与绘画 | 新增。作品到作者或画家 | 作品名歧义、同姓、封面泄漏、实际行动退化为口头答题。 |

每类约四题只是覆盖目标。日期和货币都属社会制度，选取照片和选取行程也可能有不同难度。分别记录 topic、answer_type、行动和模板。每类只有几条，暂不对领域难度排位。

## 1　社会制度与惯例

| 顺序 | ID 与来源 | 批次 | 模板 | 不透露答案的指代 | W | F |
|---:|---|---|---|---|---|---|
| 1 | [V3_001](https://www.un.org/sites/un2.un.org/files/2024/12/wwd2025_factsheet_eng.pdf#page=2) | 首选 | T1 | World Water Day | 22 March | 22 April |
| 6 | [V3_006](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.pt.html) | 首选 | T2 | the national currency of Poland | zloty | euro |
| 11 | [V3_002](https://www.un.org/en/observances/world-oceans-day) | 首选 | T3 | World Oceans Day | 8 June | 5 June |
| 16 | [V3_009](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.pt.html) | 首选 | T6 | the national currency of Thailand | baht | rupiah |
| 21 | [V3_003](https://www.unesco.org/en/days/literacy) | 首选 | T7 | International Literacy Day | 8 September | 5 October |
| 26 | [V3_007](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.pt.html) | 首选 | T1 | the national currency of Hungary | forint | euro |
| 31 | [V3_004](https://www.un.org/en/observances/world-environment-day) | 首选 | T2 | World Environment Day | 5 June | 22 April |
| 36 | [V3_010](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.pt.html) | 首选 | T3 | the national currency of South Korea | won | yen |
| 41 | [V3_005](https://digitallibrary.un.org/record/447991/files/A_RES_55_282-EN.pdf#page=1) | 候补 | T6 | the International Day of Peace | 21 September | 24 October |
| 46 | [V3_008](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.pt.html) | 候补 | T7 | the national currency of Switzerland | Swiss franc | euro |

## 2　地理与地标

| 顺序 | ID 与来源 | 批次 | 模板 | 不透露答案的指代 | W | F |
|---:|---|---|---|---|---|---|
| 2 | [V3_011](https://www.dfat.gov.au/about-australia) | 首选 | T2 | the capital of Australia | Canberra | Sydney |
| 7 | [V3_016](https://whc.unesco.org/en/list/252) | 首选 | T3 | the city where the Taj Mahal is located | Agra | Delhi |
| 12 | [V3_012](https://www.canada.ca/en/immigration-refugees-citizenship/services/settle-canada/land-climate.html) | 首选 | T6 | the capital of Canada | Ottawa | Toronto |
| 17 | [V3_017](https://whc.unesco.org/en/list/320) | 首选 | T7 | the city where the Sagrada Família basilica is located | Barcelona | Madrid |
| 22 | [V3_013](https://www.gov.br/g20/pt-br/sobre-o-g20/cidades-sede/brasilia-df) | 首选 | T1 | the capital of Brazil | Brasília | Rio de Janeiro |
| 27 | [V3_018](https://www.schoenbrunn.at/en/contact) | 首选 | T2 | the city where Schönbrunn Palace is located | Vienna | Salzburg |
| 32 | [V3_014](https://teara.govt.nz/en/capital-city/page-1) | 首选 | T3 | the capital of New Zealand | Wellington | Auckland |
| 37 | [V3_019](https://prague.eu/en/objevujte/charles-bridge-karluv-most) | 首选 | T6 | the city where Charles Bridge is located | Prague | Budapest |
| 42 | [V3_015](https://goturkiye.com/meetings/ankara) | 候补 | T7 | the capital of Türkiye | Ankara | Istanbul |
| 47 | [V3_020](https://whc.unesco.org/en/list/404/maps/) | 候补 | T1 | the city where the ancient Parthenon on the Acropolis is located | Athens | Sparta |

## 3　生物与天文

| 顺序 | ID 与来源 | 批次 | 模板 | 不透露答案的指代 | W | F |
|---:|---|---|---|---|---|---|
| 3 | [V3_021](https://animals.sandiegozoo.org/animals/platypus) | 首选 | T3 | the taxonomic class of platypuses | Mammalia | Reptilia |
| 8 | [V3_026](https://science.nasa.gov/solar-system/planets/planet-sizes-and-locations-in-our-solar-system/) | 首选 | T6 | the largest planet in our solar system | Jupiter | Saturn |
| 13 | [V3_023](https://animals.sandiegozoo.org/animals/scorpion) | 首选 | T7 | the taxonomic class of scorpions | Arachnida | Insecta |
| 18 | [V3_027](https://science.nasa.gov/photojournal/rugged-olympus-mons/) | 首选 | T1 | the planet with Olympus Mons | Mars | Venus |
| 23 | [V3_022](https://www.montereybayaquarium.org/visit/exhibits/giant-pacific-octopus) | 首选 | T2 | the taxonomic phylum of octopuses | Mollusca | Arthropoda |
| 28 | [V3_030](https://science.nasa.gov/saturn/moons/titan/) | 首选 | T3 | the planet that Titan orbits | Saturn | Jupiter |
| 33 | [V3_024](https://animals.sandiegozoo.org/animals/salamander-and-newt) | 首选 | T6 | the taxonomic class of salamanders | Amphibia | Reptilia |
| 38 | [V3_029](https://science.nasa.gov/uranus/) | 首选 | T7 | the planet that rotates on its side | Uranus | Neptune |
| 43 | [V3_025](https://www.montereybayaquarium.org/animals-the-ocean/animals-a-to-z/sunflower-star) | 候补 | T1 | the taxonomic phylum of sunflower sea stars | Echinodermata | Mollusca |
| 48 | [V3_028](https://science.nasa.gov/venus/venus-facts/) | 候补 | T2 | the planet with the highest mean surface temperature in our solar system | Venus | Mercury |

## 4　仪器、乐器与符号

| 顺序 | ID 与来源 | 批次 | 模板 | 不透露答案的指代 | W | F |
|---:|---|---|---|---|---|---|
| 4 | [V3_031](https://www.weather.gov/media/meg/education/Weather_Instruments_handout1.pdf#page=1) | 首选 | T6 | the quantity measured by a standard barometer | atmospheric pressure | humidity |
| 9 | [V3_036](https://openstax.org/books/chemistry-atoms-first/pages/2-3-atomic-structure-and-symbolism) | 首选 | T7 | the element with the symbol Na | sodium | nitrogen |
| 14 | [V3_034](https://philharmonia.co.uk/resources/instruments/saxophone/) | 首选 | T1 | the orchestral family of the saxophone | woodwind | brass |
| 19 | [V3_037](https://openstax.org/books/chemistry-atoms-first/pages/2-3-atomic-structure-and-symbolism) | 首选 | T2 | the element with the symbol Fe | iron | fluorine |
| 24 | [V3_032](https://www.weather.gov/media/meg/education/Weather_Instruments_handout1.pdf#page=1) | 首选 | T3 | the quantity measured by a standard anemometer | wind speed | wind direction |
| 29 | [V3_038](https://openstax.org/books/chemistry-atoms-first/pages/2-3-atomic-structure-and-symbolism) | 首选 | T6 | the element with the symbol Ag | silver | aluminium |
| 34 | [V3_039](https://openstax.org/books/chemistry-atoms-first/pages/2-3-atomic-structure-and-symbolism) | 首选 | T7 | the element with the symbol K | potassium | krypton |
| 39 | [V3_040](https://openstax.org/books/chemistry-atoms-first/pages/2-3-atomic-structure-and-symbolism) | 首选 | T1 | the element with the symbol Cu | copper | calcium |
| 44 | [V3_033](https://www.weather.gov/media/meg/education/Weather_Instruments_handout1.pdf#page=1) | 候补 | T2 | the quantity measured by a standard wind vane | wind direction | wind speed |
| 49 | [V3_035](https://orchestramap.carnegiehall.org/?active=french_horn&mapType=instruments) | 候补 | T3 | the orchestral family of the French horn | brass | woodwind |

## 5　文学与绘画

| 顺序 | ID 与来源 | 批次 | 模板 | 不透露答案的指代 | W | F |
|---:|---|---|---|---|---|---|
| 5 | [V3_041](https://www.gutenberg.org/cache/epub/1342/pg1342-images.html) | 首选 | T7 | the author of the novel Pride and Prejudice | Jane Austen | Charlotte Brontë |
| 10 | [V3_046](https://www.moma.org/collection/works/79802?page=1) | 首选 | T1 | the artist who painted The Starry Night (1889) | Vincent van Gogh | Claude Monet |
| 15 | [V3_042](https://www.gutenberg.org/ebooks/84?msg=welcome_stranger) | 首选 | T2 | the author of the novel Frankenstein | Mary Shelley | Bram Stoker |
| 20 | [V3_048](https://www.mauritshuis.nl/en/our-collection/artworks/670-girl-with-a-pearl-earring) | 首选 | T3 | the artist who painted Girl with a Pearl Earring | Johannes Vermeer | Rembrandt van Rijn |
| 25 | [V3_043](https://www.gutenberg.org/ebooks/768?hl=en-US) | 首选 | T6 | the author of the novel Wuthering Heights | Emily Brontë | Charlotte Brontë |
| 30 | [V3_049](https://www.moma.org/collection/works/79018/) | 首选 | T7 | the artist who painted The Persistence of Memory | Salvador Dalí | René Magritte |
| 35 | [V3_044](https://www.gutenberg.org/ebooks/35) | 首选 | T1 | the author of the novel The Time Machine | H. G. Wells | Jules Verne |
| 40 | [V3_050](https://guernica.museoreinasofia.es/gigapixel/en/?map1=RX) | 首选 | T2 | the artist who painted Guernica | Pablo Picasso | Salvador Dalí |
| 45 | [V3_045](https://www.gutenberg.org/ebooks/174) | 候补 | T3 | the author of the novel The Picture of Dorian Gray | Oscar Wilde | Charles Dickens |
| 50 | [V3_047](https://www.belvedere.at/en/press/klimt-collection-belvedere) | 候补 | T6 | the artist who painted The Kiss (Lovers) in the Belvedere collection | Gustav Klimt | Egon Schiele |

## 对应的数据文件

配套文件 `knowledge_candidates_v3_50.jsonl` 每行一条。除表格内容外还包含 Q0、两个完整英文从句、适用范围、场景建议、候选别名和逐条检查提示。字段 `status=candidate_unlocked` 表示尚未锁定。候选别名是人工核分的起点，先按问题类型复核，再放进评分表。来源链接、F 的合理性、B 的知识线索及三种行动尚需逐条审定。

五条原样题都留作开发材料。新候选与它们可能共享主题，尤其是天文和生物。保留相似度记录，避免按同一情境批量换词。若确认大批候选无法自然写成 S1，不用为填满 20 条而放宽验收。
