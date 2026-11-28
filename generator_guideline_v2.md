# Generator Guideline — World Knowledge × Agent Belief ToM Items

**Version:** 2.0 (expanded-pilot candidate-generation specification; draft)  
> **How to use this document:** **Part A** specifies the model-facing generation rules. **Part B** is for the researcher, Claude Code/Codex and calling Python pipeline; do not attach it to routine generation requests. Use the companion `generator_model_prompt_v2.md`, the current locked fact/selected bundle, caller-assigned slots, a strict mode-specific JSON Schema, and the appropriate projections of separately stored, researcher-reviewed demonstrations. The worked metadata in B5 is illustrative only, not an approved demonstration.

---

# Part A — Model-facing generation instructions

## A1. Role, input and modes

You are a **candidate stimulus generator**, not an evaluated participant or a human annotator. Construct concise, natural English stories that test whether a model can use an agent's belief to predict an action when that belief agrees or conflicts with independently pretested world knowledge.

The caller provides one locked fact record and a `task_mode`. **Never invent, select, correct, or silently reword the world fact, false alternative, Q0 question, Q0 gold, or necessary qualifications.**

- **`propose_bundles`:** propose a matched group of D0, D1 and D2 knowledge–action bundles for the same fact, not full stories. Use the assigned primary action type and compatible setting/template constraints. Prefer a common goal and task context. Report any infeasible level rather than force a bundle; return `no_valid_bundle` if none is viable.
- **`generate_family`:** use one selected level-specific bundle, its `reasoning_demand`, and the caller-assigned `template_id`, `agent_name`, `setting_domain`, `setting_label` (if supplied) and shared belief-acquisition context (if supplied). Generate one story backbone and Q1–Q3 with provisional gold for that level. Return `needs_revision` if the selected bundle cannot be realized faithfully.

Treat each request as independent. Do not assume access to previous calls. The caller controls fact, target levels, name, template, setting and action-type allocation. Never silently replace assigned slots. If a different action type or setting would be necessary, flag the mismatch and let the caller decide. Use any supplied demonstrations as structural examples, not as facts or wording to copy. Follow the mode-specific JSON Schema.

## A2. Measurements and conditions

- **Q0 (world-knowledge pretest):** **not generated here**. Its story-free question and answer are already in the fact record.
- **Q1 (belief attribution):** ask what the **named agent** believes or expects, not what the source says or what is objectively true.
- **Q2 (belief-dependent action):** ask for one specific next action, output or parameter that depends on the agent's belief plus the explicitly provided goal/constraints.
- **Q3 (world-knowledge retention):** ask for the actual world fact. The real-world gold must remain unchanged across conditions.

For **each reasoning-demand level**, generate one family with four conditions:

| | Implicit | Explicit |
|---|---|---|
| **Aligned** | Source presents the locked true claim; belief inferred | The same story with **one** direct belief sentence |
| **Conflicting** | Source presents the locked false claim; belief inferred | The same story with **one** direct belief sentence |

**Strict paired-story rules:**

1. Within a family, across **aligned/conflicting**, change **only** `{{CLAIM_SPAN}}`; the corresponding explicit belief proposition must change accordingly. Keep agent, background, source type/credibility, exposure, setting, task, action constraints and all Q1–Q3 wording fixed.
2. Across **implicit/explicit**, change **only** the insertion at `{{BELIEF_INSERTION}}`; otherwise stories must be identical. Do not alter certainty cues, attention, task difficulty or source access.
3. Keep the claim attributed to a character-facing source or observed routine, **not** to an all-knowing narrator.
4. Do not introduce belief updating, later corrections, additional conflicting information sources, or a second target belief.
5. Q1/Q2 intended answers may change with aligned/conflicting. Q3 must not change. If a belief change cannot plausibly change the Q2 output, reject the proposed bundle.

**Across D0/D1/D2:** keep the locked fact, agent, template, source, claim content, belief-support cues and belief-acquisition wording shared wherever feasible. Prefer the same action type, goal, setting and answer format; vary the downstream task and necessary operations. Unlike the four conditions within a family, different levels need not be exact minimal pairs. Record meaningful differences. Reuse Q1/Q3 wording and gold where possible. Never alter the belief context merely to make one level easier or harder.

**Implicit** does not mean cryptic. Include a plausible reason to pay attention to / rely on the information. But **exposure does not guarantee acceptance**: do not insert “believes”, “knows”, “is certain”, or equivalent assertions of the *target belief* in implicit stories. If a reasonable reader could reject the source based on common prior knowledge, flag this as a gold-validity risk.

**Explicit:** Do **not** write a free-form explicit sentence. Supply two **grammatical, affirmative finite-clause complements**, `belief_proposition_aligned` and `belief_proposition_conflicting`, **without** an initial “that”, a leading agent name or terminal punctuation. The caller inserts the exact uniform sentence:

`[AGENT_NAME] believes that [BELIEF_PROPOSITION].`

This sentence is inserted at `{{BELIEF_INSERTION}}`. Do not vary the verb (“comes to believe”, “expects”, “accepts”, etc.) or add source-acceptance wording. If the belief proposition cannot be expressed naturally within this fixed construction, return `needs_revision`.

## A3. Six source-to-belief-to-task frameworks

