# 知识来源修改记录

只改尚未锁定的知识；第一批已锁定的事实和历史生成记录未改。

| 日期 | 知识 | 原链接 | 新链接 | 原因 |
|---|---|---|---|---|
| 2027-01-01 | V3_A1_1 | https://www.un.org/en/observances/world-oceans-day | https://www.un.org/depts/los/reference_files/worldoceansday.htm | 原链接静态页面读不到日期，改用联合国海洋事务司页面。 |
| 2027-01-01 | V3_D4_1 | https://www.icao.int/APAC/Meetings/2016%20AOPWG4/PresentationforBKKICAOMay2016_Recertification%20%28With%20Theme%29VF.pdf#page=46 | https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap4_section_2.html | 原链接返回 404，改用 FAA AIM 4-2-7、Table 4-2-2（页面写明采用 ICAO phonetic alphabet，P = Papa）；scope、world/alternative value 和 T7 不变。 |
| 2027-01-01 | V3_E1_1 | https://noaa.gov/rms-titanic | https://www.noaa.gov/rms-titanic | 改用研究者确认的 NOAA 官方页面地址。 |
| 2027-01-02 | V3_D1_1 | https://www.getty.edu/vow/AATFullDisplay?find=&logic=AND&note=work&subjectid=300201283 | https://www.fender.com/articles/instruments/7-reasons-to-play-ukulele | 原页面静态内容看不到弦数。研究者人工确认新页面写明四根弦（脚本访问返回 403）。保留 standard 限定。 |
| 2027-01-02 | V3_D2_1 | https://philharmonia.co.uk/resources/instruments/saxophone/ | 原链接保留，补充 https://hub.yamaha.com/winds/wood/the-woodwind-family-explained/ | 原页面只间接说明；Yamaha 页面写明萨克斯管被视为木管乐器。 |

同步修改了 `knowledge_candidates_v3_50.jsonl`、`Knowledge_Candidates_50_ZH.md` 和 `runs/social_v3/pilot1/screening.csv`。

未处理：V3_D4_2（未进入任何批次）仍使用同一个失效的 ICAO 链接，使用前需要更换。

## 2027-01-02：D4 类别替换

研究者决定（Claude Code 代录）。V3_D4_1、V3_D4_2（ICAO 拼读）移入 `knowledge_candidates_v3_retired.jsonl`，记录逐字保留；新增 V3_D4_3（沿用优先级 9、T7）和 V3_D4_4（沿用优先级 34、T2）。活跃候选仍为 50 条。

来源核实（2027-01-02）：
- V3_D4_3：Apple 支持页面写明 “iPhone 15 and later models have a USB-C connector”。
- V3_D4_4：Nintendo 支持页面第 4 步写明 “Insert two AA batteries”。
- V3_A3_1、V3_A4_1：保留原链接，由研究者人工确认内容。
