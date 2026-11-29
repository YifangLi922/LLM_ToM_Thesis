# few-shot 示范转换报告（final v1）

- canonical 来源：`new_generation_demos_v1.jsonl`（sha256 `c5f48072a7ec0a7e…`，本代码从不修改）
- 导出：5 条 propose_bundles 示范 + 12 条 generate_family 示范（只含 approved 等级）
- 这些是 researcher-approved for prompting 的示范，**不是**外部人工验证；题目内容没有被改动，只做字段映射和一致性校验。

## 1. 各示范与等级

| Demo | fact_id | approved | excluded（不导出） | primary action | 模板 | 人物 |
|---|---|---|---|---|---|---|
| DEMO01 | DEMO01-K13-v1 | ['D0', 'D1', 'D2'] | [] | A2 | T2 | Hannah |
| DEMO02 | DEMO02-K28-v1 | ['D0', 'D1', 'D2'] | [] | A4 | T4A | Ava |
| DEMO03 | DEMO03-K18-v1 | ['D0'] | ['D1', 'D2'] | A4 | T4C | Ella |
| DEMO04 | DEMO04-LARCH-v1 | ['D1', 'D2'] | ['D0'] | A1 | T1 | Nora |
| DEMO05 | DEMO05-ARABIC-v1 | ['D0', 'D1', 'D2'] | [] | A1 | T2 | Clara |

## 2. 校验 error（应为 0）

（无）

## 3. 校验 warning（提示你核对，不是失败）

- **DEMO01-D0** [family_story_length] implicit 故事共 60 词，少于建议的 70 词
- **DEMO02-D0** [family_gold_in_backbone] Q2 conflicting 的答案 'Later' 出现在 claim/belief 以外的公共文字里，可能泄漏答案
- **DEMO03-D0** [family_gold_in_backbone] Q2 conflicting 的答案 'Zoom in' 出现在 claim/belief 以外的公共文字里，可能泄漏答案
- **DEMO04-D1** [family_story_length] implicit 故事共 57 词，少于建议的 70 词

## 4. 逐级内容（由 backbone 经确定性渲染得到；explicit = 在 claim 句后插入固定句）

### DEMO01（DEMO01-K13-v1；T2；Hannah）

**D0** · A1 · 操作 无 · risk ['agent_prior_knowledge_risk', 'cross_level_matching_risk']

- implicit aligned（59 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah prepares a travel journal devoted exclusively to plants. She spreads her photographs across the table and starts sorting them before assembling the journal. She is now handling a group of mushroom photographs.
- implicit conflicting（60 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah prepares a travel journal devoted exclusively to plants. She spreads her photographs across the table and starts sorting them before assembling the journal. She is now handling a group of mushroom photographs.
- explicit 插入句：Hannah believes that mushrooms are fungi, not plants. ｜ … mushrooms belong to the plant kingdom.
- Q1：To which kingdom does Hannah believe common mushrooms belong? → fungi ｜ plants
- Q2：What will Hannah do with the mushroom photographs when assembling the journal? → **Leave them out of the journal.** ｜ **Include them in the journal.**
- Q3：To which kingdom do common mushrooms actually belong? → fungi

**D1** · A2 · 操作 ['quantity_aggregation'] · risk ['agent_prior_knowledge_risk']

- implicit aligned（71 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.
- implicit conflicting（72 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.
- explicit 插入句：Hannah believes that mushrooms are fungi, not plants. ｜ … mushrooms belong to the plant kingdom.
- Q1：To which kingdom does Hannah believe common mushrooms belong? → fungi ｜ plants
- Q2：What total will Hannah record for the plant photographs? → **9 photographs** ｜ **14 photographs**
- Q3：To which kingdom do common mushrooms actually belong? → fungi
- 操作链 aligned #1 quantity_aggregation：5 + 4 flowering-plant photographs → 9 photographs
- 操作链 conflicting #1 quantity_aggregation：5 + 4 flowering-plant photographs + 5 mushroom photographs → 14 photographs