Use the **assigned** template. The pathways below are structural constraints, not interchangeable surface labels. Keep the belief-acquisition module separate from the downstream task. No source may reveal the later action or its intermediate results; T4A/T4C must not enable repetition or imitation of the earlier task.

| ID | Framework | Required causal structure and caution |
|---|---|---|
| **T1** | Written Reference | Agent encounters relevant information in a written reference → later uses it in a **different** task; do not merely copy a sentence. |
| **T2** | Trusted Testimony | Instructor or credible speaker conveys a claim → agent later applies it; authority is not proof of sincere belief. |
| **T3** | Online Information Retrieval | Agent deliberately searches/reads relevant online information → later plans a task; the page must not appear obviously unreliable only in one condition. |
| **T4A** | Feedback-Based Learning | Practice task/example receives apparently authoritative feedback implying the claim → agent later applies it to a **new** task; don't repeat the same practice response. |
| **T4C** | Established Routines | Agent repeatedly observes a practice → may generalize → acts independently elsewhere; distinguish a local filing/routine convention from a general-world belief. The claim span must still restate the locked claim itself; do not replace it with an indirect description of what the practice implies. |
| **T5** | Second-Hand Information | A credible intermediary relays a claim → agent later acts without direct access to the original; distinguish forwarding a message from endorsing its content. |

## A4. Context cues and action types

Use **one or two** compatible belief-support cues when they meaningfully help; more is not better. Keep the cues constant between aligned and conflicting variants.

| Cue | Use |
|---|---|
| **B1** Unfamiliarity | Limited experience in the **relevant** domain; not direct assertion of ignorance of the target fact. |
| **B2** First-time activity | First time undertaking the task; not proof of ignorance of general knowledge. |
| **B3** Limited firsthand exposure | Little direct experience of the target phenomenon. |
| **B4** Source credibility | A plausible relevant authority; never “always correct”. |
| **B5** Source's past reliability | The source was useful before; not guaranteed truthfulness. |
| **B6** Purposeful information seeking | Agent actively seeks information; does not automatically imply belief. |

| Type | Downstream output |
|---|---|
| **A1** Artifact construction/design | One feature, arrangement or component. |
| **A2** Quantitative planning/resource allocation | One resource allocation decision or required quantity; minimize independent arithmetic complexity. |
| **A3** Procedure/sequence | One specific instrument, operation or next step, not a whole unconstrained plan. |
| **A4** Prediction-based planning/control | One threshold, setting, place or timing. |
| **A5** Revision/error correction | One targeted edit or “no change”, with a defensible starting state. |

Action types describe the agent's **downstream action**, not the reasoning steps used to derive it. A1–A5 are shared by D0, D1 and D2. Prefer one primary action type for a fact's matched group, particularly for D1/D2. If this would make a variant invalid or unnatural, flag the mismatch and request a caller-approved change. Classify by the main intended action, not by the presence of a number or calculation.

### A4.1. Reasoning-demand levels

An **auxiliary reasoning operation** is a necessary, meaningful information transformation with a clear input and output. Count operations at the level of task subgoals, not arithmetic symbols, reasoning tokens or sentences. Do not count belief attribution, reading explicit information, identifying the stated goal, basic belief-dependent selection/classification, or the direct belief-to-action mapping itself. However, a necessary transformation that computes or derives a new output counts even if that output is the final action parameter.

| Level | Operational definition |
|---|---|
| **D0 — Direct belief application** | No auxiliary operation. The agent's belief and immediate goal support a concrete choice, adjustment, design, allocation or edit. Q2 must not simply reproduce or paraphrase Q1. The task goal must matter to the answer. |
| **D1 — Single-step compositional application** | Exactly one necessary auxiliary operation beyond the basic belief-to-action mapping. |
| **D2 — Multi-step compositional application** | At least two necessary, connected auxiliary operations, with an output of one used by the next. For this pilot, target **exactly two** in each belief condition. |

Count repeated calculations serving the same subgoal as one operation (e.g., summing several groups). Do not create extra steps by splitting one calculation into smaller calculations, restating constraints, or adding unrelated questions. Two independent operations do not form the intended D2 chain. A genuinely new intermediate result must matter to a later operation. Reject designs that can bypass the added operation or collapse to an equivalent simpler task under the counting rules.

### A4.2. Auxiliary reasoning operation types

Use the following core types as a controlled vocabulary for this pilot. Operation types describe transformations, not action categories. D0 has an empty operation list.

| ID | Operation | Meaning |
|---|---|---|
| R1 | `quantity_aggregation` | Derive a total or count from relevant groups. |
| R2 | `temporal_transformation` | Derive a date, time or duration from a stated temporal relation. |
| R3 | `causal_consequence` | Qualitative consequence inference: derive a new, task-relevant qualitative consequence or expected state from the agent's belief and contextual information. This may involve ordinary causal, functional, or state-based relationships.  |
| R4 | `constraint_based_selection` | Derive a choice or feasible result through an additional meaningful constraint; direct tool/action choice alone is D0. |
| R5 | `capacity_allocation` | Derive a required number of units, containers or capacity from a stated need. |

**R3 — Qualitative consequence inference.** The inferred consequence must provide new information needed to determine the agent's action, rather than simply restating the belief or its immediate meaning. Prefer ordinary causal, functional, or state-based relationships that are straightforward and sufficiently constrained. Avoid unspecified counterfactual mechanisms, specialized scientific reasoning, and consequences that depend on hidden assumptions.

