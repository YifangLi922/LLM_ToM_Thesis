# 第三批（优先级 11–20）生成前清单

日期：2027-01-02。**尚未锁定、尚未生成，没有付费调用。** 生成 prompt 仍为 v3.2，两个示范和封存的 rubric 未改。

## 1. 初筛状态与来源

十条在 `screening.csv` 中均为 ready（研究者决定，Claude Code 代录）。

| 优先级 | 知识 | 真实值 → 错误值 | 模板 | 来源确认 |
|---|---|---|---|---|
| 11 | V3_A3_1 莫桑比克官方语言 | Portuguese → Swahili | T3 | 原 PDF，研究者确认 |
| 12 | V3_B1_1 克罗地亚首都 | Zagreb → Dubrovnik | T6 | 欧盟页面写明 Zagreb（前次脚本检查） |
| 13 | V3_C1_1 鸭嘴兽所属的纲 | Mammalia → Reptilia | T7 | San Diego Zoo 写明 Mammalia（前次脚本检查） |
| 14 | V3_D1_1 尤克里里弦数 | four → six | T1 | **来源已换为 Fender**，研究者确认；脚本访问返回 403 |
| 15 | V3_E2_1 达尔文考察船 | HMS Beagle → HMS Endeavour | T2 | NHM 页面（前次脚本检查） |
| 16 | V3_A4_1 加拿大夏季国球 | lacrosse → baseball | T6 | 原政府页面，研究者确认 |
| 17 | V3_B5_1 非洲最高峰 | Mount Kilimanjaro → Mount Kenya | T7 | National Geographic 页面可访问（前次脚本检查） |
| 18 | V3_C2_1 马铃薯块茎来源器官 | stem → root | T1 | UAEX 页面可访问（前次脚本检查） |
| 19 | V3_D2_1 萨克斯管所属家族 | woodwind → brass | T2 | Philharmonia 只间接说明，**补充 Yamaha**（本次脚本核实写明） |
| 20 | V3_E3_1 Frankenstein 作者 | Mary Shelley → Bram Stoker | T3 | Gutenberg 页面（前次脚本检查） |

已锁定的第一、二批事实没有改动。

## 2. 场景分配与回避项

每题 3–4 个回避项，按题分配，不全部叠加。

| 知识 | 场景类别 | 回避项 |
|---|---|---|
| A3_1 | home and family life | 图书馆；固定请求回复句式；单据传递 |
| B1_1 | school or adult classes（原 food and cooking） | 布展；分房间再约见；固定句式 |
| C1_1 | children's crafts and play | 两人做同类物品；分房间再约见；答案当口令或标签；分类问答套动作 |
| D1_1 | shopping and custom orders | 礼物或生日派对；单据传递；两人做同类物品 |
| E2_1 | arts and performance | 布展；固定句式；两人做同类物品 |
| A4_1 | community events and volunteering | 图书馆；礼物或生日派对；分房间再约见 |
| B5_1 | outdoor activities and nature | 布展；两人做同类物品；单据传递 |
| C2_1 | food and cooking | 答案当口令或标签；分类问答套动作；固定句式 |
| D2_1 | arts and performance | 答案当口令或标签；分类问答套动作；分房间再约见 |
| E3_1 | hobby clubs and games（原 celebrations and gifts） | 图书馆；礼物或生日派对；单据传递 |

发给模型的英文原文：

- public library
- museum display or exhibition preparation
- two people each making or submitting a similar item
- a gift or birthday party
- a request phrased as Could you ... answered with a reply that begins I will ...
- sorting into category rooms or areas and then meeting in the matching one
- passing on an arrangement through a confirmation slip or receipt
- making the target answer an arbitrary password, trigger word or label
- a classification quiz with a token action attached to it

说明：

- C2_1 保留 food and cooking。“优先有自然分类行动的情境”无法用现有控制字段表达（只有固定类别和回避项），留作复核关注点。
- 回避项不保证生效：第二批 C5 虽然设了回避项，仍复制了示范结构。复核时要逐题看。
- D2_1 新增的第二个来源链接会随 `source_urls` 一起发给造题模型。

## 3. 实际生成队列

按优先级，共 10 条：

`V3_A3_1 V3_B1_1 V3_C1_1 V3_D1_1 V3_E2_1 V3_A4_1 V3_B5_1 V3_C2_1 V3_D2_1 V3_E3_1`

确认后执行（`lock` 离线；不带 `--execute` 的 generate 只打印将发送的 ID）：

```bash
python src/run_social_pilot.py lock
python src/run_social_pilot.py generate --facts V3_A3_1 V3_B1_1 V3_C1_1 V3_D1_1 V3_E2_1 V3_A4_1 V3_B5_1 V3_C2_1 V3_D2_1 V3_E3_1
python src/run_social_pilot.py generate --facts <同上> --execute --budget-usd 24.5
python src/run_social_pilot.py render
python src/run_social_pilot.py review --facts <同上> --execute --budget-usd 24.5
python src/run_social_pilot.py export-review
```

- `--facts` 是必填项，只发送写出的 ID。任何一个 ID 未锁定、已生成、重复或处于暂停，整批都不发送。
- 生成失败（超时等）的条目自动暂停，需 `release --fact <ID> --reason "..."` 后才能重发。
- `lock` 会锁定所有 ready 的知识。D4_4 的决定留空，不会被锁定。

## 4. 请求预览

`preview_batch3/generation_request_<ID>.txt`，十条各一份。

## 5. 预算

| | 美元 |
|---|---|
| 累计已记账 | 18.35 |
| 授权 25 的剩余 | 6.65 |
| 程序上限 24.5 的余量 | 6.15 |
| 第三批常规估算（生成约 0.4，评审约 3.5） | 约 3.9（累计约 22.3） |
| 第三批偏高估算（含超时） | 约 5.5（累计约 23.9） |
| 如另做 C5 的 S2 修订 | 约 0.4 |

- 按常规估算够用。偏高估算加 C5 修订约 24.3，接近上限。
- 估算依据本轮实际：单题生成约 0.04 美元，单题完整评审约 0.29–0.35 美元。
- 第三批付费调用需要你另行确认。
