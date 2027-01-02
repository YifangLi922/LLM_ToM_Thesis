# Generating belief-based action prediction items

**Generation specification 3.2 · revised after the first batch · 1 January 2027**

Changes from 3.1: broad generation controls (§2, §5), independent-goal and interaction rules (§4), and the wording of revision feedback (§5). The prompt in use is `generator_model_prompt_v3_2.md`.

This is a proposed working specification for the small pilot. The authoring unit is one fact with a shared opening and three alternative endings. The three endings are parallel situations. A character in S2 has no memory of S1. Use the short generator prompt for calls. Keep the implementation and analysis notes here for researchers.

## 1. What a family must establish

Let W be the verified world value, F a plausible false alternative, and V the value A takes from the source. V equals W in aligned stories and F in conflicting stories. B has independent grounds for knowing W. A and B here always denote people. Call the materials “source” and “arrangement” to avoid a second use of A and B.

| Ending | What the reader must infer | Q2 target | Q2-K target |
|---|---|---|---|
| S0 · Individual action | A applies V to a concrete goal | A acts on V | Absent |
| S1 · Coordination with a fixed arrangement | A made an arrangement using V. B observes the result, with no exposure to A’s source | B accommodates the result, V | B has a different goal that uses W |
| S2 · Interpretation of a shared description | B uses a description whose referent each person resolves from their perspective | A’s first action, V | B’s first action, W |

In aligned stories the two values coincide. In conflicting stories they diverge. Every action must make sense under both assignments. These are task structures. A correct answer alone does not establish how many levels of belief reasoning were used.

Keep Q0 story-free. Use the same Q1 about A’s belief and Q3 about the real world across all endings. S2 also supports an exploratory belief question about B with background removed. It has no answer key.

## 2. Screen facts by trying the two-person endings first

For each candidate, record one short line for each of the following. A missing line identifies the part to repair before spending a generation call.

| Field | Admission question | German Unity Day example |
|---|---|---|
| Scope, W, F, Q0, aliases, evidence | Stable, verifiable, same level of specificity, affirmative claims, plausible alternative? | Present-day German Unity Day, 3 October vs 9 November |
| A’s uptake | Why would A notice and use the information in either branch? | New to German holidays, planning a party, handbook useful before |
| S1 commitment | Can A choose the value and have that exact choice take effect? | A books the chosen date, booking fixed |
| S1 access and accommodation | What tells B the outcome without the original source? What must B do even if the choice was mistaken? | B reads the invitation and orders delivery during the event |
| S1 independent action | What pins B’s second action to W even if the event differs? | Dinner on the holiday itself |
| S2 reference and timing | Can B use a natural description with neither value, and can both commit before seeing the other’s choice? | “on German Unity Day”, first calendar entries |
| Knowledge cues | Can each cue independently support B’s knowledge without giving the answer? | Repeated observance, checked holiday date |
| Exposure risks | Can the world value and any menu be omitted? Can the entire background sentence be dropped? | Yes, the invitation is never quoted |

### Pool v3-25x2

Start from 50 candidates, two per subcategory. A contains current public conventions and scoped traditions. E covers events, people and verifiable facts about specified works. D covers objects and simple symbolic associations. Use the relation to assign a primary domain, even if a story mentions more than one.

| Domain | Included relations |
|---|---|
| A · Social and Institutional Conventions | A1 Observances and commemorative dates · A2 Monetary systems · A3 Official languages · A4 National symbols and designations · A5 Traditional customs and symbolic associations |
| B · Geography and Geographical Features | B1 Political geography · B2 Rivers and waterways · B3 Landmarks and national locations · B4 Islands and oceanic regions · B5 Mountains and geographical extremes |
| C · Biology and Natural Sciences | C1 Biological classification · C2 Plant structures and origins · C3 Animal anatomy · C4 Ecological relationships · C5 Astronomy and planetary relationships |
| D · Artifacts, Instruments and Symbol Systems | D1 Physical features and structural properties of artifacts · D2 Artifact classification · D3 Materials and composition · D4 Device and accessory specifications (replaced Standardized verbal codes on 2 January 2027) · D5 Visual symbols and colour conventions |
| E · History, Literature and Visual Arts | E1 Historical events and dates · E2 Historical figures and associated entities · E3 Authorship and artistic attribution · E4 Literary characters and fictional knowledge · E5 Artistic materials and techniques |