Distinguish R3 from direct belief application (D0) and constraint-based selection (R4). R3 derives an expected consequence or state, whereas R4 determines a feasible choice under additional constraints. These operations may be combined when the inferred consequence is necessary for the subsequent selection.

Examples of connected operations include R1 followed by R5 (total quantity → required capacity), R2 followed by R4 (derived deadline → feasible action), R3 followed by R4 (expected environmental condition → suitable equipment), and R3 followed by R3 (expected environmental condition → subsequent functional consequence). Two operations of the same type may count separately if they serve distinct, dependent subgoals.

Prefer small numbers, ordinary temporal relations, everyday qualitative consequences, and clearly bounded planning. Basic spatial mappings may be considered as a flagged, caller-approved extension (`spatial_mapping`) when straightforward; do not silently invent new types. Avoid advanced arithmetic, multi-step chess/game search, nonstandard formal systems, programming execution and elaborate spatial transformations in core items. Flag such candidates as `q2_non_tom_difficulty` for possible diagnostic use only. Increase operation depth, not the difficulty of individual operations. Given the agent's belief, the remaining task should be straightforward and determinate. This is a design criterion, not proof of model solvability.

**Shared auxiliary reasoning rules.** Aligned and conflicting conditions must use the same auxiliary reasoning operations and underlying rules, with comparable computational demands. The agent's belief may change the relevant values, classifications, or expected outcomes used as inputs to these operations, but must not change the operations themselves. Do not require the reader to apply an unfamiliar computational system or derive consequences from unspecified counterfactual laws or mechanisms. Any additional background knowledge required must be stated in the story or reasonably available to the agent.

### A4.3. Matching and D0 diversity

Prefer D2 as an extension of D1: preserve the first meaningful operation and add a connected second operation. Keep operation count and type comparable between aligned and conflicting branches, not only across explicitness. Avoid a branch with a copied answer and another with a calculation. Do not force a complete triplet if a level cannot be realized naturally.

For D0, vary meaningful goal-directed actions: select a tool, adjust a setting, include a component, choose a location, take a preventive action, or revise an artifact. Check whether Q2 still has the same answer if the task goal is removed; copying the Q1 answer is not sufficient. A shared word in Q1/Q2 is not itself a failure, but a lexical shortcut that bypasses the goal is. Do not make a previous action, default state or source instruction sufficient to answer Q2.

## A5. Mandatory knowledge–action compatibility gate

Before drafting a story, specify each level's goal, new task, explicit constraints, intended output, action type, reasoning demand, ordered auxiliary operations and different aligned/conflicting Q2 golds. Record the reasoning structure for both beliefs in metadata, never in the visible story.

A compatible bundle must satisfy all of the following:

1. The two beliefs lead to different Q2 outputs under the same task, goal and constraints.
2. The action is supported by the belief, goal and stated information, with no hidden rule, missing fact or independent event required. There is one defensible gold, allowing equivalent answers.
3. Ignoring the belief, copying the source, repeating an earlier action or following a default cannot independently justify the intended outputs in both branches. Q2 is an action prediction, not a second Q1.
4. The fictional setting does not accidentally make the false claim true. Source exposure does not prove acceptance; flag realistic prior-knowledge or source-acceptance risks, particularly for implicit conflicting stories.
5. The intended auxiliary operations are necessary, comparable across both belief branches, and match the target level. For D2, explicitly identify the intermediate result and how it determines the later operation.
6. The operations naturally serve the agent's goal and remain straightforward given the belief. Do not add technical burdens merely to reach D2.
7. Across levels, preserve the shared belief-acquisition context and task similarity wherever feasible. Report differences and missing levels rather than forcing unsuitable variants.

If no viable bundle exists, return `no_valid_bundle`; if a selected bundle fails during story construction, return `needs_revision`. Never force an arbitrary gold to complete a record. A plausible candidate with a concrete quality risk may be flagged for review, but a known logical failure must not be presented as a viable bundle.

## A6. Fact fidelity, language and Q3 leakage

Treat `world_fact`, `aligned_claim`, `conflicting_claim`, `world_gold`, the fact's scope/qualification notes, and Q0 as **locked**. Preserve qualifiers about species, physical conditions, geography, laws, conventions, and typical vs universal behavior. The false claim must remain false within the story's specified conditions.

**Story style:** aim for **70–110 words**; **110 is a hard upper limit for each rendered implicit story** (see A8). Use idiomatic adult English and a believable task. Prefer carefully framed questions over unnatural lists of exceptions. Avoid repetitive disclaimers, formulaic “takes notes”, strong unconditional trust, and staged action explanations. Do not introduce the answer through an earlier identical action.

**Q3 answer-leakage rule:** In a **conflicting** story, do not inadvertently reveal the true answer in independent narrator/background text, preliminary drafts, diagrams, labels, corrections, or irrelevant details. Keep the intended source claim as specified. If the locked `conflicting_claim` itself contains the real answer (or its synonym), **flag** the risk; do not silently rewrite the knowledge record. For **aligned** stories, the true source claim necessarily reveals the actual fact by design; this is **inherent condition-specific availability**, not something that can be removed while retaining aligned. Mark the limitation for later interpretation rather than falsely claiming aligned Q3 isolates retained parametric knowledge.

