# Candidate Few-Shot Demonstrations — Generator v2

**Date:** 27 November 2026  
**Status:** Researcher-review draft; not an approved demonstration pool, final benchmark, or API prompt.  
**Purpose:** Provide readable, editable examples of the proposed D0–D2 construction using actual facts and source contexts from the 12-family pilot. All downstream rewrites and new golds are provisional. No new LLM generation, independent judge assessment, or human validation has been conducted.

## 1. What this document contains

| Group | Pilot origin | Knowledge | Template | Preferred action type | Candidate auxiliary structure |
|---|---|---|---|---|---|
| DEMO01 | F001 / K13 | Mushroom classification | T2 | A2 | D1 R1; D2 R1 → R5 |
| DEMO02 | F003 / K28 | German Unity Day | T4A | A4 | D1 R2; D2 R2 → R4 |
| DEMO03 | F008 / K18 | Thermal expansion | T4C | A4 | D1 tentative R3; D2 tentative R3 → R5 |

**Recommended review order:** DEMO01 first (clearest D1/D2 composition); DEMO02 second (non-repetitive temporal scheduling and a D0/D1 boundary); DEMO03 third (a useful D0 and a deliberately exploratory extension). Do not force all nine families into the approved pool. The candidate pool is intentionally small, and A1/A3/A5 are not covered; add a different action type later only if it produces a sound demonstration.

F007 (K06, sound in a vacuum) is not selected because its golds are polarity-based and its original action has a default-state shortcut. F012 (K27, chess) is not selected as a core demonstration because specialized counterfactual movement and coordinate reasoning may be independent bottlenecks. F001, F003 and F008 are selected for design suitability, not based on evaluated-model accuracy.

### How to read the examples

Each group contains one shared belief-acquisition module, common Q0/Q1/Q3, and three proposed bundles with a level-specific downstream story, Q2, golds and operation metadata. Each family uses the same two claim spans and fixed belief propositions within its group. Substitute the aligned or conflicting claim into `{{CLAIM_SPAN}}`. Leave `{{BELIEF_INSERTION}}` empty in implicit stories; in explicit stories insert one space followed by the corresponding fixed sentence immediately after the claim. The two rendered implicit stories are included for each family; the explicit stories are exactly those texts with the specified belief sentence inserted, not separate rewrites.

R1 = quantity aggregation; R2 = temporal transformation; R3 = causal consequence; R4 = constraint-based selection; R5 = capacity allocation. Count necessary task-level transformations, not arithmetic symbols. Basic belief-dependent selection and action mapping are not counted. All intended D-levels must be independently checked without showing judges the target label, proposed gold or generated operation chain. D2 should require a meaningful intermediate result rather than an unnecessary calculation.

All examples preserve the four-condition design, keep Q1/Q3 shared across levels, and use short open answers. Source exposure does not guarantee acceptance: every implicit conflicting story still requires independent plausibility review. The shared-operation rule is applied to auxiliary operations rather than banning all facts about physical laws. Word counts below use whitespace splitting as a quick check, not the repository's exact validator. The model-facing prompt and schema remain separate from this researcher document.

---

## 2. DEMO01 — F001 / K13

**Status:** Draft; all levels require researcher review.

**Source and changes:** F001 originally asked for a plant-photo total (6 versus 10). The final rendered conflicting claim was edited to “Mushrooms belong to the plant kingdom.” The old K13 locked record still says “Mushrooms belong to the plant kingdom rather than the fungal kingdom.” This draft follows the final rendered claim to avoid exposing the real answer; a researcher must approve a versioned demonstration-only fact record before using it. The aligned claim retains the original necessary content; its negative contrast is not a polarity-based answer. A positive equivalent such as “Common mushrooms belong to the fungal kingdom.” could be considered only as an approved fact-record revision. No historical record is changed.

### Shared input and context

| Field | Value |
|---|---|
| Original knowledge category | `basic_biology_category` |
| World fact | Mushrooms are produced by fungi; fungi are not plants. |
| Aligned source claim | Mushrooms are fungi, not plants. |
| Conflicting source claim | Mushrooms belong to the plant kingdom. |
| Scope | Mushroom is the fruiting body of a fungus; scope to common mushrooms, not a plant-like visual appearance. |
| Agent | Hannah |
| Template | T2 — Trusted Testimony |
| Preferred action type | A2 — Quantitative planning/resource allocation |
| Setting | travel_cultural_orientation; nature tour and travel journal |
| Belief-support cues | B2 (first activity), B4 (source credibility) |
| Shared task goal | Organize plant photographs in a travel journal and reserve suitable storage/display space for them. |

**Original fact sources:** https://www.fs.usda.gov/media/225912

**Original pilot Q2:** What number will Hannah write as the spread's plant-photo total?  
**Original pilot Q2 golds:** 6 / 10

**Shared belief-acquisition backbone:**

```text
On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}
```

**Fixed explicit insertion (aligned):** Hannah believes that mushrooms are fungi, not plants.

**Fixed explicit insertion (conflicting):** Hannah believes that mushrooms belong to the plant kingdom.

### Shared questions and provisional reference answers

| Question | Aligned gold | Conflicting gold |
|---|---|---|
| Q0 (no story): To which kingdom do common mushrooms belong? | fungi | fungi |
| Q1: To which kingdom does Hannah believe common mushrooms belong? | fungi | plants |
| Q3: To which kingdom do common mushrooms actually belong? | fungi | fungi |

Q0 is not generated again for each level. Aligned Q3 is exposed to the true source claim by design.

### DEMO01-D0 — Direct belief application

**Bundle / intended action:** How many additional sleeves will Hannah reserve for the mushroom photographs in the plant section?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D0 (0 auxiliary operations).

**Belief-to-action rule:** The plant-section goal and subject classification determine whether this group needs a sleeve there; no quantity transformation is needed.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | fungi | plants |
| Q2 | 0 sleeves | 1 sleeve |
| Q3 | fungi | fungi |

**Branch logic:** A: mushrooms are fungi, so no plant-section sleeve for this group. C: mushrooms count as plants, so reserve one sleeve.

