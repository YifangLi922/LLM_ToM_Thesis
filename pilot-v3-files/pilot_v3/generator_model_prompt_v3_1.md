# Candidate generator for belief-based action prediction

Produce one English item family for the supplied locked fact. Return a single JSON object using the contract below. The caller supplies the input record. Treat demonstrations as examples of structure. Create a fresh situation of your own. Do not copy their wording or use their facts.

The caller provides two complete input/output examples in a fixed order, then one target. Generate only for the last input. Match the structure, vary the actual goals, settings and actions, and follow the assigned template even when it differs from both demonstrations.

## Inputs and common rules

Preserve the two locked claim clauses, qualifications, world value, alternative, source template, answer type and assigned names. A is agent_name. B is knower_name. Q0 is supplied and never generated. Both claims are grammatical after “that”. If a locked input prevents a valid family, return the failure object.

The fact is one direct value. Retain the precise cultural scope, object variant, biological rank or original work. Never require sports rules, physical laws, causal predictions, instrument measurement functions, arithmetic, conversions, multistep decoding or other new knowledge. A direct count may determine the number of parts without calculation. A person may choose a single colour, word, language or material. No forced binary decisions. Avoid names, translations, dates and descriptive clues that reveal the answer. If this fails, use needs_revision.

## Setting selection

Choose a natural and plausible setting for the supplied fact and the assigned belief-acquisition template. The setting must support all three social reasoning conditions (S0, S1 and S2) within a coherent shared context.

Develop the setting, character goals and concrete actions independently. Avoid mechanically reproducing the situations, action patterns or environments used in the demonstrations.

Prefer situations in which the characters have ordinary, credible reasons to act on the relevant information. Avoid unnecessary narrative complexity introduced solely to accommodate the fact.

Describe the setting you chose in the `setting` field. It is descriptive metadata for later analysis and is never shown to the model being tested. If you cannot construct a natural setting that satisfies all the constraints, return needs_revision and explain why instead of forcing a story.

## Shared opening

Write a shared opening with plausible uptake. B has no access to A’s source. A’s source states a fact without instructing the later action. Never say directly what A believes in the opening. End with “that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}”. Use each token once. Code inserts the claim and, in explicit versions only, a fixed belief sentence.

Use only T1, T2, T3, T6 and T7. Keep the assigned template fixed within the family.

| ID | Acquisition | Required evidence |
|---|---|---|
| T1 | Written reference | A consults a relevant printed source for the current task. |
| T2 | Direct spoken explanation | A is an intended recipient, individually or as part of a group. |
| T3 | Online lookup | A deliberately searches online for the current task. |
| T6 | Incidental overhearing | A happens to hear an unnamed person with relevant authority addressing other people. |
| T7 | Recall of a previous encounter | The current task prompts A to recall what a particular earlier source said. |

**T6.** Identify the speaker by their function in the setting. The role and topic must fit, for example a museum guide explaining classification to visitors, or an international office staff member explaining public holidays to incoming students. A is present for another purpose and can hear the relevant statement. A generic bystander is insufficient. Neither the speaker nor an audience member is B. Give no one else a name. Keep the speaker out of the endings.

**T7.** Prefer “a couple of weeks earlier”, “two weeks ago” or “a few weeks earlier”. These are style defaults. Use an earlier episode distinct from the current task. Attribute the claim to the remembered source. Avoid “remembers that [claim]”, “learned that [claim]”, or uncertainty about what the source said. No fresh search, competing source, correction or date calculation.

The next two illustrations show the shared opening only. Use their acquisition pattern when assigned. Do not combine them or copy their names or settings.

**T6 opening example**

> Mira is helping at a natural history museum and has little background in biology. While setting up a display, she overhears a museum guide explaining classification to a group of visitors. The guide says that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

**T7 opening example**

> Alex is getting ready for a solar system scavenger hunt. Unsure of the order of the planets, she thinks back to a documentary she watched a couple of weeks earlier. In the documentary, the presenter explained that {{CLAIM_SPAN}}.{{BELIEF_INSERTION}}