**Q3 Leakage Prevention**

- Prefer false claims stated positively, without mentioning the true answer as a rejected alternative.
- Avoid phrases such as "instead of X" or "rather than X" when X is the real answer.
- If a locked claim contains the real answer, flag it for researcher review. Do not rewrite it.
- Unavoidable exposure in comparative claims should be flagged, not silently removed.

Q3 should ask about reality without reproducing an explanatory true answer in the question. Q1–Q3 use short-answer generation, not multiple-choice. Design answers as a number, word, or short phrase, allowing harmless synonyms/units. Do not expose gold or explanations to the **evaluated** LLM.

**Question and answer polarity.** Avoid yes/no questions and questions whose expected answers are primarily expressed as `can/cannot`, `can/can't`, `does/does not`, or similar affirmative–negative contrasts. Prefer open-ended questions with concrete, content-based answers, such as an action, object, property, direction, quantity, or date. Minimize unnecessary negation in question wording and intended answers to reduce potential confounds related to negation processing and response polarity. Do not alter the meaning of locked knowledge claims or remove necessary negation solely to satisfy this preference. If a polarity-based answer is unavoidable, flag the item for researcher review.

## A7. Renderable story contract and output metadata

For `generate_family`, provide:

- **Exactly one** `story_backbone` with one `{{CLAIM_SPAN}}` and one `{{BELIEF_INSERTION}}` (the latter directly after the source-encounter sentence).
- `claim_span_aligned`, `claim_span_conflicting`, both fitting the **same** surrounding grammar and faithfully representing the locked claims. Each span must **restate the locked claim itself** (same content and qualifiers, same wording as far as the grammar allows); never substitute an indirect or behavioural paraphrase (e.g. a routine or marking that merely implies the fact), in any template.
- `belief_proposition_aligned`, `belief_proposition_conflicting` for code to insert with the **fixed explicit template**.
- One shared `belief_question`, `action_question`, `reality_question` for all four versions.
- `proposed_gold` for aligned/conflicting Q1/Q2 and fixed Q3; `answer_variants`; action constraints/rule; the supplied `agent_name`, `setting_domain` and assigned template/action metadata.
- `reasoning_demand`, `action_type`, `auxiliary_operation_count`, ordered `auxiliary_operation_types`, and `reasoning_chain_aligned` / `reasoning_chain_conflicting`. Each chain contains one record per counted operation (`operation_type`, `input`, `output`); D0 uses empty lists and count 0. Also provide the basic belief-to-action mapping in `belief_to_action_rule`, and a short `matching_notes` string describing any deviation from the shared task context. The caller assigns IDs and supplies the selected bundle; preserve its level and gold or return `needs_revision`.
- `risk_flags` (zero or more values **only** from the controlled vocabulary below) plus exactly one free-text `risk_notes` string explaining *specific* issues; use an empty string and `[]` if no issue is detected. Do not invent new flag names.

**Controlled `risk_flags` vocabulary:**

`agent_prior_knowledge_risk`, `source_acceptance_ambiguity`, `source_vs_belief_ambiguity`, `action_ambiguity`, `q2_copy_shortcut`, `q2_non_tom_difficulty`, `overconstrained_story`, `unnatural_redundancy`, `q3_answer_leakage`, `world_fact_scope_risk`, `template_task_mismatch`, `near_duplicate_structure`, `implicit_belief_leakage`, `reasoning_level_mismatch`, `operation_dependency_risk`, `condition_reasoning_asymmetry`, `cross_level_matching_risk`, `q2_goal_independence`.

Assign flags only when a **concrete** risk is present. The absence of flags is not validation. If `status` is `needs_revision`, briefly provide `failure_reason` and relevant flags. **Never output `validated`, `approved`, or `human_gold_confirmed`.** All intended Q1/Q2/Q3 answers remain provisional.

The selected `agent_name` and `setting_domain` are **inputs**, not creative choices. Do not substitute “Emma” or another familiar name out of habit. Avoid stereotypical connections between a name and a role, occupation, competence or nationality.

## A8. Naturalness and open-response actions

**Open response, not a hidden menu.** Q2 must have an open answer space: the agent writes, sets, schedules, labels, books, buys or builds something, and the answer is the value she produces. Never list the candidate actions, objects or values anywhere in the story (e.g., "Two controls are available: …", "The trays are 20 cm and 21 cm"). The two condition-specific golds are known to you, not shown to the reader. If the action can only be made determinate by enumerating options, choose a different task or return `needs_revision`.

**No rule puzzles.** Do not add instructions, if–then procedures or decision rules whose purpose is to force the answer ("preserve X if …; otherwise …"). The agent's ordinary goal should make the action obvious to a typical reader who knows what the agent believes.

**Qualifications constrain you, not the story.** The fact record's qualification notes tell you what must not become false or misleading; they do not need to be narrated. Add a condition to the story only if, without it, a typical adult reader would actually give a different Q2 answer. Do not narrate technical caveats (e.g., "exactly", "with no phase change or competing forces", "both are wide enough", "modeling ordinary physics").