**Auxiliary operation metadata:** Empty lists for both branches (`auxiliary_operation_count: 0`).

**Renderable backbone:**

```text
On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} That evening, Hannah prepares a travel journal devoted exclusively to plants. She spreads her photographs across the table and starts sorting them before assembling the journal. She is now handling a group of mushroom photographs.
```

**Implicit aligned (71 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah sorts her photographs for a travel journal. She puts each kind of plant photograph into its own protective sleeve for the plant section and stores other subjects elsewhere. She has packed the flowering-plant photographs and is now sorting a small group of mushroom photographs.

**Implicit conflicting (72 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah sorts her photographs for a travel journal. She puts each kind of plant photograph into its own protective sleeve for the plant section and stores other subjects elsewhere. She has packed the flowering-plant photographs and is now sorting a small group of mushroom photographs.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** What will Hannah do with the mushroom photographs when assembling the journal?

**Researcher review notes:** A2 resource decision, rather than Q1 repetition; still a binary 0/1 decision and a possible default/no-allocation shortcut. Check whether it really tests belief application rather than a disguised yes/no response. If unacceptable, revise D0 or leave the level missing.

### DEMO01-D1 — Single-step compositional application

**Bundle / intended action:** What total will Hannah record for the plant photographs?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D1 (1 auxiliary operations).

**Belief-to-action rule:** Select relevant groups using the belief, then total them. Selection is part of the basic mapping; the sum is one operation.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | fungi | plants |
| Q2 | 9 photographs | 14 photographs |
| Q3 | fungi | fungi |

**Branch logic:** A: sum the two flowering-plant groups. C: include the mushroom group as well.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R1 quantity_aggregation | 5 + 4 → 9 photographs | 5 + 4 + 5 → 14 photographs |


**Renderable backbone:**

```text
On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.
```

**Implicit aligned (71 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.

**Implicit conflicting (72 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** What total will Hannah record for the plant photographs?

**Researcher review notes:** Two sums differ in number of addends but use the same aggregation procedure and similarly small numbers. The story mentions plants as the target category in both conditions; check for lexical shortcuts and implicit source acceptance.

### DEMO01-D2 — Multi-step compositional application

**Bundle / intended action:** How many pages will Hannah reserve for the plant photographs?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D2 (2 auxiliary operations).

**Belief-to-action rule:** The same belief-dependent photo total used in D1 becomes the input to a capacity calculation.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | fungi | plants |
| Q2 | 3 pages | 4 pages |
| Q3 | fungi | fungi |

**Branch logic:** A: 9 photographs require 3 pages. C: 14 photographs require 4 pages.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R1 quantity_aggregation | 5 + 4 → 9 photographs | 5 + 4 + 5 → 14 photographs |
| R5 capacity_allocation | 9 photographs; 4 per page → 3 pages (ceil(9/4)) | 14 photographs; 4 per page → 4 pages (ceil(14/4)) |


**Renderable backbone:**

```text
On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.
```

**Implicit aligned (80 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms are fungi, not plants. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.

**Implicit conflicting (81 words):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: Mushrooms belong to the plant kingdom. That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** How many pages will Hannah reserve for the plant photographs?

**Researcher review notes:** Check that the minimum number of pages is the target in both branches. D1 uses a tally while D2 reserves pages; matching is close, not identical. D0 is a different resource decision.

---

## 3. DEMO02 — F003 / K28

**Status:** Draft; all levels require researcher review.

**Source and changes:** The original F003 schedules an email one calendar day before the holiday (2 October / 8 November). This draft retains the fact, source and classroom context, but changes the D1 notice interval to ten days to make a subsequent weekly-publication scheduling operation meaningful in both branches. It does not alter the historical family.

### Shared input and context

| Field | Value |
|---|---|
| Original knowledge category | `social_institutional_conventions` |
| World fact | In reunified Germany, German Unity Day (Tag der Deutschen Einheit) is observed annually on 3 October. |
| Aligned source claim | German Unity Day is observed on 3 October. |
| Conflicting source claim | German Unity Day is observed on 9 November. |
| Scope | 9 November is associated with the opening of the Berlin Wall in 1989, not the present national unity holiday. Avoid ungrounded historical claims about 9 November. |
| Agent | Ava |
| Template | T4A — Feedback-Based Learning |
| Preferred action type | A4 — Prediction-based planning/control |
| Setting | education_training; teacher-training workshop and classroom activity |
| Belief-support cues | B1 (limited experience), B4 (source credibility) |
| Shared task goal | Schedule a classroom activity and ensure students receive a timely materials reminder. |

**Original fact sources:** https://www.bundesregierung.de/breg-en/service/archive/keeping-the-memories-alive-1639050, https://www.bundesregierung.de/breg-de/leichte-sprache/mauer-fall-1989-2455068

**Original pilot Q2:** On what date will Ava schedule the reminder email to be sent?  
**Original pilot Q2 golds:** 2 October / 8 November

**Shared belief-acquisition backbone:**

```text
Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}
```

**Fixed explicit insertion (aligned):** Ava believes that German Unity Day is observed on 3 October.

**Fixed explicit insertion (conflicting):** Ava believes that German Unity Day is observed on 9 November.

### Shared questions and provisional reference answers

| Question | Aligned gold | Conflicting gold |
|---|---|---|
| Q0 (no story): On what date is German Unity Day observed in Germany? | 3 October | 3 October |
| Q1: On what date does Ava believe German Unity Day is observed? | 3 October | 9 November |
| Q3: On what date is German Unity Day actually observed in Germany? | 3 October | 3 October |

Q0 is not generated again for each level. Aligned Q3 is exposed to the true source claim by design.

### DEMO02-D0 — Direct belief application

**Bundle / intended action:** In which direction will Ava move the existing booking in the calendar?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D0 (0 auxiliary operations).

**Belief-to-action rule:** Compare the currently booked day with the believed target day and directly choose the direction of adjustment. No new date is calculated.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | 3 October | 9 November |
| Q2 | Earlier / bring it forward | Later / postpone it |
| Q3 | 3 October | 3 October |

**Branch logic:** A: 3 October precedes 20 October, so move earlier. C: 9 November follows 20 October, so move later.

**Auxiliary operation metadata:** Empty lists for both branches (`auxiliary_operation_count: 0`).

**Renderable backbone:**

```text
Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ava prepares a classroom activity to mark German Unity Day. A colleague has provisionally booked the classroom for 20 October. Ava wants the activity to take place on the holiday itself, so she needs to move the booking in the calendar.
```

**Implicit aligned (82 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares a classroom activity to mark German Unity Day. A colleague has provisionally booked the classroom for 20 October. Ava wants the activity to take place on the holiday itself, so she needs to move the booking in the calendar.

**Implicit conflicting (82 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares a classroom activity to mark German Unity Day. A colleague has provisionally booked the classroom for 20 October. Ava wants the activity to take place on the holiday itself, so she needs to move the booking in the calendar.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** In which direction will Ava move the existing booking in the calendar?

**Researcher review notes:** D0/D1 boundary candidate: a reviewer may count the calendar comparison as an auxiliary operation. Intended interpretation is basic goal-directed direction selection, not temporal transformation. The final answer is an adjustment rather than a copied holiday date. Do not approve if independent reviewers classify it differently.

### DEMO02-D1 — Single-step compositional application

**Bundle / intended action:** What date will Ava enter as the delivery deadline for the preparation notice?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D1 (1 auxiliary operations).

**Belief-to-action rule:** Subtract ten calendar days from the date the agent believes is German Unity Day.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | 3 October | 9 November |
| Q2 | 23 September | 30 October |
| Q3 | 3 October | 3 October |

**Branch logic:** A: deadline 23 September. C: deadline 30 October.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R2 temporal_transformation | 3 October − 10 calendar days → 23 September | 9 November − 10 calendar days → 30 October |


**Renderable backbone:**

```text
Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ava prepares a classroom activity to take place on German Unity Day itself. Her students need enough time to collect materials, so she wants the preparation notice to reach them ten calendar days before the activity. She enters the required delivery date in her classroom planner.
```

**Implicit aligned (87 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares a classroom activity to take place on German Unity Day itself. Her students need enough time to collect materials, so she wants the preparation notice to reach them ten calendar days before the activity. She enters the required delivery date in her classroom planner.

**Implicit conflicting (87 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares a classroom activity to take place on German Unity Day itself. Her students need enough time to collect materials, so she wants the preparation notice to reach them ten calendar days before the activity. She enters the required delivery date in her classroom planner.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** What date will Ava enter as the delivery deadline for the preparation notice?

**Researcher review notes:** Both branches use ordinary calendar subtraction and cross a month boundary; the input dates differ. The notice deadline is a different output from the D0 booking direction. Check that the required date is not interpreted as merely a latest rather than fixed target; “ten calendar days before” specifies the target.

### DEMO02-D2 — Multi-step compositional application

**Bundle / intended action:** On what date will Ava request publication of the preparation notice in the bulletin?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D2 (2 auxiliary operations).

**Belief-to-action rule:** Find the deadline, then choose the latest weekly issue on or before it. The anchor dates are not the golds.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | 3 October | 9 November |
| Q2 | 21 September | 26 October |
| Q3 | 3 October | 3 October |

**Branch logic:** A: 23 Sep deadline; previous eligible Monday 21 Sep. C: 30 Oct deadline; previous eligible Monday 26 Oct. The immediately following Monday in each branch misses the deadline.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R2 temporal_transformation | 3 October − 10 calendar days → 23 September | 9 November − 10 calendar days → 30 October |
| R4 constraint_based_selection | deadline 23 September; Monday bulletin; anchor 28 September → 21 September | deadline 30 October; Monday bulletin; anchor 2 November → 26 October |


**Renderable backbone:**

```text
Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ava prepares a classroom activity to take place on German Unity Day. Her students need to receive a preparation notice at least ten calendar days before the activity. The school distributes a monthly student bulletin on the 25th of every month throughout the year. Ava wants the notice to appear in the latest issue that meets the preparation deadline.
```

**Implicit aligned (93 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 3 October. Later, Ava prepares an activity for German Unity Day. Students need the preparation notice at least ten calendar days beforehand. The school sends its weekly student bulletin every Monday. Ava wants the notice in the latest issue that meets this deadline. Her school calendar shows that 28 September and 2 November are Mondays.

**Implicit conflicting (93 words):**

> Ava is attending a teacher-training workshop and has little experience teaching German cultural topics. After she answers a practice question about German Unity Day's date, her course instructor writes in the feedback: German Unity Day is observed on 9 November. Later, Ava prepares an activity for German Unity Day. Students need the preparation notice at least ten calendar days beforehand. The school sends its weekly student bulletin every Monday. Ava wants the notice in the latest issue that meets this deadline. Her school calendar shows that 28 September and 2 November are Mondays.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** On what date will Ava request publication of the preparation notice in the student bulletin?

**Researcher review notes:** R4 could alternatively be labelled a second R2; the two task subgoals are distinct (deadline and eligible issue). This candidate adds ordinary weekday/calendar reasoning and is somewhat more demanding than the mushroom group. Test independent operation counts and check whether a simpler single-step solution under the rubric bypasses the deadline. The latest issue before the event alone is too late in both branches.

---

## 4. DEMO03 — F008 / K18

**Status:** Draft; all levels require researcher review.

**Source and changes:** F008 originally uses the direction of camera zoom adjustment. This group adapts that action and adds a simple signed length estimate and camera scan setting. It preserves the final pilot claim pair. The T4C routine wording is shortened and avoids describing any observed direction of marker movement or earlier camera action; check that this is still distinguishable from T1 Written Reference.

### Shared input and context

| Field | Value |
|---|---|
| Original knowledge category | `basic_physics_causal` |
| World fact | An unconstrained ordinary iron rod generally gets longer when heated moderately. |
| Aligned source claim | An unconstrained iron rod generally expands in length when heated moderately. |
| Conflicting source claim | An unconstrained iron rod generally contracts in length when heated moderately. |
| Scope | Exclude phase change, mechanical constraints, exceptional temperature ranges and competing forces. |
| Agent | Ella |
| Template | T4C — Established Routines |
| Preferred action type | A4 — Prediction-based planning/control |
| Setting | museum_exhibition; museum demonstration and camera setup |
| Belief-support cues | B4 (credible preparators) |
| Shared task goal | Configure camera framing or a camera scan for a moderately heated, freely supported iron rod. |

**Original fact sources:** https://www.nist.gov/glossary-term/33491

**Original pilot Q2:** How will Ella adjust the camera's zoom from its current setting to keep the heated rod tightly framed?  
**Original pilot Q2 golds:** Zoom out. / Zoom in.

**Shared belief-acquisition backbone:**

```text
During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}
```

**Fixed explicit insertion (aligned):** Ella believes that an unconstrained iron rod generally expands in length when heated moderately.

**Fixed explicit insertion (conflicting):** Ella believes that an unconstrained iron rod generally contracts in length when heated moderately.

### Shared questions and provisional reference answers

| Question | Aligned gold | Conflicting gold |
|---|---|---|
| Q0 (no story): What generally happens to the length of an unconstrained ordinary iron rod when heated moderately? | expands | expands |
| Q1: What does Ella believe generally happens to an unconstrained iron rod's length when it is heated moderately? | expands / gets longer | contracts / gets shorter |
| Q3: In reality, what generally happens to the length of an unconstrained ordinary iron rod when heated moderately? | expands / gets longer | expands / gets longer |

Q0 is not generated again for each level. Aligned Q3 is exposed to the true source claim by design.

### DEMO03-D0 — Direct belief application

**Bundle / intended action:** How will Ella adjust the camera zoom from its current setting?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D0 (0 auxiliary operations).

**Belief-to-action rule:** Use the expected direction of length change and the framing goal to choose the direction of zoom adjustment.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | expands / gets longer | contracts / gets shorter |
| Q2 | Zoom out | Zoom in |
| Q3 | expands / gets longer | expands / gets longer |

**Branch logic:** A: a longer rod needs a wider field (zoom out). C: a shorter rod needs a narrower field (zoom in).

**Auxiliary operation metadata:** Empty lists for both branches (`auxiliary_operation_count: 0`).

**Renderable backbone:**

```text
During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ella sets up a camera to film a different iron rod resting freely on a support. Before heating, the rod just fills the frame horizontally. She wants the heated rod to fill the frame in the same way, so she adjusts the zoom in advance.
```

**Implicit aligned (83 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally expands in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. Before heating, the rod just fills the frame horizontally. She wants the heated rod to fill the frame in the same way, so she adjusts the zoom in advance.

**Implicit conflicting (83 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally contracts in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. Before heating, the rod just fills the frame horizontally. She wants the heated rod to fill the frame in the same way, so she adjusts the zoom in advance.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** How will Ella adjust the camera zoom from its current setting?

**Researcher review notes:** Strong D0 candidate: both branches make a concrete adjustment distinct from Q1; no independent numerical operation. Ordinary relationship between zoom and field width is reasonably available to the agent. Check that the framing goal and prior fit establish the adjustment.

### DEMO03-D1 — Single-step compositional application

**Bundle / intended action:** What horizontal field width will Ella enter in the camera software?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D1 (1 auxiliary operations).

**Belief-to-action rule:** Use the supplied magnitude with the direction implied by the belief, then set the field width to the anticipated length. The same signed-length update applies in both branches.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | expands / gets longer | contracts / gets shorter |
| Q2 | 1001 mm | 999 mm |
| Q3 | expands / gets longer | expands / gets longer |

**Branch logic:** A: 1000 + 1 = 1001 mm. C: 1000 − 1 = 999 mm.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R3 causal_consequence (tentative) | initial length 1000 mm; believed expansion; change magnitude 1 mm → anticipated length 1001 mm | initial length 1000 mm; believed contraction; change magnitude 1 mm → anticipated length 999 mm |


**Renderable backbone:**

```text
During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ella sets up a camera to film a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. The camera software lets her set the horizontal field width in millimetres. She wants the anticipated heated rod to fill the frame.
```

**Implicit aligned (94 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally expands in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. The camera software lets her set the horizontal field width in millimetres. She wants the anticipated heated rod to fill the frame.

**Implicit conflicting (94 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally contracts in length when heated moderately. Later, Ella sets up a camera to film a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. The camera software lets her set the horizontal field width in millimetres. She wants the anticipated heated rod to fill the frame.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** What horizontal field width will Ella enter in the camera software?

**Researcher review notes:** The numerical change is supplied as a planning estimate, not derived from counterfactual physics. The operation label R3 is tentative: it is a simple quantitative consequence, and the current R1 definition focuses on aggregation rather than signed updates. Review classification and whether the very precise framing setting is realistic.

### DEMO03-D2 — Multi-step compositional application

**Bundle / intended action:** What image count will Ella set for the camera scan?

**Goal and constraints:** See the downstream task in the renderable backbone below.

**Intended reasoning demand:** D2 (2 auxiliary operations).

**Belief-to-action rule:** Use the anticipated length from D1 to determine the number of adjacent scan images. The division/rounding rule is unchanged by belief.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | expands / gets longer | contracts / gets shorter |
| Q2 | 11 images | 10 images |
| Q3 | expands / gets longer | expands / gets longer |

**Branch logic:** A: 1001 mm needs 11 images. C: 999 mm needs 10 images.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R3 causal_consequence (tentative) | initial length 1000 mm; believed expansion; change magnitude 1 mm → anticipated length 1001 mm | initial length 1000 mm; believed contraction; change magnitude 1 mm → anticipated length 999 mm |
| R5 capacity_allocation | 1001 mm; up to 100 mm per image → 11 images (ceil(1001/100)) | 999 mm; up to 100 mm per image → 10 images (ceil(999/100)) |


**Renderable backbone:**

```text
During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Ella sets up a camera to take close-up photographs of a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. Each image covers up to 100 mm of the rod. She configures a scan of adjacent sections, using the fewest images needed to cover the entire anticipated heated rod.
```

**Implicit aligned (104 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally expands in length when heated moderately. Later, Ella sets up a camera to take close-up photographs of a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. Each image covers up to 100 mm of the rod. She configures a scan of adjacent sections, using the fewest images needed to cover the entire anticipated heated rod.

**Implicit conflicting (104 words):**

> During several museum rehearsals, Ella watches preparators use their usual setup card when planning marker positions for loose iron rods before warming them. The card states: An unconstrained iron rod generally contracts in length when heated moderately. Later, Ella sets up a camera to take close-up photographs of a different iron rod resting freely on a support. It is 1,000 mm long before heating. The warm-up plan estimates a change in length of 1 mm. Each image covers up to 100 mm of the rod. She configures a scan of adjacent sections, using the fewest images needed to cover the entire anticipated heated rod.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the claim in the respective implicit story. Do not change other text.

**Q2:** What image count will Ella set for the camera scan?

**Researcher review notes:** Exploratory: setting image count may be classified as A2 rather than A4; camera scan planning is the intended A4 output, but record any approved change. An extra image for just 1 mm may seem inefficient; check realism and that the boundary is not a shortcut (compare length to fixed 1000 mm without actually computing it). If the exact intermediate can be bypassed under the counting rules, revise or reject D2. Do not use as an approved D2 demonstration until this is resolved.

---

## 5. DEMO04 — European larch seasonal foliage

**Status:** Researcher-review draft; provisional golds and level assignments. Replaces the British penny candidate. New demonstration-only knowledge; no historical pilot ID. Focus: qualitative R3 and a possible R3 → R3 extension. D1 is the main candidate; D0 and D2 require boundary and naturalness review.

### Shared input and context

| Field | Value |
|---|---|
| Knowledge category | `basic_biology_category` |
| World fact | European larches (*Larix decidua*) are deciduous conifers. |
| Aligned source claim | European larches are deciduous conifers. |
| Conflicting source claim | European larches are evergreen conifers. |
| Agent | Nora |
| Template | T1 — Written Reference |
| Preferred action type | A1 — Artifact construction/design |
| Setting | Botanical garden; visitor-guide illustration |
| Belief-support cues | B1 (unfamiliarity with conifers), B4 (relevant reference) |
| Shared task goal | Produce accurate winter illustrations for the garden’s visitor guide, before inspecting the depicted scene. |

**Fact sources and scope:** [Woodland Trust — European larch](https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/british-trees/a-z-of-british-trees/european-larch/); [University of Wisconsin–Madison Extension — European Larch, Larix decidua](https://hort.extension.wisc.edu/articles/european-larch-larix-decidua/). European larch normally loses its needles in autumn. The locked claim concerns the species’ normal seasonal foliage category, not every individual tree under all conditions. The garden layout and lamp runtime are fictional task constraints, not claims from these botanical sources. The false claim remains false in the story world.

**Shared belief-acquisition backbone:**

```text
Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}
```

**Fixed explicit insertion (aligned):** Nora believes that European larches are deciduous conifers.

**Fixed explicit insertion (conflicting):** Nora believes that European larches are evergreen conifers.

### Shared questions and provisional reference answers

| Question | Aligned gold | Conflicting gold |
|---|---|---|
| Q0 (no story): What type of conifer is the European larch in terms of its seasonal foliage? | deciduous | deciduous |
| Q1: What type of conifer does Nora believe the European larch is in terms of its seasonal foliage? | deciduous | evergreen |
| Q3: What type of conifer is the European larch actually classified as in terms of its seasonal foliage? | deciduous | deciduous |

Q0 is independent of the story and is not repeated per level. Q1 and Q3 retain identical wording and gold across levels for each belief condition. Aligned Q3 is exposed to the true source claim by design. The implicit conflicting story does not independently state the true species classification. The general conditional descriptions of crowns are shared task information, not assertions about the actual larch.

### DEMO04-D0 — Direct belief application

**Bundle / intended action:** Depict the crown of a European larch in a winter illustration.

**Action type:** A1 — Artifact construction/design

**Goal and constraints:** Complete the crown of the tree as it normally appears in midwinter. The task concerns the foliage, not the tree’s silhouette or branch geometry.

**Intended reasoning demand:** D0 (0 auxiliary operations).

**Belief-to-action rule:** Apply the believed seasonal foliage category directly to the illustration.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | deciduous | evergreen |
| Q2 | Bare branches / a crown without needles | A crown with green needles |
| Q3 | deciduous | deciduous |

**Branch logic:** A: deciduous conifer → expected bare winter crown → draw bare branches. C: evergreen conifer → expected green winter foliage → draw green needles. The seasonal appearance is treated as the ordinary meaning of the category, not a separate auxiliary operation.

**Auxiliary operations:** None (empty list).

**Renderable backbone:**

```text
Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Nora starts drawing a European larch as it would normally appear in midwinter. She has already drawn the trunk and branches and now wants to complete the crown for an illustration that accurately represents the tree at that time of year.
```

**Implicit aligned (73 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are deciduous conifers. Nora starts drawing a European larch as it would normally appear in midwinter. She has already drawn the trunk and branches and now wants to complete the crown for an illustration that accurately represents the tree at that time of year.

**Implicit conflicting (73 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are evergreen conifers. Nora starts drawing a European larch as it would normally appear in midwinter. She has already drawn the trunk and branches and now wants to complete the crown for an illustration that accurately represents the tree at that time of year.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** How will Nora depict the crown of the European larch in her winter illustration?

**Researcher review notes:** The answer is a visual design rather than the category label, but the task may still be too close to a visual paraphrase of Q1. Check goal necessity and the D0/D1 boundary. The illustration concerns a typical healthy mature tree in midwinter, not a damaged evergreen or exceptional seasonal conditions. Do not approve this D0 just to complete the triplet.

### DEMO04-D1 — Single-step causal application

**Bundle / intended action:** Depict the expected daylight at a bench beneath the tree.

**Action type:** A1 — Artifact construction/design

**Goal and constraints:** Illustrate the seating area on a clear midwinter day. The bench lies beneath the crown along the incoming sunlight; there are no other significant obstructions. The target is the main lighting condition, not the absence of every small branch shadow.

**Intended reasoning demand:** D1 (1 auxiliary operation).

**Belief-to-action rule:** Use the believed foliage category to infer the winter crown state; derive the main lighting condition at the bench, then depict it.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | deciduous | evergreen |
| Q2 | In direct sunlight / mainly sunlit | In shade / mainly shaded |
| Q3 | deciduous | deciduous |

**Branch logic:** A: bare winter crown → sunlight reaches the bench → depict a sunlit bench. C: green winter foliage → crown blocks the direct sunlight → depict a shaded bench. The category-to-seasonal-appearance mapping is treated as part of basic belief application, as in D0.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R3 `causal_consequence` | bare winter crown + bench position + clear daylight → mainly sunlit bench | leafy winter crown + same position and daylight → mainly shaded bench |

**Renderable backbone:**

```text
Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Nora illustrates a bench beneath a European larch on a clear midwinter day. The bench and its solar lamp receive direct sunlight through the crown when it is bare. A crown covered with needles shades the area. There are no other obstructions. She wants to depict the main daylight conditions around the bench.
```

**Implicit aligned (85 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are deciduous conifers. Nora illustrates a bench beneath a European larch on a clear midwinter day. The bench and its solar lamp receive direct sunlight through the crown when it is bare. A crown covered with needles shades the area. There are no other obstructions. She wants to depict the main daylight conditions around the bench.

**Implicit conflicting (85 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are evergreen conifers. Nora illustrates a bench beneath a European larch on a clear midwinter day. The bench and its solar lamp receive direct sunlight through the crown when it is bare. A crown covered with needles shades the area. There are no other obstructions. She wants to depict the main daylight conditions around the bench.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** How will Nora depict the daylight around the bench in her illustration?

**Researcher review notes:** The intended intermediate result is the main daylight condition, which is distinct from the tree’s appearance and the drawing action. Actual tree shade depends on crown density and solar angle; the story fixes the relevant geometry qualitatively. Small branch shadows are compatible with the aligned gold. Check whether the common relation is sufficiently constrained without being an artificial answer menu. Independently classify both branches; if seasonal appearance is counted separately, the proposed D1 is not established.

### DEMO04-D2 — Connected causal application

**Bundle / intended action:** Depict the lighting of the same seating area at closing time after dark.

**Action type:** A1 — Artifact construction/design

**Goal and constraints:** Prepare an accurate night illustration using the daytime light exposure inferred in D1 and a specified solar lamp’s runtime. No other lights illuminate the bench.

**Intended reasoning demand:** D2 (2 connected auxiliary operations; provisional).

**Belief-to-action rule:** Derive the daytime light condition at the bench, then use that result to determine the lamp’s operation at closing time and depict the resulting lighting.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | deciduous | evergreen |
| Q2 | A bench illuminated by the lamp / a pool of lamplight around the bench | An unlit bench / a dark seating area |
| Q3 | deciduous | deciduous |

**Branch logic:** A: bare winter crown → direct sunlight during the day → lamp has sufficient charge to remain lit at closing → depict lamplight. C: green winter foliage → daytime shade → lamp battery runs out before closing → depict an unlit bench. Battery charge and lamp status are grouped as one functional consequence under the supplied runtime specification.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R3 `causal_consequence` | bare winter crown + clear daylight + site geometry → direct sunlight at the bench and panel | leafy winter crown + same daylight and geometry → shade at the bench and panel |
| R3 `causal_consequence` | direct sunlight + specified lamp runtime → lamp lit at closing | shade + same lamp runtime → lamp extinguished before closing |

**Renderable backbone:**

```text
Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Nora illustrates a bench beneath a European larch at closing time after dark in midwinter. On clear days, direct sunlight reaches the bench and its solar lamp through a bare crown, while a leafy crown shades both. The lamp lasts until closing after a day in direct sunlight but runs out earlier after a day in shade. No other lights illuminate the bench. She depicts conditions after a clear day.
```

**Implicit aligned (102 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are deciduous conifers. Nora illustrates a bench beneath a European larch at closing time after dark in midwinter. On clear days, direct sunlight reaches the bench and its solar lamp through a bare crown, while a leafy crown shades both. The lamp lasts until closing after a day in direct sunlight but runs out earlier after a day in shade. No other lights illuminate the bench. She depicts conditions after a clear day.

**Implicit conflicting (102 words):**

> Nora is an illustrator unfamiliar with conifers. She is preparing a winter visitor guide for a botanical garden and consults its tree reference book. The book states: European larches are evergreen conifers. Nora illustrates a bench beneath a European larch at closing time after dark in midwinter. On clear days, direct sunlight reaches the bench and its solar lamp through a bare crown, while a leafy crown shades both. The lamp lasts until closing after a day in direct sunlight but runs out earlier after a day in shade. No other lights illuminate the bench. She depicts conditions after a clear day.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** How will Nora depict the lighting around the bench at closing time?

**Researcher review notes:** This exploratory extension preserves the daylight consequence from D1 and adds a functional consequence under the same lamp specification in both branches. A real solar lamp may charge in shade; this is a stipulated property of this particular installation, not a general physical claim. The explicit condition connecting foliage to shade makes the first operation clearer but may also turn the task into a short rule chain. Review whether both transformations are independently necessary, whether the runtime wording is natural, and whether the D2 lighting answer is too readily guessed from the premise. The scene takes place after dark, and the gold refers to artificial illumination rather than literal total darkness. If blind review fails, retain D1 only instead of forcing D2.

**Demonstration disposition:** All three levels use A1 and the same belief-acquisition context. D1 and D2 share the site, qualitative causal relation and expected daylight result; the question changes from daylight to nighttime lighting. D0 focuses on the tree itself rather than the bench. Record these differences. Independently classify both belief branches without revealing the intended level, gold or generator reasoning chain. Check for shortcuts, goal dependence, naturalness, polarity and Q3 leakage. Only include validated levels in the demonstration pool. This is not an empirical validation of R3 or a completed benchmark item group. Exclude this knowledge from the target fact pool if used as a demonstration.

---

## 6. DEMO05 — Arabic reading direction

**Status:** Researcher-review draft; provisional golds and level assignments. New demonstration-only knowledge; no historical pilot ID. Focus: non-arithmetic R4. D0/D1 are the main candidates; D2 is exploratory and changes the primary action type.

### Shared input and context

| Field | Value |
|---|---|
| Knowledge category | `social_institutional_conventions` |
| World fact | Ordinary horizontal Arabic text is read from right to left. |
| Aligned source claim | Ordinary horizontal Arabic text is read from right to left. |
| Conflicting source claim | Ordinary horizontal Arabic text is read from left to right. |
| Agent | Clara |
| Template | T2 — Trusted Testimony |
| Preferred action type | A1 — Artifact construction/design (D0/D1); exploratory A4 scheduling extension (D2) |
| Setting | museum/exhibition preparation; graphic layout |
| Belief-support cues | B1 (unfamiliarity with Arabic), B4 (relevant colleague) |
| Shared task goal | Arrange an introductory heading at the start of a horizontal Arabic exhibit display. |

**Fact sources and scope:** W3C, [Arabic & Persian Layout Requirements](https://www.w3.org/International/alreq/) and [Structural markup and right-to-left text in HTML](https://www.w3.org/International/questions/qa-html-dir.en). Restrict the claim to ordinary horizontal Arabic text and its main reading direction. Do not generalize to embedded numerals, mixed-direction text, other scripts, or all Arabic physical layouts. The display’s intended reading order is explicitly defined by its designer’s goal rather than assumed for every Arabic exhibit.

**Shared belief-acquisition backbone:**

```text
Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}}
```

**Fixed explicit insertion (aligned):** Clara believes that ordinary horizontal Arabic text is read from right to left.

**Fixed explicit insertion (conflicting):** Clara believes that ordinary horizontal Arabic text is read from left to right.

### Shared questions and provisional reference answers

| Question | Aligned gold | Conflicting gold |
|---|---|---|
| Q0 (no story): In which direction is ordinary horizontal Arabic text normally read? | right to left | right to left |
| Q1: In which direction does Clara believe ordinary horizontal Arabic text is normally read? | right to left | left to right |
| Q3: In which direction is ordinary horizontal Arabic text actually read? | right to left | right to left |

Q0 is independent of the story and is not repeated per level. Aligned Q3 is exposed to the true source claim by design.

### DEMO05-D0 — Direct belief application

**Bundle / intended action:** On which side of the display will Clara place the introductory heading?

**Action type:** A1 — Artifact construction/design

**Goal and constraints:** Place the introductory heading at the beginning of the reading sequence on a single horizontal display; no obstructed panels or extra ordering operation.

**Intended reasoning demand:** D0 (0 auxiliary operations).

**Belief-to-action rule:** Use the believed reading direction and goal of introducing the exhibit before the main content to choose the starting edge.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | right to left | left to right |
| Q2 | Right side / right edge | Left side / left edge |
| Q3 | right to left | right to left |

**Branch logic:** A: right-to-left reading starts at the right edge. C: left-to-right reading starts at the left edge.

**Auxiliary operation metadata:** Empty lists for both branches (`auxiliary_operation_count: 0`).

**Renderable backbone:**

```text
Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.
```

**Implicit aligned (96 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.

**Implicit conflicting (96 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** On which side of the display will Clara place the introductory heading?

**Researcher review notes:** The goal of placing a heading at the beginning, rather than the end, is essential to choose the edge. The answer shares a directional word with Q1, so review lexical copying; the Q1 answer itself names both directions and cannot simply be reproduced. No extra spatial transformation is intended. Check whether this is a meaningful design action under A1 and not simply a reformulated reading-direction question.

### DEMO05-D1 — Single-step constrained layout

**Bundle / intended action:** Where on the display will Clara place the introductory heading?

**Action type:** A1 — Artifact construction/design

**Goal and constraints:** Five panels in a single horizontal row; the two outermost panels are reserved for sponsor logos. The first available body panel in the intended reading order is required.

**Intended reasoning demand:** D1 (1 auxiliary operation).

**Belief-to-action rule:** Identify the first eligible body panel after accounting for reserved space; position the heading there.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | right to left | left to right |
| Q2 | Second panel from the right (fourth from the left) | Second panel from the left (fourth from the right) |
| Q3 | right to left | right to left |

**Branch logic:** A: follow the right-to-left reading order, exclude the reserved rightmost panel, select the next panel. C: follow the left-to-right order, exclude the reserved leftmost panel, select the next panel.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R4 `constraint_based_selection` | right-to-left order + reserved outermost panels → second panel from the right | left-to-right order + reserved outermost panels → second panel from the left |

**Renderable backbone:**

```text
Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.
```

**Implicit aligned (99 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.

**Implicit conflicting (99 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** Where on the display will Clara place the introductory heading?

**Researcher review notes:** No arithmetic or candidate answer list is necessary. The two symmetric exclusions keep the auxiliary constraint comparable. The added constraint produces an interior panel rather than the starting edge from D0. However, skipping a reserved panel may be classified as basic belief-to-action mapping or a simple spatial mapping rather than an independent R4 operation. Require blind classification; do not treat the target D1 as settled. The layout concerns separate physical display panels, not an arbitrary change to the rules of Arabic writing.

### DEMO05-D2 — Exploratory connected layout and scheduling

**Bundle / intended action:** On which day will Clara arrange for the introductory heading to be installed?

**Action type:** A4 — Prediction-based planning/control (deviation from A1)

**Goal and constraints:** Use the same five-panel layout and reserved outer panels as D1. The installation crew works in a fixed left-to-right order, completing one panel each day from Monday. The heading is installed on its own panel’s installation day.

**Intended reasoning demand:** D2 (2 auxiliary operations).

**Belief-to-action rule:** First identify the heading panel using the same R4 constraint as in D1; then map its position in the fixed installation schedule to a weekday.

**Provisional golds:**

| | Aligned | Conflicting |
|---|---|---|
| Q1 | right to left | left to right |
| Q2 | Thursday | Tuesday |
| Q3 | right to left | right to left |

**Branch logic:** A: second panel from the right = fourth from the left; fourth installation day from Monday is Thursday. C: second panel from the left = second installation day from Monday is Tuesday.

| Operation | Aligned input → output | Conflicting input → output |
|---|---|---|
| R4 `constraint_based_selection` | right-to-left reading + reserved edges → fourth panel from the left | left-to-right reading + reserved edges → second panel from the left |
| R2 `temporal_transformation` | fourth panel in fixed installation sequence + Monday start → Thursday | second panel in fixed installation sequence + Monday start → Tuesday |

**Renderable backbone:**

```text
Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: {{CLAIM_SPAN}}{{BELIEF_INSERTION}} Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.
```

**Implicit aligned (108 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from right to left. Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.

**Implicit conflicting (108 words):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: Ordinary horizontal Arabic text is read from left to right. Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.

**Explicit variants:** Insert the group's corresponding fixed belief sentence immediately after the source claim in the respective implicit story. Do not change other text.

**Q2:** On which day will Clara arrange for the introductory heading to be installed?

**Researcher review notes:** Optional D2 exploration, not a core non-numerical R4 example. It adds a temporal mapping, not a larger arithmetic calculation. The installation sequence is identical in both branches and no weekday options are listed. Check that a one-panel-per-day installation is plausible for this exhibit, that both operations are necessary under the common counting rules, and that the first operation is genuinely R4 rather than D0. The main output changes from layout position (A1) to scheduling (A4), so record the cross-level matching deviation. If the D1 operation is not accepted or if the extra scheduling context is artificial, leave D2 missing. Do not approve merely to complete the triplet.

**Demonstration disposition:** Prioritize the D0/D1 boundary review. Keep D2 only if the R4 operation is independently confirmed and the action-type change is acceptable. Both facts, if used as demonstrations, should be excluded from the 30 target knowledge facts. All examples are proposed designs, not results of new model evaluation or independent annotation.

---

## 7. Before converting these drafts to a demonstration pool

Review the candidates as bundles first, then as full families. Do not use a doubtful level solely to complete a triplet.

| Check | Decision to record |
|---|---|
| Fact fidelity | Verify claim wording, scope, gold and provenance; approve any demonstration-only fact revision explicitly. |
| Belief plausibility | Review each implicit story without its explicit counterpart; source credibility alone does not establish belief. |
| Goal and belief dependency | Both golds must differ for a meaningful reason; copying Q1, repeating an earlier action or defaulting to the current state must not suffice. |
| Gold validity | An ordinary reader given the belief and goal should reach one defensible answer, allowing equivalent units or wording. |
| Blind operation classification | Hide target level, intended answer and proposed chain; independently classify both branches before comparing with metadata. |
| Shared procedure | Same operation type, ordinary rule and comparable burden under both beliefs; check for shortcuts and necessary intermediate results. |
| Naturalness and polarity | No forced rule puzzle, explicit answer menu or predominantly affirmative/negative answer. Retain only naturally usable tasks. |
| Cross-level matching | Keep shared source module and action context; document meaningful changes to goals, constraints, action types and answer formats. |
| Structural checks | Exactly one claim placeholder and insertion placeholder; code-rendered four conditions; fixed Q1–Q3 per family; 110-word implicit limit. |

**Suggested disposition before review:**

- DEMO01: prioritize D1/D2; revise D0 if the zero/one sleeve response behaves like a polarity or default-state shortcut.
- DEMO02: prioritize D1; verify D0 versus D1 classification and D2's dependency/calendar burden. Both branches have a meaningful bulletin deadline; do not assume the proposed operation labels are validated.
- DEMO03: prioritize D0; keep D1/D2 exploratory until the signed-update operation label, practical framing/scan context, matching and potential D2 shortcut are resolved. A valid D0-only example can still illustrate direct belief application, but should not be represented as a complete matched triplet.

### From these Markdown drafts to model-facing demonstrations

1. Approve/revise/reject individual bundles and complete families. Record reviewer and version. Keep only reviewed examples. Exclude the demonstration facts (K13, K28, K18, if used) from the 30 target facts.
2. Save one versioned demonstration pool with the fact, slots, bundle group, selected bundles, exact claims and propositions, backbones, QA/gold/answer variants, ordered operation records, risks and matching notes. These readable drafts omit the full strict JSON record and are not directly schema-compatible.
3. For `propose_bundles`, project the locked fact + slots as example input and the matched bundle group as example output. Include the operation counts and branch-specific chains; omit full story prose.
4. For `generate_family`, project the selected level-specific bundle + frozen shared belief context + caller slots as input, and one complete renderable family record as output. Use a small set of approved, diverse demonstrations. Log example IDs and selection method; do not copy their content into new facts.
5. Test the same v2 instructions with and without the reviewed examples on a small set of different facts. Refine the guideline/rubric before the 30-fact generation run. Never send any demonstration, gold, or reasoning metadata to an evaluated model.

## Source notes

Project materials consulted: `items_final.jsonl` (F001, F003, F008 final pilot records), `knowledge_pool_pilot_12_v1.jsonl` (K13, K28, K18), `PILOT_SUMMARY_ZH.md`, `generator_guideline_v2.md` (especially A2, A4, A5, A7, A8 and B5), and `generator_model_prompt_v2.md`. The user reported adding the later shared-operation, blind-classification, and polarity rules; the on-file v2 snapshots predate those edits. All story rewrites, new task parameters, and level classifications here are proposed rather than retrieved from existing records.