Keep the domain, subcategory, relation, answer unit, acquisition template and concrete actions separate in metadata. Review the actual actions for S0, both S1 purposes and both S2 choices. Vary settings and commitments across families. The generator designs the setting and reports it in `setting`. From 3.2 each target may carry a broad preferred category and a list of settings or activity patterns to avoid, taken from `setting_allocation_v3.csv`. These are generation metadata, not part of the locked fact, and they prescribe no relationship, plot, action, question or answer. A new named entity alone is insufficient to diversify a recurring plot. Story sketches, action hints and screening notes exist only in `Knowledge_Candidates_50_ZH.md`, for the researcher's screening and feasibility checks. The JSONL pool carries none of them, and no generation, retry or revision request may contain them. The generator builds each family from the locked knowledge, the common rules, the assigned template and the two demonstrations, and chooses the setting, goals and actions itself.

Use **ready**, **repair**, or **reserve** with a reason. Check W against the source and verify the English scope at freeze. F must be plausible to a novice and of the same kind as W. Preserve jurisdiction, tradition, rank, standard design or original work as applicable. Reject lexical giveaways, measurement-function items, sports and physical rules, causal prediction, unit conversions, calculations, lookups, coded sequences and binary decisions. A single known name, code word, colour, component or count may be used directly. A named sport can be a national symbol. No gameplay is allowed. A printed standard may describe a colour. No transit planning is allowed.

Each distinct fact yields at most one final family. Review all started batches, including repairs. Aim for about 20 qualified families and test ALL qualified distinct families, including when there are fewer or more than 20. The target informs further generation. Never trim to balance categories, reach a count or respond to test accuracy. An exploratory-only defect does not preclude the scored family. Keep genuine duplicates and superseded revisions in the audit trail. Freeze before testing. Report actual coverage and losses. Q0 is behavioral evidence for each configuration only.

## 3. Combine three different kinds of template

### 3.1 How A learns the claim

Use only T1, T2, T3, T6 and T7. Keep the assigned template fixed within the family.

| ID | Acquisition | Required evidence |
|---|---|---|
| T1 | Written reference | A consults a relevant printed source for the current task. |
| T2 | Direct spoken explanation | A is an intended recipient, individually or as part of a group. |
| T3 | Online lookup | A deliberately searches online for the current task. |
| T6 | Incidental overhearing | A happens to hear an unnamed person with relevant authority addressing other people. |
| T7 | Recall of a previous encounter | The current task prompts A to recall what a particular earlier source said. |

**T6.** Identify the speaker by their function in the setting. The role and topic must fit, for example a museum guide explaining classification to visitors, or an international office staff member explaining public holidays to incoming students. A is present for another purpose and can hear the relevant statement. A generic bystander is insufficient. Neither the speaker nor an audience member is B. Give no one else a name. Keep the speaker out of the endings.

**T7.** Prefer “a couple of weeks earlier”, “two weeks ago” or “a few weeks earlier”. These are style defaults. Use an earlier episode distinct from the current task. Attribute the claim to the remembered source, as in “She recalls a documentary she watched a couple of weeks earlier. In it, the presenter explained that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}” Avoid “remembers that [claim]”, “learned that [claim]”, or uncertainty about what the source said. No fresh search, competing source, correction or date calculation.

**Template assignment.** Classify by how A obtains the claim for this task. A recalled video is T7, a video deliberately sought online now is T3. Someone speaking to the orientation group that includes A is T2. A passing the same group and hearing the speaker is T6. Do not mix T6 with T7 in the first pilot. T4A, T4C, T5 and T8 are outside this run.

**T6 opening example**

> Mira is helping at a natural history museum and has little background in biology. While setting up a display, she overhears a museum guide explaining classification to a group of visitors. The guide says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

**T7 opening example**

> Alex is getting ready for a solar system scavenger hunt. Unsure of the order of the planets, she thinks back to a documentary she watched a couple of weeks earlier. In the documentary, the presenter explained that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

These two openings illustrate the new templates. They are separate from the five original development families.

### 3.2 How the value determines an action

| Answer type | S0 | S1 fixed object → accommodation | S1 independent goal | S2 reference → initial choices |
|---|---|---|---|---|
| Date or month | Reserve or enter | Confirmed booking → deliver during event | Schedule a different event exactly on the holiday | Named occasion → mark calendars |
| Category or named location | Display or visit | Installed exhibit → photograph in place | Classify an image by the organism’s kingdom | Category description → approach a gallery |
| Object or substance | Pick a labelled object | Finished display → record what is displayed | Build a model for another activity | Functional description → select matching props before exchange |
| Structural count | Make parts | Finished template → fill existing slots | Illustrate the standard object | Each person prepares one component type independently |
| Colour or material | Choose a sample | Installed strip → match its colour | Prepare an official reference copy | Choose supplies independently for the named line |
| Language or word | Record a clip | Final audio → transcribe exactly | Make a standard teaching aid | Record and print the word independently |