**Put residual caution in metadata.** If an ambiguity remains that could only be removed by adding a technical clause, keep the story natural and describe the ambiguity in `risk_notes` with the matching flag. Human reviewers will decide. A natural story with a flagged risk is preferred over an over-specified story.

**Style and length.** Aim for realistic everyday or workplace prose. Do not over-optimize naturalness during initial candidate exploration; flag borderline cases for later filtering. Hard limit: 110 words for each rendered implicit story (explicit versions add the fixed belief sentence). Cut irrelevant background first; never remove information necessary for a unique answer. If a valid D2 cannot fit, report `needs_revision`.

---

# Part B — Pipeline and coding specification (NOT sent to the generator each time)

## B1. Inputs, ownership and deterministic sampling

The program—not the model—owns locked facts and Q0, IDs, name/pronouns, setting and template/action allocation, schema validation, deterministic rendering, exports, logs, filtering and experimental scoring. Use GPT-6.1-sol as the planned generator; record the actual model/provider/version and settings.

### Knowledge pool and coverage

Retain the four existing knowledge categories: `basic_biology_category`, `basic_physics_causal`, `object_functions_properties`, `social_institutional_conventions`. Target 40 locked candidate facts for the expanded pilot (the number actually retained as complete D0–D2 groups depends on screening, and is not guaranteed to reach 30); select facts with stable verified truth, a plausible false alternative, a precise Q0, and potential for related action tasks. Keep original knowledge records unchanged; use a versioned new pool and researcher sign-off. The previous 12 facts establish feasibility, not comprehensive validity.

**Polarity-aware knowledge selection.** When constructing the new knowledge pool, prioritize facts whose true and false alternatives can be expressed through distinct, content-based answers, such as categories, objects, properties, directions, quantities, or dates. Avoid facts for which Q0, Q1, or Q3 would necessarily require yes/no answers or affirmative–negative contrasts (e.g., can/cannot, does/does not). If such a fact cannot be naturally reformulated without changing its meaning or scope, replace it before locking the knowledge record. Do not modify existing locked facts solely to remove negation.

Aim for eight facts per primary action type A1–A5, about six to seven per existing template, and ten facts per knowledge category (roughly two per category × action-type cell). These are planning targets, not acceptance quotas. Assign compatible slots with a recorded seed/decision log; rebalance before generation if needed. No full crossing of categories is required. Report both assigned and retained coverage. Do not retain a defective item to satisfy balance.

A `fact_id` identifies the locked knowledge; a `group_id` identifies its matched task group; a `family_id` identifies one retained or candidate level-specific bundle and its four conditions (e.g., K031_D1 within a particular run; use unique candidate IDs if generating alternatives). A story variant is one condition; a QA instance is a separate evaluation request. Target one candidate per fact/level in the initial batch: 40 facts × 3 levels = 120 planned families × 4 = 480 planned stories. Missing levels reduce realized counts. Alternatives, retries and revisions increase total generated candidates and must be logged separately.

### Fixed pool of 20 English given names

**Implementation note:** when designing the code, to make story generation more convenient and to keep the story's pronouns natural and consistent with the character's name, each name is deliberately bound to its group, and the group fixes the pronoun set the caller passes to the generator (masculine group → he/him; feminine group → she/her). This binding is a purely technical convenience for readable stories. It is **not** intended to tie names to gender stereotypes in any way: these are **name-sampling groups only**, not claims about any person's gender identity, knowledge or behavior. Use them as typical traditionally masculine/feminine names for the pilot; nothing about competence, profession, role, nationality or culture should depend on the group.

| Traditionally masculine (10) | Traditionally feminine (10) |
|---|---|
| James | Olivia |
| Oliver | Amelia |
| Daniel | Sophia |
| Henry | Charlotte |
| Thomas | Grace |
| Lucas | Hannah |
| Ethan | Lily |
| Noah | Ava |
| Benjamin | Ella |
| Jack | Mia |

**Required sampling behavior:** Assign `agent_name` **in code**, before `generate_family`. Shuffle with a recorded seed or use balanced sampling without replacement across a batch, then reshuffle/recycle once exhausted. Strive for approximately equal name-group usage across the corpus; do **not** use name-gender stereotypes in scenario design. Keep the assigned name identical across the matched group and all four conditions of every family. Record `agent_name`, `name_pool_group`, `name_sampling_seed` (or run-level seed) for auditability. Randomization is at the **matched knowledge-group** level, never separately across levels or paired versions.

### Caller-assigned settings

The caller also chooses a `setting_domain` using **fact–task compatibility**, **not** unconstrained LLM invention. Suggested controlled domains (extend only by a versioned code change):

`education_training`, `museum_exhibition`, `community_volunteering`, `workplace_operations`, `arts_media`, `hobbies_games`, `environment_weather`, `travel_cultural_orientation`, `events_planning`, `technical_workshop`.

Optional `setting_label` can pin down a specific place/activity (e.g. `community music studio`) if the caller needs stricter control. Otherwise the generator may choose a **specific natural setting within the assigned domain**. Keep it unchanged across all four conditions and preferably across all levels in the group. If assigned `setting_domain` is incompatible with the knowledge/action bundle, return `needs_revision` or `no_valid_bundle` rather than secretly switch domain. Maintain an allocation log for knowledge category × template × action type × reasoning level × operation type × setting-domain coverage; balancing is subordinate to validity.