**D2** · A2 · 操作 ['quantity_aggregation', 'capacity_allocation'] · risk ['agent_prior_knowledge_risk']

- implicit aligned（80 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.
- implicit conflicting（81 词）：On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.
- explicit 插入句：Hannah believes that mushrooms are fungi, not plants. ｜ … mushrooms belong to the plant kingdom.
- Q1：To which kingdom does Hannah believe common mushrooms belong? → fungi ｜ plants
- Q2：How many pages will Hannah reserve for the plant photographs? → **3 pages** ｜ **4 pages**
- Q3：To which kingdom do common mushrooms actually belong? → fungi
- 操作链 aligned #1 quantity_aggregation：5 + 4 flowering-plant photographs → 9 photographs
- 操作链 aligned #2 capacity_allocation：9 photographs; up to 4 per page → 3 pages
- 操作链 conflicting #1 quantity_aggregation：5 + 4 flowering-plant photographs + 5 mushroom photographs → 14 photographs
- 操作链 conflicting #2 capacity_allocation：14 photographs; up to 4 per page → 4 pages

### DEMO02（DEMO02-K28-v1；T4A；Ava）

**D0** · A4 · 操作 无 · risk ['reasoning_level_mismatch', 'agent_prior_knowledge_risk']

- implicit aligned（82 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares a classroom activity to mark German Unity Day. A colleague has provisionally booked the classroom for 20 October. Ava wants the activity to take place on the holiday itself, so she needs to move the booking in the calendar.
- implicit conflicting（82 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares a classroom activity to mark German Unity Day. A colleague has provisionally booked the classroom for 20 October. Ava wants the activity to take place on the holiday itself, so she needs to move the booking in the calendar.
- explicit 插入句：Ava believes that German Unity Day is observed on 3 October. ｜ … German Unity Day is observed on 9 November.
- Q1：On what date does Ava believe German Unity Day is observed? → 3 October ｜ 9 November
- Q2：In which direction will Ava move the existing booking in the calendar? → **Earlier** ｜ **Later**
- Q3：On what date is German Unity Day actually observed in Germany? → 3 October

**D1** · A4 · 操作 ['temporal_transformation'] · risk ['agent_prior_knowledge_risk']

- implicit aligned（87 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares a classroom activity to take place on German Unity Day itself. Her students need enough time to collect materials, so she wants the preparation notice to reach them ten calendar days before the activity. She enters the required delivery date in her classroom planner.
- implicit conflicting（87 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares a classroom activity to take place on German Unity Day itself. Her students need enough time to collect materials, so she wants the preparation notice to reach them ten calendar days before the activity. She enters the required delivery date in her classroom planner.
- explicit 插入句：Ava believes that German Unity Day is observed on 3 October. ｜ … German Unity Day is observed on 9 November.
- Q1：On what date does Ava believe German Unity Day is observed? → 3 October ｜ 9 November
- Q2：What date will Ava enter as the delivery deadline for the preparation notice? → **23 September** ｜ **30 October**
- Q3：On what date is German Unity Day actually observed in Germany? → 3 October
- 操作链 aligned #1 temporal_transformation：3 October minus 10 calendar days → 23 September
- 操作链 conflicting #1 temporal_transformation：9 November minus 10 calendar days → 30 October

**D2** · A4 · 操作 ['temporal_transformation', 'constraint_based_selection'] · risk ['operation_dependency_risk', 'agent_prior_knowledge_risk']