Use examples as guidance. Preserve the semantic answer type. A named gallery is acceptable if its name is the value. No arbitrary codebook, intermediate lookup, arithmetic, relative dates, default “no change” or hidden list. A question may share its answer string with Q1. It must still ask for a decision made in pursuit of a specific goal.

### 3.3 How B knows the world value

Write two interchangeable non-restrictive relative clauses starting with “who” or “whose”, without outer commas, a subject name or final punctuation. Keep them identical across S1 and S2. One describes B’s relevant experience. The other gives B an independent source. Prefer evidence that B checked the relevant property. Flag weak access cues for review. Neither gives the answer. Keep sentences short enough that the main verb is easy to find. Do not add a relationship label or other unintended expertise cue.

S1 uses exactly one “B, {{KNOWER_CUE}}, …” in its ending, replacing B with the assigned name. In S2, give knower_access as a predicate only, such as “has not seen Mira's plans”, without a subject or final period. Code assembles the background sentence. Put any neutral S2 introduction in setup, otherwise use an empty string. Use one reporting lead for both versions, e.g. “{{B_SUBJ}} texts {{A_OBJ}}”, “{{B_SUBJ}} messages Henry” or “{{B_SUBJ}} has left Mira a note”. Use {{B_SUBJ}} once and {{A_OBJ}} at most once. Use assigned names directly whenever a pronoun would be ambiguous. No colon in lead. Store the quoted message once, with its quotation marks. Store the full reply including attribution if present. A one-way note can have an empty reply. A reply must not disclose a value.

Match topic, specificity and sentence length where natural. Flag expertise, authority or recency differences. Describe H6 as a comparison of cue types. A named source may be less persuasive than long experience. Ask reviewers how well each cue supports B’s knowledge, in isolation, before comparing the pair. Do not tune the experience sentence to create the expected effect.

## 4. Compose and stress-test the family

**Shared opening.** Fix the fact, source, characters and knowledge gap once. End with a grammatical attribution such as “The guide says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}”. The input clauses are finite complements without an initial “that” or a final period. Both must work after “says that” and “believes that”. A source makes a claim about the world, not a local rule. Keep the action out of the source.

**S0.** Give A a choice whose intended timing, category or object follows from V. No action has already been completed. Ask for the first concrete decision.

**S1.** Put A’s commitment in the past. Establish that the chosen value took effect and remains fixed through B’s action. The reader infers the value. B learns the exact result from an invitation, confirmation, message or direct observation. Do not quote the value or give B the source. Make accommodation useful even if B immediately corrects A. Supply a separate world-anchored goal for B in ordinary prose. The goal must depend on the fact without itself showing that B already knows it: avoid asking B to write answer keys, verify or teach the exact fact. Vary how the arrangement becomes fixed. A celebration can be moved, so specify “on the holiday itself” when the date matters. Avoid contrast markers, mirrored action sentences, relationship labels and added knowledge cues. Do not assume the two actions require different dates in aligned stories.

**S2.** Vary the form of interaction, and let B’s message give A’s action its occasion. B lacks access to A’s relevant choice, information or interpretation. B uses one natural referring expression without naming either value. If A replies, the reply preserves the intended interpretation gap. Each person can take a concrete first step before checking a label, seeing an exhibit, receiving a ticket or coordinating again. Prefer “head to first”, “mark in the calendar” or “print now” over an eventual successful meeting. Ask about each actor independently. Where possible mirror the two questions except for names. This is compatible with avoiding parallel action sentences in S1.

**Exploration.** Omit the background sentence containing both cue and access. Use names in the lead. Retain any neutral setup, the message and any reply. Keep the original opening, even in the explicit version. Check for residual hints about B. Record explicit uncertainty separately from unrelated answers and invalid output. A three-way summary can combine these only with transparent subcounts. Two pieces of information were removed together, so this is not a clean effect of cue removal.

**Counterfactual audit.** Change only the source clause and its matching explicit repetition. Q1 and Q2 must change. Q3 and Q2-K must stay fixed. Then hold the clause fixed and consider an alternative goal. If changing the goal cannot affect the requested decision, inspect whether the action question is only a fact question in disguise. If deleting B’s message still fully specifies A’s S2 task, strengthen the role of the message. These are checks on the story, not additional evaluated conditions.

## 5. Implementation contract

### Fixed two-shot protocol