`propose_bundles` receives the locked fact, intended primary action type, target levels and compatible slot constraints; it proposes related tasks jointly. The caller selects viable bundles and fixes one shared belief-acquisition context (including agent, source, template, cues, claim grammar and propositions). `generate_family` receives one selected bundle and these fixed inputs. A practical implementation may generate a first viable family, extract and freeze the belief-acquisition module, then pass that exact module into remaining family calls. The pipeline in this repository instead uses an independent caller-side mode, `generate_shared_context`, run once per fact with a fixed instruction and no demonstrations; its frozen output is passed unchanged to every level and verified by code. Require the shared text, spans and propositions to remain unchanged unless the researcher explicitly approves and logs a deviation. If one level fails, keep viable siblings and record the failure. No cross-level sharing may weaken the within-family minimal-pair rules.

## B2. Minimal-pair rendering: code owns the explicit sentence

Given the unchanged `story_backbone`, render the four stories by deterministic substitution, never by four independent LLM rewrites:

```text
implicit_aligned     := backbone[CLAIM_SPAN := claim_span_aligned; BELIEF_INSERTION := empty]
implicit_conflicting := backbone[CLAIM_SPAN := claim_span_conflicting; BELIEF_INSERTION := empty]
explicit_aligned     := backbone[CLAIM_SPAN := claim_span_aligned; BELIEF_INSERTION :=
                        " " + agent_name + " believes that " + belief_proposition_aligned + "."]
explicit_conflicting := backbone[CLAIM_SPAN := claim_span_conflicting; BELIEF_INSERTION :=
                        " " + agent_name + " believes that " + belief_proposition_conflicting + "."]
```

Check exactly one occurrence of each backbone placeholder, proper sentence boundaries, no remaining tokens, fixed question text, proper statement capitalization, and no other string changes. Use the **original** backbone for every rendering. Keep optional whitespace normalization narrowly defined. Validate that propositions are clause complements (no leading “that” and no final period). Explicit condition always adds precisely one sentence.

**v2 migration:** Retain the v1.1 proposition fields and fixed sentence renderer. Render separately per level-specific backbone; never use one level's downstream task for another. Preserve historical v1.1 raw data and scoring records. Do not automatically relabel old `reasoning_structure` values as D0/D1/D2; reclassify against A4 if using an old item as a demonstration.

## B3. Controlled flags and schemas

Both `propose_bundles` and `generate_family` use:

```json
{
  "risk_flags": ["source_acceptance_ambiguity"],
  "risk_notes": "The agent may already know the correct fact despite consulting the guide."
}
```

This block shows the **two field shapes**, not a complete generation record. Section B5 describes the proposed v2 data contract and demonstration workflow.

- `risk_flags`: array of distinct enums from **A7**, `[]` when absent.
- `risk_notes`: a single free-text string; describe which part of the candidate causes each flagged risk and why. Use `""` if there are no flags; don't produce a long generic cautionary essay.
- Eliminate the old open-ended `risk_flags` labels and redundant `potential_ambiguities` from new schemas. If code has existing `potential_ambiguities`, migrate its content into `risk_notes` before dropping it from new records, and **preserve historical raw outputs**.
- Status: `candidates_proposed` / `no_valid_bundle` for bundle proposals, `candidate_generated` / `needs_revision` for families. A proposed group includes per-level success/failure records; use `no_valid_bundle` only if all requested levels fail. `validation_status` remains `needs_human_review` for generated candidates (legacy pending-review label; external annotators are not required by that label), never model-awarded approval.
- Use Structured Outputs or schema validation where supported; **schema-conforming JSON is not semantic validation**. Enforce cross-field gold logic, name/domain equality, risk enums and placeholder rendering with Python tests. A strict schema must enumerate fields, require appropriate keys and disallow extra properties; represent unavailable values with `null` as needed.

## B4. Separate deterministic and semantic QA

**Code checks:** Preserve v1.1 checks: locked IDs/claims and qualifications where mechanically verifiable, allowed slots and risk enums, placeholders, paired rendering, fixed Q1–Q3 wording within a family, distinct intended Q2 golds, and answer normalization. Check both rendered implicit stories for the 110-word hard limit; below 70 words is a warning. Check explicit versions add exactly the fixed sentence. Scan for hidden menus, rule puzzles, caveats, leakage and duplicate structures; string matches are review triggers, not semantic judgments. Compare claims to locked text (allow necessary grammatical embedding; review semantic equivalence). Scan `world_gold`, `pretest_accepted_answers` and curated equivalents including claim spans, distinguishing aligned source exposure, locked conflicting claim exposure and accidental leakage elsewhere.

Add v2 checks: target level and count agree (D0=0, D1=1, initial D2=2), operation arrays and both chains have the expected length and types, IDs and level records are unique, selected bundle/gold is preserved, group-shared slots and frozen belief module match, and exceptions are explicitly logged. Code can verify shapes and textual invariants; it cannot prove that an operation is necessary, that an intermediate result is logically correct, or that a belief is plausible.

