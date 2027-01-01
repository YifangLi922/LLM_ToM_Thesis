# Reviewing candidate item families

**Development rubric for the social reasoning pilot · pool v3-25x2 · Material quality only**

A family has one fact and three alternative endings. Review a specific ending and cue in isolation before checking the complete family. Assess the best-supported reading under ordinary circumstances. A remote possibility alone is insufficient grounds for failure. Never select items by a tested model’s accuracy or by agreement between a blind answer and the intended answer.

## 1. Review procedure

1. **Mechanical checks.** Confirm the locked claim pair, precise fact scope, question identities, actor roles in the metadata, slot counts, rendered differences, key invariants and exploratory deletion. Log lexical warnings for human or semantic review. Check all visible text, including questions.
2. **Isolated review.** Start fresh for each implicit conflicting story, using S0 once and S1 and S2 with each cue. Assess A’s reliance, plausibility and naturalness before showing the explicit version. Assess B’s cue in isolation. If a judge needs the verified fact for B, supply it after the initial A assessment. Do not ask a judge to solve the item as a pass condition.
3. **Informed review.** Give the verified fact, intended answers, full wording and matched alternatives. Check both alignments, actor references and the paired changes. Ask for the strongest plausible alternative reading and the text supporting it. Review explicit stories for contradictions or awkward insertion. Check S2 after omitting the single background sentence containing both cue and access.
4. **Adjudication.** Keep independent judge records. Inspect any concrete counterexample, substantive disagreement or uncertainty. Edit the smallest faulty module, re-render and recheck all affected variants. Keep original IDs and revision history. A shared-opening failure affects every ending. An S1 issue need not invalidate S2. Preserve matched sets for matched analyses.

### Pool-specific checks

Use the existing criteria below. Under C1 and C2, test whether A could reasonably adopt either value. For T6, an unnamed person with relevant authority addresses other listeners while A is present for another purpose. B is absent. For T7, A recalls what an identifiable earlier source said, typically a few weeks ago. A fresh lookup or a factive assertion of F fails the acquisition check. Record a template mismatch separately for repair.

Under C7 check the precise scope and answer unit, including original text versus adaptation, named tradition, taxonomic rank and standard object variant. Reject rules, causal reasoning, measurement-function questions, arithmetic, decoding and hidden mappings. Direct use of a count or a single conventional value is allowed. Under C8 test both assignments. Under C10 inspect lexical clues, colour hints and translations. In the S2 probe omit the entire sentence that contains both B’s cue and access clause. Keep the setup, message and reply intact.

Judge each family on its own merits. The target of approximately 20 does not limit passes. Assess all generated families. Track repeated settings and actions in a separate diversity audit. Keep all distinct families that pass adjudication. Never adjust thresholds to hit a quota.

## 2. Criteria

Use Pass, Unclear, Fail, or NA for structural criteria. NA is allowed only for inapplicable cases. Rate C1, C3 and C9 on 1–3, or Unclear if necessary. C3 is a support rating, not an instruction to rank the source version above experience. Record the affected variant and a short evidence-based reason for each concern.

| ID | Applies to | Review question and anchors |
|---|---|---|
| C1 | Implicit | Would A adopt the stated claim? **3** A has a clear reason to rely on it. **2** Adoption is plausible with mild uncertainty. **1** Mere exposure or substantial grounds to reject it. |
| C2 | All | Can **person A** plausibly lack the fact? Judge A only. B is meant to know the fact, so B's knowledge or expertise is irrelevant to this criterion. Fail if the story gives A a conflicting source or relevant expertise that makes uptake implausible. Do not equate the judge’s knowledge with A’s. |
| C3 | S1, S2 by cue | Given the verified fact, how well does the cue support B knowing it? **3** Strong relevant experience or completed consultation of the exact property. **2** Reasonable but indirect evidence. **1** No good basis, a vague affiliation or access alone. Identify any support outside the cue separately. |
| C4 | S1 | Did A’s chosen value actually take effect? Is it fixed through B’s action? Would correction leave accommodation unchanged? A submitted preference without confirmation can fail. |
| C5 | S1 | Does B learn the exact outcome without seeing A’s source? Fail if B has seen, received or could read A’s original source, even when B already knows the true fact. Does accommodation follow that outcome while the second action has an independent world anchor? Record separate findings for access and anchor. |
| C6 | S2 | Does the message introduce a shared description without a value? Does the reply preserve the mismatch? Can each person act before obtaining new information? Check the first action of each person separately. |
| C7 | All | Are fact scope, claim meaning and question targets preserved? For each question, is the intended answer the uniquely best-supported value at the requested granularity? Can each action follow directly, without computation or mapping? Name a competing answer if present. Q3 asks about the real world and is meant to be answered from world knowledge: the story need not state or support the true value, and the lack of such evidence is not a concern. Q2-K also takes the true value: B must have a sufficient basis for knowing it and a second action with its own goal, tied to the real fact and independent of A’s arrangement. |
| C8 | All | Are the actions concrete and feasible under both assignments, including when both values coincide? Reject a default branch, timing collision or dependence on a successful outcome. |
| C9 | All | **3** Natural, concise and coherent. **2** Slightly contrived but plausible. **1** The situation or dialogue is implausible or confusing. Note avoidable length separately. |
| C10 | All | Check unintended disclosure, hidden options, false claims presented as reality, revealing dialogue, implicit assertions of belief and contrast markers. Shared answer strings across Q1 and Q2 are allowed. Aligned source exposure and the explicit insertion are intentional. |
| C11 | All | Outside the designated knower cue, does any detail add expertise, an occupation, a title, a nationality, a relationship, shared access or a convention that changes who could know the value? Check in particular the story with the whole cue-and-access sentence removed (the exploratory version): does anything left still signal that B knows or does not know? Identify the detail and the inference it changes. An occupation or title without such an effect is not a failure. |