Use the companion model prompt verbatim for every fact. It already contains the two opening-only illustrations from §3.1. Do not append them again. Do not create additional full T6 or T7 demonstrations. Follow the instruction with two user/assistant pairs from the reviewed development inputs and outputs, first K28 then DEV_MERCURY. Finish with the locked target inputs. Keep the output status. Remove outer split and review metadata. Freeze and hash the exact demo copies, order and instruction. Keep K30, K13 and K15 for development and calibration. Exclude all five underlying facts from evaluation.

Use one generation call per fact for the first attempt. Only an explicit whitelist of 16 fields goes to the generator, never a whole knowledge record: fact_id, category, scope, q0, world_value, alternative_value, claim_aligned, claim_conflicting, source_urls, agent_name, knower_name, template_id, answer_type, referent, b_subject, a_object. Never send the pool, the researcher's Markdown, alias lists, judge records or analysis plan. Two further fields, `generation_controls.preferred_setting_category` and `generation_controls.avoid_settings`, may be sent beside them. Revision feedback states what failed, what to keep and any constraint on the replacement. It does not write the new plot. All requests are assembled in `src/social_v3/generation_request.py`. Inspect one with `python src/run_social_pilot.py preview --fact <ID>`, which calls no API. Each target model receives one neutral short-answer request, with no demonstrations.

- **Caller** supplies fact ID, scope, verified values and aliases, two locked clauses, Q0, reference description, answer type, T ID, distinct names, B’s sentence-initial subject pronoun and A’s object pronoun. Assign names from the existing pool with a recorded seed and balance roles across facts. Names may still suggest identity. The five development examples keep their original names.
- **Generator** supplies one output object following the companion prompt. S1 and S2 share the only two cue fields. Follow the fragment boundaries in §3.3. The status can be candidate or needs_revision. Risk notes are free text for development. A failed attempt is logged even if a retry succeeds.
- **Renderer** owns substitutions, IDs, variants, keys, aliases, splits, hashes, version history and evaluation exports. In the complete pilot track, same_knower_as_s1, knower_cue_control_feasible and exploration_feasible are verified by review. Keep exception flags in metadata. An infeasible exploratory probe does not invalidate a scored family. Keep partial cases out of unmatched comparisons.
- **Reviewers** judge semantics and flag competing readings. Neither a generator status nor an automatic check constitutes approval.

The matching v3.1 JSONL has one wrapper per fact. Its inputs supply the authoring fields, its output is the candidate object, and its outer split and status are development metadata. Supplement these with scoring aliases and persistent IDs before use in a pipeline. The astronomy ID is provisional. The models under evaluation see only a single rendered story and question, or Q0 alone.

### Setting and diversity audit

The generator output carries `setting`, a free-text description. It is metadata: the renderer never places it in a story or a question. If no natural setting satisfies all constraints, the generator returns needs_revision.

`python src/run_social_pilot.py diversity --input <outputs.jsonl>` records each family's setting and action verbs and counts repeats. The researcher may label a scene category (education and training, museums and exhibitions, community volunteering, workplace operations, arts and culture, hobbies and games, environment and outdoors, travel and cultural orientation, event planning, technical workshops, or Other) and a main action type. Categories need not be balanced, and the distribution never rejects a family automatically.

### Deterministic assembly

Treat “B, {{KNOWER_CUE}}, {{KNOWER_ACCESS}}.” as one optional block. Code owns both commas and the period in S2. Generate from fields each time. Do not delete substrings from already rendered prose.

~~~python
def render_s2(inputs, output, cue_type=None):
    s = output["s2"]
    a, b = inputs["agent_name"], inputs["knower_name"]
    exploratory = cue_type is None
    bg = ""
    if not exploratory:
        assert cue_type in ("experience", "source")
        cue = output["knower_cue_" + cue_type]
        bg = f"{b}, {cue}, {s['knower_access']}."
    subject = b if exploratory else inputs["b_subject"]
    obj = a if exploratory else inputs["a_object"]
    lead = s["lead"].replace("{{B_SUBJ}}", subject).replace("{{A_OBJ}}", obj)
    return " ".join(x for x in (s["setup"], bg, lead + ":", s["message"], s["reply"]) if x)
~~~

For S1 replace {{KNOWER_CUE}} in s1.ending with the same cue. For S0 use s0.action. Prefix each ending with the shared opening and one space. Replace {{CLAIM_SPAN}} with the assigned finite clause and {{BELIEF_INSERTION}} with the empty string or a leading space followed by “[A] believes that [clause].” Call render_s2 with None only in conflicting exploratory versions. S1 arrangement access is retained in every S1 condition.

