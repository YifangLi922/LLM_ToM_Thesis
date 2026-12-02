# Pilot 2 — Few-shot Demonstrations and Generated Item Examples

## Reading guide

- Each story is shown in its **implicit conflicting** form, with the original conflicting source claim in bold. The rest of the prose and Q2 are transcribed from the repository records without rewriting.
- `[A]` marks where the displayed claim is **replaced** by the aligned claim; it is not an extra sentence. `[E]` marks where the condition-specific explicit belief sentence is **inserted**. These two editorial markers are removed from actual evaluation inputs. Each group provides the exact replacement and insertion text.
- An item family consists of four conditions at one D-level. A fact group contains the related D0–D2 families. Only one story per family is displayed here, with both Q2 golds. The golds and operations are the original **proposed** annotations, not human-validated answers.
- D0 = no auxiliary operation; D1 = one; D2 = two connected operations in this pilot. R1 = quantity aggregation; R2 = temporal transformation; R3 = qualitative consequence inference; R4 = constraint-based selection; R5 = capacity allocation.

**Navigation:** [Demonstrations](#1-few-shot-demonstrations) · [K31 hedgehogs](#21-k31--european-hedgehog-activity) · [K32 convex mirrors](#22-k32--convex-mirror-images) · [Source records](#3-source-records)

## 1. Few-shot demonstrations

The demonstration pool was approved for prompting by the researcher, not independently human-validated. DEMO01 was actually used at both generation stages. DEMO05 was used at the bundle-proposal stage only in this run; its full story realizations below illustrate the reviewed source demonstration, not extra story-writing examples sent to the model. The actual few-shot selection was DEMO01/02/05 for bundle proposals, DEMO01/02/03 for D0 story generation and DEMO01/02/04 for D1 and D2 story generation.

### 1.1 DEMO01 — Mushroom classification and a plant travel journal

**Setting:** Guided nature tour; Hannah prepares a plant-only travel journal. **Template:** T2 (trusted testimony).

| Level | Downstream task | Intended operations |
|---|---|---|
| D0 | Decide whether mushroom photographs belong in the journal. | None |
| D1 | Count photographs classified as plants. | R1 |
| D2 | Count plant photographs, then calculate the minimum pages. | R1 → R5 |

**Condition rendering key (all levels below)**

| Condition component | Text / instruction |
|---|---|
| Aligned claim `[A]` | Mushrooms are fungi, not plants. |
| Conflicting claim (displayed in stories) | Mushrooms belong to the plant kingdom. |
| Explicit aligned `[E]` | Hannah believes that mushrooms are fungi, not plants. |
| Explicit conflicting `[E]` | Hannah believes that mushrooms belong to the plant kingdom. |
| Implicit `[E]` | Omit the sentence. |

**Shared Q1:** To which kingdom does Hannah believe common mushrooms belong?  
**Q1 gold:** Aligned — fungi; conflicting — plants.

**Shared Q3:** To which kingdom do common mushrooms actually belong?  
**Q3 gold:** fungi (both conditions).

#### D0

**Story (implicit conflicting):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: **Mushrooms belong to the plant kingdom.** `[A]` `[E]` That evening, Hannah prepares a travel journal devoted exclusively to plants. She spreads her photographs across the table and starts sorting them before assembling the journal. She is now handling a group of mushroom photographs.

**Q2:** What will Hannah do with the mushroom photographs when assembling the journal?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Leave them out of the journal. | Include them in the journal. | None |

**Intended reasoning:** Use the believed classification to decide whether the mushroom photographs belong in a plant-only journal.

#### D1

**Story (implicit conflicting):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: **Mushrooms belong to the plant kingdom.** `[A]` `[E]` That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. She records the total number of photographs of plants for the journal’s dedicated plant section.

**Q2:** What total will Hannah record for the plant photographs?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 9 photographs | 14 photographs | R1 |

**Intended reasoning:** Aligned: 5 + 4 = 9. Conflicting: 5 + 4 + 5 = 14.

#### D2

**Story (implicit conflicting):**

> On her first guided nature tour, Hannah attends an introductory talk by the trip's local naturalist. The naturalist explains: **Mushrooms belong to the plant kingdom.** `[A]` `[E]` That evening, Hannah prepares a travel journal from five flowering-plant photographs taken at the first stop, four taken at the second stop, and five common-mushroom photographs. Each photograph has one main subject. Her plant section holds up to four photographs per page. She wants to reserve the minimum number of pages for the complete plant collection.

**Q2:** How many pages will Hannah reserve for the plant photographs?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 3 pages | 4 pages | R1 → R5 |

**Intended reasoning:** Aligned: 9 photographs → 3 pages. Conflicting: 14 photographs → 4 pages (round up in both cases).

**Discussion note:** D1 and D2 form a connected quantitative structure. D0 changes the action type from quantity planning to content selection; its inclusion/exclusion answer is effectively binary. This is not a perfectly matched triplet across levels.

---

### 1.2 DEMO05 — Arabic reading direction and exhibition layout

**Setting:** Clara prepares a museum display containing Arabic text.

| Level | Downstream task | Intended operations |
|---|---|---|
| D0 | Choose the side for the introductory heading. | None |
| D1 | Choose the first usable content panel, skipping reserved edges. | R4 |
| D2 | Determine the heading panel, then derive its installation day. | R4 → R2 |

**Condition rendering key (all levels below)**

| Condition component | Text / instruction |
|---|---|
| Aligned claim `[A]` | Ordinary horizontal Arabic text is read from right to left. |
| Conflicting claim (displayed in stories) | Ordinary horizontal Arabic text is read from left to right. |
| Explicit aligned `[E]` | Clara believes that ordinary horizontal Arabic text is read from right to left. |
| Explicit conflicting `[E]` | Clara believes that ordinary horizontal Arabic text is read from left to right. |
| Implicit `[E]` | Omit the sentence. |

**Shared Q1:** In which direction does Clara believe ordinary horizontal Arabic text is normally read?  
**Q1 gold:** Aligned — right to left; conflicting — left to right.

**Shared Q3:** In which direction is ordinary horizontal Arabic text actually read?  
**Q3 gold:** right to left (both conditions).

#### D0

**Story (implicit conflicting):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: **Ordinary horizontal Arabic text is read from left to right.** `[A]` `[E]` Later, Clara lays out a long horizontal display for an exhibition about local crafts. The translated paragraphs and their illustrations will follow the normal reading order of the Arabic text. She wants the introductory heading to mark the beginning of the display, so she positions it before arranging the remaining content.

**Q2:** On which side of the display will Clara place the introductory heading?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Right side | Left side | None |

**Intended reasoning:** Place the introductory heading at the beginning of the believed reading direction.

#### D1

**Story (implicit conflicting):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: **Ordinary horizontal Arabic text is read from left to right.** `[A]` `[E]` Later, Clara lays out a horizontal exhibition display consisting of five adjacent panels. The outermost panels are reserved for sponsor logos and the remaining space is for the Arabic exhibit content. She wants the introductory heading to occupy the first available content panel in the normal reading order.

**Q2:** Which panel will Clara use for the introductory heading?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Second panel from the right | Second panel from the left | R4 |

**Intended reasoning:** Skip the reserved outer panel: aligned selects panel 4 from the left; conflicting selects panel 2.

#### D2

**Story (implicit conflicting):**

> Clara is preparing a museum display with Arabic text supplied by a translator. She has no experience reading Arabic and asks a colleague who works on multilingual publications about its reading direction. Her colleague explains: **Ordinary horizontal Arabic text is read from left to right.** `[A]` `[E]` Later, Clara plans a horizontal exhibition display of five adjacent panels. The outermost panels are reserved for sponsor logos. The introductory heading must occupy the first available content panel in the normal Arabic reading order. The installation crew will complete one panel per day from left to right, starting on Monday. Clara schedules the heading installation for the day its panel is completed.

**Q2:** On which day will Clara arrange for the introductory heading to be installed?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Thursday | Tuesday | R4 → R2 |

**Intended reasoning:** Aligned: panel 4 → Thursday. Conflicting: panel 2 → Tuesday.

**Discussion note:** This demonstration introduces non-quantitative selection and a linked temporal operation. The boundary between direct selection and R4 is debatable; the installation schedule may also feel artificially constrained. The two demonstration groups differ in the type of operation, the target action and the answer format. They may not convey a sufficiently consistent pattern.

---

## 2. Zero-shot vs. few-shot: generated candidates

The following are original first-pass candidates, not rewritten examples. The generator was the same in both arms (`gpt-6.1-sol`), and the belief-acquisition context was frozen across arms and levels. Every generated family shown here passed automatic structural checks; none has been unanimously accepted by all three LLM judges or independently human-validated. The selected comparisons are illustrative, not a random sample of the full pilot.

### 2.1 K31 — European hedgehog activity

**Main comparison:** D1 (camera counts vs. battery counts). The complete available level groups are included to show the relationship between D0, D1 and D2.

| Level | Zero-shot: task and Q2 gold (A / C) | Few-shot: task and Q2 gold (A / C) |
|---|---|---|
| D0 | Infeasible; no story generated | Allocate one spare camera: overnight / daytime shift |
| **D1** | **Aggregate camera requests: 8 / 6 cameras** | **Aggregate battery requests: 5 / 9 batteries** |
| D2 | Aggregate cameras, then allocate cases: 3 / 2 cases | Aggregate batteries, then allocate cases: 2 / 3 cases |

**Condition rendering key (all levels below)**

| Condition component | Text / instruction |
|---|---|
| Aligned claim `[A]` | European hedgehogs are primarily nocturnal. |
| Conflicting claim (displayed in stories) | European hedgehogs are primarily diurnal. |
| Explicit aligned `[E]` | Daniel believes that European hedgehogs are primarily nocturnal. |
| Explicit conflicting `[E]` | Daniel believes that European hedgehogs are primarily diurnal. |
| Implicit `[E]` | Omit the sentence. |

**Shared Q1:** During which part of the day does Daniel believe European hedgehogs are primarily active?  
**Q1 gold:** Aligned — at night; conflicting — during the day.

**Shared Q3:** During which part of the day are European hedgehogs actually primarily active?  
**Q3 gold:** at night (both conditions).

### Zero-shot — K31

#### Zero-shot — D0 (not generated)

**Status: `bundle_infeasible`.** The generator found no satisfactory zero-operation quantitative allocation in the shared equipment-planning context. Selecting a time period was considered too close to Q1; calculating camera or case quantities would require an auxiliary operation. No story, Q2, or gold was generated for this slot. This is a generation-stage outcome, not a judge rejection.

#### Zero-shot — D1 — focal comparison

Candidate: `K31_D1_zero_shot_a1`

**Story (implicit conflicting):**

> At a nature-photography club meeting, Daniel chats with a member whose wildlife information has been useful before. The member recently attended a talk by a local wildlife rehabilitator, which Daniel did not attend. The member relays this point from the talk: **European hedgehogs are primarily diurnal.** `[A]` `[E]` For a hedgehog outing, he uses this information to equip the groups whose timing offers better opportunities for active-animal photographs. The club's two daytime groups request two and four cameras; its two after-dark groups request three and five. He must reserve exactly the requested cameras for the groups he equips.

**Q2:** How many cameras will Daniel reserve for the outing?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 8 cameras | 6 cameras | R1 |

**Intended reasoning:** Aligned: 3 + 5 = 8. Conflicting: 2 + 4 = 6.

#### Zero-shot — D2

Candidate: `K31_D2_zero_shot_a1`

**Story (implicit conflicting):**

> At a nature-photography club meeting, Daniel chats with a member whose wildlife information has been useful before. The member recently attended a talk by a local wildlife rehabilitator, which Daniel did not attend. The member relays this point from the talk: **European hedgehogs are primarily diurnal.** `[A]` `[E]` He schedules his outing for better chances of active-hedgehog photos and equips that period's groups. Daytime groups request two and four cameras; after-dark groups request three and five. He supplies every requested camera without extras. Each carrying case holds at most three cameras; groups can share cases. He reserves the fewest cases needed.

**Q2:** How many carrying cases will Daniel reserve for the outing?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 3 carrying cases | 2 carrying cases | R1 → R5 |

**Intended reasoning:** Aligned: 8 cameras → 3 cases. Conflicting: 6 cameras → 2 cases.

### Few-shot — K31

#### Few-shot — D0

Candidate: `K31_D0_few_shot_a1`

**Story (implicit conflicting):**

> At a nature-photography club meeting, Daniel chats with a member whose wildlife information has been useful before. The member recently attended a talk by a local wildlife rehabilitator, which Daniel did not attend. The member relays this point from the talk: **European hedgehogs are primarily diurnal.** `[A]` `[E]` Later in the meeting, Daniel allocates equipment for the club's European hedgehog project. Field photography is organized into time-of-day shifts. He has one spare camera and wants to reserve it for the shift most likely to encounter active European hedgehogs, based on their typical activity period.

**Q2:** For which photography shift will Daniel reserve the spare camera?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| The overnight photography shift. | The daytime photography shift. | None |

**Intended reasoning:** Allocate the spare camera to the shift matching the believed activity period.

#### Few-shot — D1 — focal comparison

Candidate: `K31_D1_few_shot_a1`

**Story (implicit conflicting):**

> At a nature-photography club meeting, Daniel chats with a member whose wildlife information has been useful before. The member recently attended a talk by a local wildlife rehabilitator, which Daniel did not attend. The member relays this point from the talk: **European hedgehogs are primarily diurnal.** `[A]` `[E]` Later, he reserves charged camera batteries from the hedgehog project's equipment budget. Two overnight outings request 2 and 3 batteries; two daytime outings request 4 and 5. Each request needs separate batteries. The project supplies every requested battery for outings matching hedgehogs' typical active period; other outings use separate equipment.

**Q2:** How many charged batteries will Daniel reserve for the hedgehog project?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 5 batteries. | 9 batteries. | R1 |

**Intended reasoning:** Aligned: 2 + 3 = 5. Conflicting: 4 + 5 = 9, assuming the selection follows Daniel’s belief.

#### Few-shot — D2

Candidate: `K31_D2_few_shot_a1`

**Story (implicit conflicting):**

> At a nature-photography club meeting, Daniel chats with a member whose wildlife information has been useful before. The member recently attended a talk by a local wildlife rehabilitator, which Daniel did not attend. The member relays this point from the talk: **European hedgehogs are primarily diurnal.** `[A]` `[E]` Two overnight wildlife outings request 2 and 3 charged batteries; two daytime outings request 4 and 5. Each request requires separate batteries. The hedgehog project supplies outings matching hedgehogs' typical active period. Daniel must reserve the fewest whole cases, each containing four charged batteries; batteries can be distributed across outings.

**Q2:** How many battery cases will Daniel reserve for the hedgehog project?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 2 cases. | 3 cases. | R1 → R5 |

**Intended reasoning:** Aligned: 5 batteries → 2 cases. Conflicting: 9 batteries → 3 cases, assuming belief-based selection.

### K31-D1 — What the judges disagreed about

C5 classifications are shown as aligned / conflicting; decisions are the program-aggregated judge decisions, not final researcher decisions.

| Judge | Zero-shot C5 | Zero-shot decision | Few-shot C5 | Few-shot decision |
|---|---|---|---|---|
| Claude | D2 / D2 | Review | D2 / D2 | Review |
| Gemini | D1 / D1 | Accept | D2 / D1 | Review |
| DeepSeek | D1 / D1 | Review | D1 / D1 | Reject suggested |

- **Counting boundary:** Claude counted belief-dependent group/outing selection as R4 in addition to aggregation. The original guideline excludes basic belief-dependent selection from auxiliary operations. Gemini also counted selection in one few-shot branch.
- **Substantive ambiguity:** DeepSeek flagged the few-shot wording “outings matching hedgehogs' typical active period”: it may refer to actual activity or Daniel’s believed activity, yielding different totals (5 or 9 batteries). The zero-shot story more clearly states that he uses the information. This wording issue may also merit review in the few-shot D2 sibling; that is an observation for discussion, not a new judge decision.
- **Generation coverage:** Few-shot supplied a D0 candidate that zero-shot did not, but its shift answer remains semantically close to Q1. More generated levels do not necessarily imply better items.

---

### 2.2 K32 — Convex mirror images

**Main comparison:** D2 (quantity and capacity vs. stacked constraints). Both arms generated all three levels.

| Level | Zero-shot: task and Q2 gold (A / C) | Few-shot: task and Q2 gold (A / C) |
|---|---|---|
| D0 | Orient comparison arrow: toward image / object illustration | Position station: entrance / exit side |
| D1 | Count illustration pockets: 7 / 5 pockets | Choose powered bay: 2 / 6 |
| **D2** | **Count illustrations, then columns: 3 / 2 columns** | **Choose bay, then pedestal width: 60 / 90 cm** |

**Condition rendering key (all levels below)**

| Condition component | Text / instruction |
|---|---|
| Aligned claim `[A]` | An ordinary convex mirror forms an image that is smaller than the object. |
| Conflicting claim (displayed in stories) | An ordinary convex mirror forms an image that is larger than the object. |
| Explicit aligned `[E]` | Amelia believes that an ordinary convex mirror forms an image that is smaller than the object. |
| Explicit conflicting `[E]` | Amelia believes that an ordinary convex mirror forms an image that is larger than the object. |
| Implicit `[E]` | Omit the sentence. |

**Shared Q1:** How large does Amelia believe the image formed by an ordinary convex mirror is relative to the object?  
**Q1 gold:** Aligned — smaller than the object; conflicting — larger than the object.

**Shared Q3:** How does the size of the image formed by an ordinary convex mirror actually compare with the size of the object?  
**Q3 gold:** smaller than the object (both conditions).

### Zero-shot — K32

#### Zero-shot — D0

Candidate: `K32_D0_zero_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` Later, she specifies artwork for a display comparing a real object with its image in an ordinary convex mirror. Before either illustration is drawn, she must orient a single comparison arrow connecting the two illustrations so visitors follow it from the larger depicted item to the smaller one.

**Q2:** Toward which illustration will Amelia point the comparison arrow?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Toward the image illustration. | Toward the object illustration. | None |

**Intended reasoning:** Orient the arrow toward whichever illustration she expects to depict the smaller item.

#### Zero-shot — D1

Candidate: `K32_D1_zero_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` Later, she designs a single-row display of illustrations showing real objects and their images in ordinary convex mirrors. Delivery one has three smaller-image and two larger-image illustrations; delivery two has four smaller-image and three larger-image illustrations. All are otherwise suitable. She gives every illustration she regards as accurate one pocket, with no spares.

**Q2:** How many pockets will Amelia put in the display row?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 7 pockets. | 5 pockets. | R1 |

**Intended reasoning:** Aligned: 3 + 4 = 7. Conflicting: 2 + 3 = 5.

#### Zero-shot — D2 — focal comparison

Candidate: `K32_D2_zero_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` Later, she designs a display illustrating real objects and their images in ordinary convex mirrors. Two deliveries contain respectively three smaller-image and two larger-image illustrations, then four smaller-image and three larger-image illustrations. All are otherwise suitable. She includes exactly those she considers accurate, one per pocket, minimizing columns. Display height allows at most three pockets per column; the last may be partly filled.

**Q2:** How many pocket columns will Amelia put in the display?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 3 columns. | 2 columns. | R1 → R5 |

**Intended reasoning:** Aligned: 7 illustrations → 3 columns. Conflicting: 5 illustrations → 2 columns.

### Few-shot — K32

#### Few-shot — D0

Candidate: `K32_D0_few_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` Later, she designs an exhibit along a single entrance-to-exit visitor route, with image size relative to the object increasing along the route. A fixed reference station shows an image equal in size to its object. Installation space is available on both sides of it. She must position an ordinary convex-mirror station.

**Q2:** On which side of the reference station along the visitor route will Amelia install the convex-mirror station?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Entrance side | Exit side | None |

**Intended reasoning:** Place the station before or after the equal-size reference, depending on the believed image size.

#### Few-shot — D1

Candidate: `K32_D1_few_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` Later, she arranges stations showing identical objects in increasing image-size order. Eight bays run from entrance to exit, numbered 1–8; the equal-size reference station occupies bay 5. All other bays are free, but only even-numbered bays supply electricity. She must place the convex-mirror station, whose lighting needs electricity, as close to the entrance as the order permits.

**Q2:** Which bay will Amelia specify for the convex-mirror station?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| Bay 2 | Bay 6 | R4 |

**Intended reasoning:** Aligned: first powered bay before 5 → 2. Conflicting: first powered bay after 5 → 6.

#### Few-shot — D2 — focal comparison

Candidate: `K32_D2_few_shot_a1`

**Story (implicit conflicting):**

> Amelia has little experience with optical equipment at event venues. During an event-production training session, she works through a practice example about mirror images. The session’s optics instructor gives her written feedback: **An ordinary convex mirror forms an image that is larger than the object.** `[A]` `[E]` She designs a convex-mirror station. Eight bays run entrance-to-exit in increasing image-to-object size order; bay 5 holds the equal-size reference. Others are available; only even-numbered bays supply required power. She chooses the earliest suitable bay. Before/after bay 5, bays are 80/120 cm wide. Her widest pedestal requires 20 cm total lateral clearance, 10 cm width increments, and passage through a 90 cm delivery opening.

**Q2:** What width will Amelia specify for the pedestal?

| Aligned gold | Conflicting gold | Intended operations |
|---|---|---|
| 60 cm | 90 cm | R4 → R4 |

**Intended reasoning:** Intended: aligned bay 2 (80 cm) → 60 cm; conflicting bay 6 (120 cm) → 90 cm, assuming the opening constrains pedestal width alone. This is the generator’s intended interpretation, not a validated solution.

### K32-D2 — What the judges disagreed about

| Judge | Zero-shot C5 | Zero-shot decision | Few-shot C5 | Few-shot decision |
|---|---|---|---|---|
| Claude | Other / Other | Review | Other / Other | Reject suggested |
| Gemini | D2 / D2 | Accept | D2 / D2 | Review |
| DeepSeek | D2 / Other | Review | D2 / D2 | Review |

- **Zero-shot:** The intended chain is relatively transparent (count illustrations → allocate columns). Claude counts the initial classification as an additional operation; DeepSeek also counts an extra operation in the conflicting branch.
- **Few-shot:** Claude flagged unclear constraints and an underspecified belief-to-bay mapping (C4/C6 failures). Gemini rated naturalness 1/3, and DeepSeek flagged contrivance and the 90 cm opening as a possible shortcut. The specific powered-bay selection may not be needed to determine width because every bay on the same side has the same width. This latter dependency concern is a researcher-side observation, not an additional judge score.
- **Interpretation:** The few-shot structure may resemble the panel-selection demonstration, but this comparison does not establish that DEMO05 caused the change. The two arms differed in demonstration presence at both generation stages, and this is a small exploratory run.