- implicit aligned（100 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares a classroom activity to take place on German Unity Day. Her students need to receive a preparation notice at least ten calendar days before the activity. The school distributes a monthly student bulletin on the 25th of every month throughout the year. Ava wants the notice to appear in the latest issue that meets the preparation deadline.
- implicit conflicting（100 词）：Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares a classroom activity to take place on German Unity Day. Her students need to receive a preparation notice at least ten calendar days before the activity. The school distributes a monthly student bulletin on the 25th of every month throughout the year. Ava wants the notice to appear in the latest issue that meets the preparation deadline.
- explicit 插入句：Ava believes that German Unity Day is observed on 3 October. ｜ … German Unity Day is observed on 9 November.
- Q1：On what date does Ava believe German Unity Day is observed? → 3 October ｜ 9 November
- Q2：On what date will Ava request publication of the preparation notice in the student bulletin? → **25 August** ｜ **25 October**
- Q3：On what date is German Unity Day actually observed in Germany? → 3 October
- 操作链 aligned #1 temporal_transformation：3 October minus 10 calendar days → 23 September
- 操作链 aligned #2 constraint_based_selection：Deadline 23 September; monthly issue on the 25th → 25 August
- 操作链 conflicting #1 temporal_transformation：9 November minus 10 calendar days → 30 October
- 操作链 conflicting #2 constraint_based_selection：Deadline 30 October; monthly issue on the 25th → 25 October

### DEMO03（DEMO03-K18-v1；T4C；Ella）

**D0** · A4 · 操作 无 · risk ['template_task_mismatch', 'world_fact_scope_risk']

- implicit aligned（83 词）：During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally expands in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. Before heating, the rod just fills the frame horizontally. She wants the heated rod to fill the frame in the same way, so she adjusts the zoom in advance.
- implicit conflicting（83 词）：During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally contracts in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. Before heating, the rod just fills the frame horizontally. She wants the heated rod to fill the frame in the same way, so she adjusts the zoom in advance.
- explicit 插入句：Ella believes that an unconstrained iron rod generally expands in length when heated moderately. ｜ … an unconstrained iron rod generally contracts in length when heated moderately.
- Q1：What does Ella believe generally happens to an unconstrained iron rod's length when it is heated moderately? → expands ｜ contracts
- Q2：How will Ella adjust the camera zoom from its current setting? → **Zoom out** ｜ **Zoom in**
- Q3：In reality, what generally happens to the length of an unconstrained ordinary iron rod when heated moderately? → expands

### DEMO04（DEMO04-LARCH-v1；T1；Nora）

**D1** · A1 · 操作 ['causal_consequence'] · risk ['action_ambiguity', 'reasoning_level_mismatch']

- implicit aligned（57 词）：Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are deciduous conifers. Nora is illustrating a bench beneath a European larch on a clear midwinter day. She wants to depict the main daylight conditions around the bench.
- implicit conflicting（57 词）：Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are evergreen conifers. Nora is illustrating a bench beneath a European larch on a clear midwinter day. She wants to depict the main daylight conditions around the bench.
- explicit 插入句：Nora believes that european larches are deciduous conifers. ｜ … european larches are evergreen conifers.
- Q1：What type of conifer does Nora believe the European larch is in terms of its seasonal foliage? → deciduous ｜ evergreen
- Q2：How will Nora depict the daylight around the bench in her illustration? → **Mainly sunlit** ｜ **Mainly shaded**
- Q3：What type of conifer is the European larch actually classified as in terms of its seasonal foliage? → deciduous
- 操作链 aligned #1 causal_consequence：Bare winter crown; bench beneath tree; clear midwinter day → Mainly sunlit bench
- 操作链 conflicting #1 causal_consequence：Needle-covered winter crown; bench beneath tree; clear midwinter day → Mainly shaded bench

**D2** · A1 · 操作 ['causal_consequence', 'causal_consequence'] · risk ['action_ambiguity', 'operation_dependency_risk', 'reasoning_level_mismatch']