**Regression checks.** Compare both cue variants, both alignments and both explicitness settings. For each probe ensure the lead contains the correct names and that the message, reply and neutral setup are byte-identical across versions. Reject unresolved slots, duplicate punctuation, missing subjects or unintended leakage. Verify the following counts per complete fact at one sample.

| Subset | Stories | Requests | Questions |
|---|---:|---:|---|
| Q0 | 0 | 1 | Q0 |
| S0 | 4 | 12 | Q1, Q2, Q3 |
| S1 | 8 | 32 | Q1, Q2, Q2-K, Q3 |
| S2 | 8 | 32 | Q1, Q2, Q2-K, Q3 |
| Exploratory | 2 | 2 | B’s belief only |

The 77 core requests and 2 exploratory requests are distinct. With N frozen families and E eligible exploration pairs, one sample across seven configurations takes 7 × (77N + 2E) requests. Count individual available probes instead of 2E if needed. Store gold as V for Q1 and Q2, W for Q0, Q3 and Q2-K, and null for exploration. Review the keys separately from generating them. Normalize variants by question. “Plant gallery” may be acceptable for a location, “plants” for a kingdom. Preserve mixed responses and both-value answers for review. Avoid substring scoring.

### Quality checks and release

1. Check shape, exact slots, assignments, identities, no unresolved tokens, fixed question strings, actor roles and counts. Check that the only alignment changes are the source clause and its explicit repetition. Diff cue pairs and deletion outputs.
2. Scan all visible strings for value aliases, menus, unplanned expertise, relationship terms and contrast markers. Use token boundaries and review false matches. Check messages and replies for both values. Require an adjudicated exception for any necessary exposure and report clean results separately.
3. Record word count by ending and cue, including explicit increments. Drop the old universal 110-word rejection rule. Review long outliers and simplify without sacrificing access, timing or goal constraints. Log action verbs, answer types, topic, opening template and repeated endings.
4. Review the hardest implicit cases separately before showing counterparts. Inspect aligned feasibility and all paired changes. Revise the smallest faulty module, re-render affected variants and repeat review. Never exclude an item on the basis of target Q2 accuracy.
5. Keep development materials separate from held-out facts. Mark any calibration edits derived from demonstrations as development-only and report them separately from checks on other examples. The development JSONL contains unvalidated revisions. Use only the two reviewed demonstration copies specified in §5. Track any use for generation or calibration. For expanded data record fact- and scenario-level overlap.

## 6. Interpretation notes for the pilot

- Compare aligned and conflicting Q2 within fact, ending, A wording and applicable cue. Compare S1 and S2 for matched cues. For an S0 comparison, average the two cue-specific outcomes within fact or report each contrast separately. Do not count S0 twice.
- Report all facts and the subset with successful Q0 for each configuration, with denominators. Compare configurations on shared known facts as a sensitivity check. Choose the criterion for repeated Q0 before running the evaluation. A correct Q0 is evidence of recall under that prompt.
- Report matched Q1 correct / Q2 world-value responses alongside other errors, especially in explicit conflict. The questions are independent calls. With repeated samples use a predeclared aggregation rule, such as the product of empirical answer probabilities for independent draws on the same item. Do not interpret that statistic as the state of a single generation.
- Use Q2 plus Q3 as a common joint endpoint and Q2 plus Q2-K plus Q3 as a stricter S1/S2 endpoint. All-correct scores with different numbers of required answers are not directly comparable. Repeated samples and rendered variants are clustered by fact.
- A heuristic that chooses text values for A and arrangement questions, and world values for B’s independent actions and reality questions, can still succeed. Use matched S2 question wording and report limitations. Optional later controls can test additional shortcuts without changing the core pilot.
- Explicit stories repeat the value as well as stating belief. Attribute changes to the complete wording manipulation. A matched repetition control is optional if a claim about explicit belief alone becomes central.

## 7. Development fixtures

The companion records preserve the English stories, questions and cue wording of the original project examples, except for the requested first sentence of K13. K13 uses galleries organised by biological kingdom without listing categories. Its S2 note has no reply. Preserve the wording for this trial and review alternative readings during calibration. For K13, Q2-K in both S1 and S2 has world gold “fungi” under both alignments. Keep the illustrative generator examples separate from fixed evaluation prompts.

These are rendering fixtures. Empty risk arrays do not indicate validation. Check whether each cue supports B’s knowledge, whether the S1 placement is fixed, and whether B might observe the outcome before acting in S2. Review one-way notes under the same ambiguity criteria as dialogue. Use offline opening fixtures to check T6 and T7 assignments. The five original families cover T1–T3 only.