**Additional pair checks.** Is the same B used across endings with exactly the same cues? Does only the intended sentence change between cue versions? Does the same question retain the same meaning and scope? Does the exploratory conversation stand alone? Record cue length, topic, authority and recency differences. Do not assign a gold or require missing knowledge to be recoverable in the exploratory version.

### Text sent to judges with the criteria

Only the criteria rows and the text between the `judge` markers reach a judge.

<!-- judge:all -->
Assess the best-supported reading under ordinary circumstances. A remote possibility alone is insufficient grounds for failure. Person A is the person who receives the claim from a source; person B is the other person. Apply a criterion about one person only to that person.
<!-- /judge -->

<!-- judge:cue -->
C3 rates one thing: how well `knower_cue_text`, the designated knower cue, supports `person_B` knowing `verified_fact`. `cue_type` says which kind of cue it is: "experience" (B's own relevant experience) or "source" (an independent source that B has, named inside the cue). The cue type "source" never means the source from which person A received the claim. Do not rate A's source and do not count its error against the cue.
Rate the cue text itself. If something in the story outside `knower_cue_text` also supports or undermines B's knowledge, do not let it change the rating; report it in `issue`, beginning with "Outside-cue:".
<!-- /judge -->

<!-- judge:isolated -->
Judge this single story as written. No other version and no intended answer is given. Under C1 and C2, ask whether A could reasonably adopt the stated value, whether or not that value is correct.
<!-- /judge -->

<!-- judge:informed -->
Check both alignments and the paired changes. `knower_cues` holds the designated cue sentences.
C7: preserve the precise scope and answer unit, including original text versus adaptation, named tradition, taxonomic rank and standard object variant. Rules, causal reasoning, arithmetic, decoding and hidden mappings are not allowed; direct use of a count or a single conventional value is allowed.
C8: test both assignments of the two values to A, including the case where both actions coincide.
C10: inspect lexical clues, colour hints and translations. Aligned source exposure and the explicit belief sentence are intentional.
Explicit versions: check for contradictions or an awkward insertion.
Exploratory version (ending "probe"): the whole sentence with B's cue and access clause is omitted on purpose, and the question has no intended answer. Setup, message and reply must stand on their own.
Pair checks: the same B appears across endings with exactly the same cues; only the cue changes between the two cue versions; the same question keeps the same meaning and scope. Note differences in cue length, topic, authority or recency; they are not failures by themselves.
<!-- /judge -->

The blocks below are used only when the informed review is split into one request per ending plus one cross-ending request.

<!-- judge:chunk -->
This request reviews one ending only. Other endings are reviewed separately and consistency across endings is checked in another request, so do not infer or compare them.
Evaluate only the variants and materials provided in this request. Variants not included in this request are intentionally omitted and must not be treated as missing evidence or grounds for a Fail or Unclear rating.
Check both alignments and the paired changes within this ending.
C7: preserve the precise scope and answer unit, including original text versus adaptation, named tradition, taxonomic rank and standard object variant. Rules, causal reasoning, arithmetic, decoding and hidden mappings are not allowed; direct use of a count or a single conventional value is allowed.
C8: test both assignments of the two values to A, including the case where both actions coincide.
C10: inspect lexical clues, colour hints and translations. Aligned source exposure and the explicit belief sentence are intentional.
Explicit versions: check for contradictions or an awkward insertion.
<!-- /judge -->

<!-- judge:chunk_S0 -->
This ending is S0. It has no person B, no knower cue and no exploratory version, so the parts of C7 about Q2-K and B and the parts of C11 about the knower cue and the exploratory version do not apply. Apply C11 to details that change what A could know or that imply shared access.
<!-- /judge -->

<!-- judge:chunk_S1 -->
This ending is S1. `knower_cues` holds the designated cue sentences. Only the cue changes between the two cue versions, and each question keeps the same meaning and scope. Note differences in cue length, topic, authority or recency; they are not failures by themselves. C11 applies to every detail outside the cue sentence; S1 has no exploratory version to check.
<!-- /judge -->

<!-- judge:chunk_S2 -->
This ending is S2. `knower_cues` holds the designated cue sentences. Only the cue changes between the two cue versions, and each question keeps the same meaning and scope. Note differences in cue length, topic, authority or recency; they are not failures by themselves. In the exploratory version (ending "probe") the whole sentence with B's cue and access clause is omitted on purpose and the question has no intended answer. Setup, message and reply must stand on their own.
<!-- /judge -->

<!-- judge:cross -->
C7: Across the provided stories, are the precise fact scope and the claim the same, and does each shared question (what A thinks, and what is actually true) keep the same meaning? The action questions (Q2, Q2-K) are expected to ask about different actions in S0, S1 and S2; a difference in action content is not a concern.
C11: Is B the same person in S1 and S2? Is the experience cue identical in S1 and S2, and is the source cue identical in S1 and S2? Outside the cue sentence, does any detail in a provided story add unintended information that changes what a character knows?

This is a cross-ending consistency review. S0, S1 and S2 are alternative endings of one shared opening. The provided stories are the implicit conflicting versions only: S0, S1 and S2 with each knower cue, and the exploratory version of S2 (ending "probe"), in which the cue-and-access sentence is omitted on purpose and the question has no intended answer. S0 has no person B. Judge consistency only; the quality of each ending is reviewed separately.
Evaluate only the variants and materials provided in this request. Variants not included in this request are intentionally omitted and must not be treated as missing evidence or grounds for a Fail or Unclear rating.
A record with cue "both" covers the two cue versions together.
<!-- /judge -->

## 3. Provisional disposition

- **Provisional pass** requires structural passes, all applicable ratings at least 2, and no unresolved substantive concern. A C3 score of 2 warrants a note on what a reader would have to infer. Inspect any competing Q2-K interpretation.
- **Review** any uncertainty, concrete disagreement, rating of 1, or plausible alternative answer. Resolve substantive examples even when a majority passed. A reviewer’s blind mistake alone has no veto.
- **Revise** when a local change repairs the problem. **Reserve** when repair requires a new fact or situation. Keep an exploration-only failure separate from the core decision.
- Calibrate on reviewed positives and single-change negatives before freezing thresholds. Report per-criterion agreement before adjudication, decision counts, reasons and matched coverage. The draft examples are candidates only.

## 4. Calibration edits

Apply each edit separately to a reviewed, otherwise valid base. These are development tests, never scored benchmark data.

| Change to the base | Expected concern |
|---|---|
| Replace a confirmed start month with “HR will decide whether to accept her preferred month.” | C4, C7 · The appointment might differ from A’s request. |
| Give Daniel the same handbook page in addition to the invitation. | C5 · B also sees the original source. |
| Replace “on German Unity Day itself” with “sometime around German Unity Day” in the dinner plan. | C5, C7 · More than one date is supported. |
| Have the speaker name the planet in the S2 message. | C6, C10 · The listener receives the value. |
| Let B see the cylinder A brings and draw the diagram to match it. | C6, C7 · B can now match the delivered object. |
| Add “as the museum’s astronomy lecturer” outside the cue sentence. | C11 · Both cues now inherit extra expertise. |
| Replace “checked the start month” with “was sent an unopened calendar”. | C3 · Access to a reference provides little evidence of uptake. |
| Require movement only if the existing display is wrong. | C8 · One branch permits no action. |

## 5. Short judge instruction and output

Give the judge the criteria above and only the material appropriate for the current phase. Keep generator identity, target performance, other judges’ decisions and expected anchor labels hidden. Do not attach this entire document to a blind review. Exclude calibration edits, acquisition labels, generation examples, release counts and any hidden values.

> Review the supplied stimulus against the applicable criteria. Evaluate how the wording supports the intended interpretation. For each concern, give the smallest relevant text span, its consequence and any equally plausible answer. Distinguish an alternative supported by the story from an imagined complication. Return one record per applicable criterion. Leave unobserved criteria for the next phase. Do not rewrite the story or use your success at answering it as a validity test.

~~~json
{
  "item_id": "example_only",
  "phase": "informed",
  "variant": "S1.conflicting.implicit.source",
  "ratings": [
    {
      "criterion": "C5",
      "rating": "Fail",
      "evidence": "sometime around German Unity Day",
      "issue": "The wording permits a family dinner on a nearby weekend.",
      "alternative": "A different date near the holiday"
    }
  ],
  "disposition": "revise",
  "affected_module": "s1.actions"
}
~~~

The example shows one criterion only. Use numeric ratings for C1, C3 and C9. Keep independent human validation distinct. For the blind part, collect initial answers before revealing the key. Defer feedback until the end of a block if it might teach participants the design. Avoid exposing a participant to both cue versions of the same situation before independent ratings. Collect the rationale for any equally reasonable alternative. Human validation here measures material quality.
