# Evaluation Rubric v0.1 — Pilot 2 Material Validation

**Status:** Development draft. For material screening, not for scoring evaluated LLM responses. Use alongside the latest `generator_guideline_v2.md` and `generator_model_prompt_v2.md`.

## 1. Purpose and review units

Evaluate whether generated items are valid, sufficiently natural, and consistent with the intended experimental design. Apply the same rubric to zero-shot and few-shot candidates. Do not use evaluated-model accuracy, generation method, or a desired retention quota as a quality criterion.

A **family** contains four conditions at one reasoning-demand level: implicit aligned, explicit aligned, implicit conflicting, and explicit conflicting. Review individual stories, the paired family, and the matched D0–D2 knowledge group at their appropriate levels. One invalid condition requires revision or rejection of the family, not removal of that condition alone.

## 2. Preliminary checks (programmatic)

Before semantic review, check JSON/schema validity, locked fact IDs and claims, assigned slots, placeholders, deterministic four-condition rendering, shared Q1–Q3 wording, distinct aligned/conflicting Q2 golds, and fixed Q3 gold. Check the 110-word maximum for each implicit story (below 70 words is a warning), operation counts and chain fields, selected-bundle fidelity, and group matching metadata. Log generation failures separately. Lexical leakage scans and risk flags trigger review; they are not proof of semantic failure or success.

## 3. Evaluation criteria

For hard criteria (C1, C3, C4, C6, C7), use **Pass**, **Fail**, or **Unclear**. For C2 and C8, use the anchored three-point scales below or **Unclear** if a judgment cannot be made. C5 requires independent level classification. Give a brief item-specific reason and identify the affected condition(s) for every failure or uncertainty.

| ID | Criterion | Review question and rating anchors |
|---|---|---|
| C1 | Fact fidelity | **Pass:** Both claims preserve the locked meaning and scope; the conflicting claim remains false in the ordinary world of the story and is attributed to a source, not established as reality. **Fail:** The item changes a fact or qualifier, establishes the false claim as true, or introduces a correction or incompatible information. |
| C2 | Belief plausibility | **3:** Strong contextual support for the intended belief; source, exposure and reliance are credible. **2:** Some contrivance or prior-knowledge risk, but the intended belief is a reasonable inference. **1:** The intended belief is unsupported, contradicted, or seriously doubtful. Assess implicit stories in isolation; exposure alone is insufficient. An explicit sentence cannot repair an invalid implicit counterpart. |
| C3 | Belief–action dependency | **Pass:** Under the same goal and constraints, changing only the agent's belief changes the intended action; the task goal matters and Q2 requires a concrete action, not a restatement of Q1. **Fail:** Belief or goal is dispensable, or Q2 simply reproduces the target belief. |
| C4 | Gold answer validity and question clarity | **Pass:** Q1 concerns the named agent's belief; Q2 has a plausible, determinate action given that belief and the task; Q3 asks about the actual fact and has the fixed world gold. Accept semantically equivalent answers. **Fail:** A proposed gold is wrong, an equally defensible materially different answer exists, necessary information is missing, or a question is ambiguous. |
| C5 | Reasoning-demand compliance | Independently identify necessary auxiliary operations for each belief branch and classify it as D0, D1, D2, Other, or Unclear (Section 4). After blind classification, compare with the assigned level. Both branches must meet the same intended level; D2 requires connected, necessary operations. |
| C6 | Auxiliary reasoning control | **Pass:** Both branches use the same auxiliary operations and underlying rules, with comparable demands. Given the agent's belief, the remaining task is sufficiently constrained and straightforward; required background knowledge is provided or reasonably available to the agent. **Fail:** Branches require materially different procedures or burdens, unfamiliar formal systems, specialized reasoning or unspecified counterfactual mechanisms. |
| C7 | Shortcut and leakage avoidance | **Pass:** No substantial copying, default-state shortcut, unnecessary condition cue, hidden answer menu, explicit belief assertion in an implicit story, or accidental true-answer leakage in a conflicting story. Questions and golds prefer content-based short answers. **Fail:** The answer can be justified while bypassing the required belief or auxiliary operation, an unintended clue materially compromises the task, or a hard design constraint is violated. Flag unavoidable polarity answers and comparative-claim exposure for review. |
| C8 | Naturalness and coherence | **3:** Natural, coherent situation with a believable goal and meaningful task constraints. **2:** Somewhat contrived, but understandable and plausible in context. **1:** Clearly artificial, incoherent, or implausible; constraints appear to exist mainly to manufacture the answer. Minor stylistic imperfections alone do not justify a 1. |

**Q3 exception:** The aligned source necessarily provides the true fact. This is by design, not an accidental leakage failure. In conflicting stories, distinguish merely mentioning the true alternative in a comparative claim from independently revealing that it is correct. Flag the former for review and reject or revise the latter. Q0 is reviewed once at fact-locking time; it is not generated or scored here.

## 4. Independent reasoning-demand classification (C5)