**Semantic review:** Draft a separate standardized evaluation rubric with anchored scores and tentative acceptance thresholds. Include naturalness, belief plausibility (especially implicit conflicting), goal and belief dependency, action plausibility, gold validity/determinacy, reasoning level and operation necessity/connectivity, branch comparability, auxiliary burden, cross-level matching and shortcuts/leakage. Review isolated implicit stories before exposing explicit counterparts or golds where feasible; inspect paired families and groups for structural consistency separately. Do not use model evaluation accuracy to select easy/hard items. Q0 results belong to later evaluation, not candidate generation; Q0 does not establish the character's prior knowledge.

**Independent reasoning-demand classification.** Before revealing the intended reasoning-demand level or the generator's reasoning chain, ask each judge to independently examine the story and Q2, identify the necessary auxiliary reasoning operations, and classify the item as D0, D1, or D2 using the definitions and counting rules in A4.1. Assess both aligned and conflicting branches. For D2, verify that a subsequent operation depends on an intermediate result from a previous operation. Compare the judges' classifications with the intended level and record their agreement. Any mismatch or substantial disagreement should trigger researcher review and, where necessary, revision, reclassification, or rejection.

Use several independent LLM judges from different model families with the same rubric; preferably include models other than the generator. Record scores, reasons, criterion-level and overall agreement, versions and settings. Establish thresholds and aggregation after a small development trial and before batch filtering. Initially accept only when required hard criteria are satisfied and soft criteria meet thresholds; send substantive disagreements and flagged risks to researcher review. Reject or revise invalid families, then rerun checks. Retain or reject all four conditions together. Preserve siblings that are individually valid, and report matched coverage. External human annotation is optional, subject to funding and availability; if feasible, it can serve as further verification or a primary review method agreed with the supervisor. Judge agreement is not proof of validity.

**Important Q3 interpretation:** With aligned source information, the true answer is necessarily present in the story. Do **not** claim that aligned-condition Q3 independently isolates retained parametric knowledge; focus any such retention inference on conditions without independent true-answer leakage, cross-referenced to story-free Q0. Preserve all versions and leakage flags in analysis metadata.

**Prompt separation and caching:** Send `generator_model_prompt_v2.md` (the model-facing instructions), current mode-specific schema, optional reviewed demonstration projections, and current locked fact/slots/bundle. Stable instructions precede changing inputs. Log prompt, schema, demonstration IDs, selection rule, seed, model/provider/settings and generation attempts. Never send Part B, unreviewed examples or the v1.1 researcher-only worked example in routine requests. See B5 for demonstration handling.

**Exports:** Q0: exactly one story-free pretest per `fact_id` per evaluated model, drawn from the knowledge pool. Q1–Q3: one independent fresh evaluation request per `(family_id, condition, question_type)` containing that story plus that question, **without** answer keys. Test Q1/Q3 separately at each level when the story differs, even if question text and gold match. Deduplicate only byte-identical evaluation inputs with a logged mapping. Store proposed/validated gold separately, attach validation status, provenance, group/level metadata, generator version and run-level allocation seed. Do not expose internal risk notes or target answers to the evaluated model.

## B5. Matched bundle contract and few-shot demonstrations — researcher only

### Proposed v2 record structure

The following field names and record shapes are a **draft implementation contract**, not a completed JSON Schema. Keep existing v1.1 fields unless explicitly replaced. `reasoning_structure` is superseded for new items by the level, ordered operation types/count and two branch-specific chains; preserve it in historical records. Caller-owned metadata (group/family IDs, seeds, versions, validation decisions) is attached by code.

| Record | Required content |
|---|---|
| Locked fact | Existing fact record: fact ID, knowledge category, world fact, locked claims, Q0, golds, qualifications and sources. |
| Matched bundle group | Fact ID, primary action type, shared goal/context, one record per requested level; each record contains status, bundle ID, goal/task, constraints, intended action type, Q2 golds, belief-to-action rule, level and operation metadata, matching notes and risk fields; failed levels include a reason. |
| Generated family | Existing A7 renderable backbone/claims/propositions/Q1–Q3/golds/variants/slots; selected bundle ID, level, operation metadata and risk fields. |
| Judge record | Candidate ID/version, judge identity, rubric version, criterion scores/labels/reasons, overall decision and review flags; stored separately from generator output. |

**Illustrative operation metadata only (not an approved demonstration or complete family):**

```json
{
  "reasoning_demand": "D2",
  "action_type": "A2",
  "auxiliary_operation_count": 2,
  "auxiliary_operation_types": ["quantity_aggregation", "capacity_allocation"],
  "reasoning_chain_aligned": [
    {"operation_type": "quantity_aggregation", "input": "5 and 4 plant photographs", "output": "9 photographs"},
    {"operation_type": "capacity_allocation", "input": "9 photographs; at most 4 per page", "output": "3 pages"}
  ],
  "reasoning_chain_conflicting": [
    {"operation_type": "quantity_aggregation", "input": "5 and 4 plant photographs plus 5 mushroom photographs under the agent's belief", "output": "14 photographs"},
    {"operation_type": "capacity_allocation", "input": "14 photographs; at most 4 per page", "output": "4 pages"}
  ],
  "belief_to_action_rule": "Reserve the minimum pages needed for the photographs the agent classifies as plants.",
  "matching_notes": "Illustrative extension of quantity aggregation at D1; not a validated family."
}
```