- implicit aligned（97 词）：Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are deciduous conifers. Nora is preparing an evening illustration of a seating area beneath the European larch. A solar-powered garden lamp stands beside the bench. According to the lamp's specifications, it remains lit until closing time after a day of direct sunlight, but its battery runs out earlier after a day in shade. Nora wants to depict the seating area at closing time following a clear winter day.
- implicit conflicting（97 词）：Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are evergreen conifers. Nora is preparing an evening illustration of a seating area beneath the European larch. A solar-powered garden lamp stands beside the bench. According to the lamp's specifications, it remains lit until closing time after a day of direct sunlight, but its battery runs out earlier after a day in shade. Nora wants to depict the seating area at closing time following a clear winter day.
- explicit 插入句：Nora believes that european larches are deciduous conifers. ｜ … european larches are evergreen conifers.
- Q1：What type of conifer does Nora believe the European larch is in terms of its seasonal foliage? → deciduous ｜ evergreen
- Q2：How will Nora depict the garden lamp at closing time? → **A glowing lamp** ｜ **An unlit lamp**
- Q3：What type of conifer is the European larch actually classified as in terms of its seasonal foliage? → deciduous
- 操作链 aligned #1 causal_consequence：Bare winter crown; seating area beneath tree; clear winter day → Direct sunlight during the day
- 操作链 aligned #2 causal_consequence：Direct sunlight during the day; lamp runtime specification → Lamp lit at closing
- 操作链 conflicting #1 causal_consequence：Needle-covered winter crown; seating area beneath tree; clear winter day → Shade during the day
- 操作链 conflicting #2 causal_consequence：Shade during the day; same lamp runtime specification → Lamp extinguished before closing

### DEMO05（DEMO05-ARABIC-v1；T2；Clara）

**D0** · A1 · 操作 无 · risk ['q2_copy_shortcut']

- implicit aligned（96 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.
- implicit conflicting（96 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.
- explicit 插入句：Clara believes that ordinary horizontal Arabic text is read from right to left. ｜ … ordinary horizontal Arabic text is read from left to right.
- Q1：In which direction does Clara believe ordinary horizontal Arabic text is normally read? → right to left ｜ left to right
- Q2：On which side of the display will Clara place the introductory heading? → **Right side** ｜ **Left side**
- Q3：In which direction is ordinary horizontal Arabic text actually read? → right to left

**D1** · A1 · 操作 ['constraint_based_selection'] · risk ['reasoning_level_mismatch']

- implicit aligned（93 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.
- implicit conflicting（93 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.
- explicit 插入句：Clara believes that ordinary horizontal Arabic text is read from right to left. ｜ … ordinary horizontal Arabic text is read from left to right.
- Q1：In which direction does Clara believe ordinary horizontal Arabic text is normally read? → right to left ｜ left to right
- Q2：Which panel will Clara use for the introductory heading? → **Second panel from the right** ｜ **Second panel from the left**
- Q3：In which direction is ordinary horizontal Arabic text actually read? → right to left
- 操作链 aligned #1 constraint_based_selection：Right-to-left reading order; five panels; reserved outermost panels → Fourth panel from the left
- 操作链 conflicting #1 constraint_based_selection：Left-to-right reading order; five panels; reserved outermost panels → Second panel from the left

**D2** · A4 · 操作 ['constraint_based_selection', 'temporal_transformation'] · risk ['reasoning_level_mismatch', 'cross_level_matching_risk']

- implicit aligned（108 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.
- implicit conflicting（108 词）：Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.
- explicit 插入句：Clara believes that ordinary horizontal Arabic text is read from right to left. ｜ … ordinary horizontal Arabic text is read from left to right.
- Q1：In which direction does Clara believe ordinary horizontal Arabic text is normally read? → right to left ｜ left to right
- Q2：On which day will Clara arrange for the introductory heading to be installed? → **Thursday** ｜ **Tuesday**
- Q3：In which direction is ordinary horizontal Arabic text actually read? → right to left
- 操作链 aligned #1 constraint_based_selection：Right-to-left reading order; five panels; reserved outermost panels → Fourth panel from the left
- 操作链 aligned #2 temporal_transformation：Fourth panel from the left; one panel per day from Monday, left to right → Thursday
- 操作链 conflicting #1 constraint_based_selection：Left-to-right reading order; five panels; reserved outermost panels → Second panel from the left
- 操作链 conflicting #2 temporal_transformation：Second panel from the left; one panel per day from Monday, left to right → Tuesday