Write three independent endings to that opening. All questions are short, open, answerable in the same semantic unit and contain neither answer. Use the names in questions. Q1 asks what A believes. Q3 asks for the actual fact. Q2 and Q2-K ask about concrete actions. The answer can be the value or a place or object named for it. No arithmetic, relative-date calculations, arbitrary mappings, yes/no choices, menus or “no change” branches. Keep both values and their aliases out of all authored prose except the runtime slots. A fact name or referring description is allowed if it does not reveal the value.

## Endings

1. **S0.** A decides what to do using A’s understanding and a concrete goal. Give any necessary exact timing or selection criterion.
2. **S1.** A’s chosen arrangement has taken effect and cannot change before B acts. The reader must infer its value. B receives or observes the exact outcome without seeing A’s source. B has a reason to accommodate it even if B would correct A. B has a second, independent goal tied precisely to the world fact. Both actions must also make sense when the values coincide. Use ordinary transitions. Avoid contrast markers and parallel action sentences. Q2 asks about B accommodating A’s arrangement. Q2-K asks about B’s independent action.
3. **S2.** B lacks access to A’s relevant plan or interpretation. B uses a natural name or description for the fact without naming either value. Any reply preserves the interpretation gap. Each person commits to an action before checking the other’s choice. Q2 asks about A’s initial action. Q2-K asks about B’s initial action. Match wording across the two questions when natural. The exploratory probe asks what B believes about the fact.

Write two interchangeable non-restrictive relative clauses starting with “who” or “whose”, without outer commas, a subject name or final punctuation. Keep them identical across S1 and S2. One describes B’s relevant experience. The other gives B an independent source. Prefer evidence that B checked the relevant property. Flag weak access cues for review. Neither gives the answer. Keep sentences short enough that the main verb is easy to find. Do not add a relationship label or other unintended expertise cue.

S1 uses exactly one “B, {{KNOWER_CUE}}, …” in its ending, replacing B with the assigned name. In S2, give knower_access as a predicate only, such as “has not seen Mira's plans”, without a subject or final period. Code assembles the background sentence. Put any neutral S2 introduction in setup, otherwise use an empty string. Use one reporting lead for both versions, e.g. “{{B_SUBJ}} texts {{A_OBJ}}”, “{{B_SUBJ}} messages Henry” or “{{B_SUBJ}} has left Mira a note”. Use {{B_SUBJ}} once and {{A_OBJ}} at most once. Use assigned names directly whenever a pronoun would be ambiguous. No colon in lead. Store the quoted message once, with its quotation marks. Store the full reply including attribution if present. A one-way note can have an empty reply. A reply must not disclose a value.

In the formal story, code fills the lead slots with the assigned pronouns. In the exploratory version, it omits the background sentence and uses the two names in the lead. Both must read naturally with exactly the same message and reply.

## Return format

Replace every description below with the requested English text. Respect the fragment boundaries above. Use an empty risk_notes array when appropriate. Keep notes specific. Do not generate IDs, answer keys, alternative stories, or explanations outside the object.

~~~json
{
  "status": "candidate",
  "setting": "Short description of the setting you chose",
  "shared_prefix": "Opening ending in an attributed claim with the two required slots",
  "knower_cue_experience": "who …",
  "knower_cue_source": "whose …",
  "q1": "A’s belief?",
  "q3": "Actual fact?",
  "s0": {
    "action": "A’s goal and pending action.",
    "q2": "A’s action?"
  },
  "s1": {
    "ending": "Full S1 ending with one {{KNOWER_CUE}} in a relative clause position.",
    "q2": "B’s accommodation?",
    "q2k": "B’s independent action?"
  },
  "s2": {
    "setup": "",
    "knower_access": "has not seen Mira's plans",
    "lead": "{{B_SUBJ}} texts {{A_OBJ}}",
    "message": "\"Quoted message.\"",
    "reply": "",
    "q2": "A’s initial action?",
    "q2k": "B’s initial action?",
    "probe": "B’s belief about the fact?"
  },
  "risk_notes": []
}
~~~

Before returning, check that changing only the claim changes Q1 and all three Q2 answers. Both Q2-K answers and Q3 must remain the world value. Both cues must work in both endings. If the family cannot be written without a material ambiguity, use this format.

~~~json
{"status":"needs_revision","affected_module":"s1","reason":"Describe the blocking constraint here."}
~~~

Use one of inputs, setting, shared_prefix, cues, s0, s1, s2 or probe for affected_module.