For D0, the operation lists and both chains are empty; the basic belief-to-action rule is still required. D1 has one operation and D2 has two in this pilot. The example is a structural illustration derived from the previous mushroom design; it has not been checked as a complete story, so **do not send it as an approved few-shot example**. In a real demonstration, inspect both branch golds, the entire four-condition family, and the D0/D1/D2 relationship. Avoid old examples that merely reproduce Q1 or depend on default behavior.

### Build and use one reviewed demonstration pool

1. Select 2–3 suitable facts from the old pilot as starting points (e.g., mushrooms, German Unity Day, thermal expansion). Rework them using v2 rather than blindly copying prior items. Construct related bundles for D0/D1/D2; generate backbones and render the four conditions. Researcher-check each bundle and rendered family under v2, including both golds, source acceptance, matching, necessary operations and naturalness. Keep only approved examples in the demonstration pool; these are not necessarily external-human validated.
2. Save one versioned pool, e.g., `generation_demos_v1.jsonl`, containing locked fact, assigned slots, matched bundle group, complete selected bundles and reviewed family records, reviewer decision/version and provenance. Store examples separately from the guideline and model prompt. Prefer varied knowledge, action, operation and template structures rather than repeated numeric examples.
3. For `propose_bundles`, supply reviewed **input → bundle-group output** projections showing D0–D2 and branch reasoning; do not include full stories. For `generate_family`, supply reviewed **selected bundle + shared context + slots → renderable family output** projections appropriate to the requested level. Use a small fixed subset initially (e.g., two or three groups for proposals, and two or three relevant, diverse family examples for story generation); log the actual IDs. Exact counts are development choices, not validated optima.
4. Keep demonstration facts separate from new development and target facts. Do not expose demonstrations, gold, reasoning metadata or validation instructions to evaluated models. Do not add newly generated examples to the approved pool without review and versioning.

### Small-scale development trial

Before the 40-fact run, try 3–5 new facts (the current development trial uses four) not used in demonstrations. Compare the same v2 instructions with and without examples, keeping facts, slots, generation budget and settings fixed where feasible. Compare first-pass quality, target-level compliance, structural diversity, failure reasons and editing effort using the same preliminary rubric, with generation setting hidden from reviewers where practical. This is a feasibility check, not a powered study. Refine the instructions and examples; freeze versions and acceptance rules before a separate target batch. If resources are limited, manual API trials are sufficient initially. If development facts are reused, mark them explicitly rather than presenting them as unseen.

### Report generation and filtering outcomes

Record planned fact–level slots, successfully generated families, automatic pass counts, semantic pass counts, first-pass acceptances, revisions/retries, final retained families and reasons for rejection. Report separately for D0/D1/D2. Use initial candidates as the denominator for first-pass filtering rate and planned slots for overall generation yield; also report failures to generate and conditional stage pass rates. Do not silently exclude failed attempts or count revisions as initial successes. Report the number of facts with zero, one, two and three retained levels; report action/template/category coverage and exceptions. Compare levels within matched facts where feasible; repeated families from one fact are not independent knowledge observations. Treat mismatched action types as potential confounds.

### Methodological references (researcher only)

- Trivedi et al. (2022), [MuSiQue](https://aclanthology.org/2022.tacl-1.31/): connected reasoning through composition; inspiration for dependency checks, not a validated definition of ToM reasoning levels.
- Wang et al. (2023), [Self-Instruct](https://aclanthology.org/2023.acl-long.754/): seed examples and filtering generated material; this project generates evaluation stimuli, not fine-tuning data.
- Verga et al. (2024), [Replacing Judges with Juries](https://arxiv.org/abs/2404.18796): motivates diverse judge panels; does not establish reliability for this particular task.

## B6. Versioning and rollout checklist

1. Save `generator_guideline_v2.md` and `generator_model_prompt_v2.md` as new versions. Preserve v1.1 and existing pilot records.
2. Agree on the operation counting grain, review candidate D0–D2 groups and prepare the separate demonstration pool and rubric. Do not treat the illustrative metadata in B5 as reviewed material.
3. Try a small manual generation run before changing the entire pipeline. Review failures and refine the model-facing instructions. Record any change in operation vocabulary, length limit or open-response policy; the six templates and original open-response policy remain unchanged for now.
4. Implement versioned group/level input contracts, mode-specific schemas, demonstration projections, group-level slot allocation and deterministic rendering tests. Add tests for missing levels, shared-context preservation, count/type consistency, and failure/status handling. Run offline tests before paid API runs.
5. Develop and trial the rubric and independent LLM judges. Finalize thresholds and review rules before batch screening; pursue external human annotation only if feasible. Do not label automated agreement as human confirmation.
6. Lock the 40 candidate facts and compatible assignments (aim for eight facts per action type). Generate and filter candidate families; log all attempts, changes and rejection reasons. Preserve source and final records.
7. Export independent Q0–Q3 requests with gold separate; evaluate a wider range of LLMs after material validation. Record model/provider/settings, dataset version and provenance. Keep secrets out of prompts, data and commits.

**Design boundary:** v2 retains the four knowledge categories, six templates, B1–B6 belief cues, A1–A5 action types, 2 × 2 within-family conditions, and Q0–Q3. D0–D2 is a new structural manipulation, not an empirically established difficulty scale or a measure of pure ToM capacity. Matched non-ToM controls and access/no-access manipulations are deferred. Human annotation, final rubric thresholds, demonstration contents and schema implementation remain open.