Do not show judges the assigned level, proposed gold, operation list, generator's reasoning chain, or sibling levels before independent classification. Ask them to identify what must be derived to answer Q2, assuming the intended agent belief is used. Evaluate both aligned and conflicting branches separately, preferably using isolated explicit stories for this classification so that belief attribution is not counted. Assess implicit belief plausibility separately.

| Classification | Definition |
|---|---|
| D0 | No additional auxiliary operation; a meaningful goal-directed action follows directly from belief and context. |
| D1 | Exactly one necessary information transformation beyond basic belief application. |
| D2 | Two necessary, connected auxiliary operations for this pilot; the output of the first is required by the second. |
| Other | A determinate structure outside the target definitions (e.g., two unrelated operations or more than two). |
| Unclear | The task or counting boundary is ambiguous, or no unique reasoning structure is supported. |

Count task-level subgoals, not arithmetic symbols or model reasoning tokens. Do not count belief attribution, reading, basic classification or direct belief-to-action mapping. Repeated calculations for one subgoal count once. A new transformation can count even when its output is the final action parameter. Use R1 `quantity_aggregation`, R2 `temporal_transformation`, R3 `causal_consequence` (qualitative consequence inference), R4 `constraint_based_selection`, R5 `capacity_allocation`. R3 must derive a new expected state beyond the belief's immediate meaning; R4 must involve an additional meaningful constraint beyond direct action selection. Same-type operations count separately only for distinct dependent subgoals. Use other operation types only with researcher approval under the guideline.

For each counted operation, report its type, input, output, and necessity. For D2, identify the dependency. Check whether a simpler valid solution bypasses an intended operation. After recording independent judgments, reveal the assigned level and generator metadata for comparison. A mismatch requires review, not automatic relabeling.

## 5. Review procedure and preliminary decisions

1. **Independent story review:** Judges receive anonymous candidate IDs, isolated stories and questions, without generation-method labels or other judges' results. Record Q1/Q2 answers and belief/naturalness judgments before exposing the gold or explicit counterpart. Perform the blind C5 classification as specified above. These independent answers are diagnostic, not an automatic acceptance test.
2. **Family review:** Reveal locked facts, proposed golds, intended level, operation metadata and the four paired conditions. Check C1–C8, reconcile blind findings with intended design, and inspect condition comparability. Record substantive risks and suggested corrections. No judge should see another judge's judgments before submitting its own.
3. **Group review:** Check shared fact, agent, template, source, belief context, action type and task similarity across D0–D2. Prefer D2 to extend D1. Record meaningful deviations; allow justified exceptions and missing levels. Do not reject otherwise valid siblings solely because a triplet is incomplete.

Use several independent judges from different model families if available, preferably not solely the generator. Researcher review resolves substantive disagreements and flags. External human annotation is optional, subject to funding and availability. Judge agreement does not establish human-validated quality.

**Tentative decision rule (for development only):**

- **Accept:** All hard criteria pass, both independent C5 classifications match the assigned level after review, C2 and C8 are at least 2, and no unresolved substantive flags remain.
- **Review / Revise:** Any Unclear, substantive judge disagreement, polarity or leakage risk requiring review, or potentially repairable failure. A C2/C8 rating of 1 triggers review and must be resolved before acceptance.
- **Reject:** A fundamental failure cannot be repaired within the defined task and condition structure. Do not average hard failures away using high naturalness scores.

For an initial multi-judge implementation, unanimous compliance with the tentative rule can yield provisional acceptance; disagreements or failures go to researcher review. Do not use a fixed majority to override a substantive validity failure. Finalize aggregation and thresholds after development. Re-run relevant automatic and semantic checks after any revision and retain the original candidate and decision history.

## 6. Development comparison and reporting

Use the same four development facts, assigned slots, generator settings, schemas, budgets, selection rules and rubric in both methods. Hide generation-method labels during assessment. First inspect the original, unedited candidates; record generation and rendering failures as well as semantic failures. If the rubric is revised after inspecting the development set, apply the revised version to both original sets, not only to one method. Treat these results as exploratory; use unseen facts for any independent confirmation. Freeze the rubric, judge instructions and decision rules before the expanded 40-fact screening.

Report, separately for each method and D-level:

- First-pass accepted / planned family slots (12 per method overall); also report accepted / successfully rendered families, with denominators explicit. Report revised/final acceptance separately.
- Level compliance / classifiable generated families, with missing and unclear cases reported; both belief branches must meet the level.
- C2/C8 rating distributions, failure reasons per criterion, and complete D0–D2 groups / 4 facts. Report partial groups separately.
- Structural diversity (action type, operation sequence, answer format, near duplicates) and manual editing effort, using the same logging procedure for both methods.
- Judge agreement by criterion and on overall decisions before researcher adjudication; report raw agreement and sample sizes initially. Record judge IDs/versions, settings, rubric version, candidate ID, reasons, and final researcher decision. Do not present agreement as proof of validity.

This is a feasibility study, not a powered comparison. Do not infer pure ToM capacity from material quality or difficulty labels, and do not use tested-model performance to select materials. The current pilot does not include matched non-ToM controls.

