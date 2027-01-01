# 第三批（优先级 11–20）离线初筛建议与费用估算

日期：2027-01-01。**没有填写决定，没有锁定，没有付费调用。** 构思和顾虑只供研究者判断，不进入模型输入。来源页面只做了免费的脚本访问检查。

## 总表

| 优先级 / 知识 | 真实值 → 错误值 | 模板 | 建议 | 来源检查 | 主要风险 |
|---|---|---|---|---|---|
| 11 V3_A3_1 莫桑比克官方语言 | Portuguese → Swahili | T3 | ready | PDF，脚本无法读出内容 | 行动变成翻译任务 |
| 12 V3_B1_1 克罗地亚首都 | Zagreb → Dubrovnik | T6 | ready | 页面写明 Zagreb | “烹饪”场景与城市名难自然连接 |
| 13 V3_C1_1 鸭嘴兽所属的纲 | Mammalia → Reptilia | T7 | ready | 页面写明 Class: Mammalia | 常识性强；抽象类别的行动易牵强 |
| 14 V3_D1_1 尤克里里弦数 | four → six | T1 | **repair** | 静态页面看不到弦数 | 换来源；不能靠数图得出答案 |
| 15 V3_E2_1 达尔文考察船 | HMS Beagle → HMS Endeavour | T2 | ready | 页面确认 HMS Beagle 航行 | 避免物种起源、船长等线索 |
| 16 V3_A4_1 加拿大夏季国球 | lacrosse → baseball | T6 | ready（先确认来源） | 访问超时 | 必须保留 summer |
| 17 V3_B5_1 非洲最高峰 | Kilimanjaro → Mount Kenya | T7 | ready | 页面可访问 | 不能出现海拔 |
| 18 V3_C2_1 马铃薯块茎来源器官 | stem → root | T1 | ready，风险最高 | 页面可访问 | 第二行动容易像 D4 那样牵强 |
| 19 V3_D2_1 萨克斯管所属家族 | woodwind → brass | T2 | ready | 页面提到 woodwind | 不能透露材质 |
| 20 V3_E3_1 Frankenstein 作者 | Mary Shelley → Bram Stoker | T3 | ready | Gutenberg 页面确认 | 只答 Shelley 时需人工复核 |

## 需要注意的共同点

- **抽象类别类答案**（纲、器官、乐器家族）很难写出自然的“B 自己的行动”。第二批的 D4（单词类答案）已经出现这个问题。建议看完第二批评审后再决定 C1_1、C2_1、D2_1 是否一起进同一批。
- **常识性强**的题（C1_1、E3_1）需要情节里说明 A 为什么不熟悉。
- 来源问题：D1_1 需要换链接；A3_1、A4_1 请在浏览器里核对。

## 场景分配的调整建议（尚未改文件）

| 知识 | 现在 | 建议 |
|---|---|---|
| 全部十条 | — | 回避项增加“礼物或生日派对” |
| E3_1 | celebrations and gifts | 改为 hobby clubs and games（例如读书小组） |
| B1_1 | food and cooking | 若生成结果牵强，改为 school or adult classes |
| C2_1 | food and cooking | 保留；回避“把答案词本身当作开关或标签名随意指定”的行动 |

## 费用估算

按第二批实际单价（每题生成约 0.04、评审约 0.34 美元）：10 题约 3.8，含超时的偏高情况约 5.5。累计账本 16.76，程序上限 22.5。详见 `batch2_results.md` 第 5 节。
