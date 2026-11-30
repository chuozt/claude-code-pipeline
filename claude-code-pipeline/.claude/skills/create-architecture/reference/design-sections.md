# Design stage — per-section guidance

Read in interactive `design` runs only (`../stages/design.md` D4 points here). Each section runs
through the cycle of D4; the **designer-fact rule** is the one in D4. The headings are those of
`.claude/docs/templates/game-design-document.md`.

---

## Section A: Overview

**Goal**: One paragraph a stranger could read and understand.

**Draft it directly — no framing widget.** Write it from the systems index entry, the
concept doc and the designer facts: what the system is in one sentence, how the player meets
it (active / passive / automatic), and what the game loses without it. Foundation/
Infrastructure systems get a technical framing. If an ADR in `design/dev-system/adr/adr-*.md`
names this system, cite it. The developer corrects the draft in the normal approval step.

**Cross-reference**: Check that the description aligns with how the systems index
describes it. Flag discrepancies.

**Design vs. implementation boundary**: Overview questions must stay at the behavior
level — what the system *does*, not *how it is built*. If implementation questions
arise during the Overview (e.g., "Should this use an Autoload singleton or a signal
bus?"), note them as "→ becomes an ADR" and move on. Implementation patterns belong
in `/architecture-decision`, not the GDD. The GDD describes behavior; the ADR
describes the technical approach used to achieve it.

---

## Section B: Player Feeling

**Goal**: The emotional target — what the player should *feel* — taken from the docs, not
invented in this session.

**No questions, no agent.** Fill this section from what already exists:

1. Foundation/Infrastructure layer → write `N/A — infrastructure; players feel what it
   enables: [the systems it serves]`.
2. Otherwise, find the pillar or core-feeling line in `design/gdd/gd-game-concept.md` (or
   `gd-game-pillars.md`) that this system serves, and **quote it** with its source.
3. Nothing in the docs fits → write `UNDEFINED` and add an Open Question: "Player Feeling
   for [system] — owner: game designer". Never write a feeling yourself.

Show the result with the Section A draft; it needs no approval step of its own.

---

## Section C: Detailed Design (Core Rules, States, Interactions)

**Goal**: Unambiguous specification a programmer could implement without questions.

This is usually the largest section. Break it into sub-sections:

1. **Core Rules**: The fundamental mechanics. Use numbered rules for sequential
   processes, bullets for properties.
2. **States and Transitions**: If the system has states, map every state and
   every valid transition. Use a table.
3. **Interactions with Other Systems**: For each dependency (upstream and downstream),
   specify what data flows in, what flows out, and who owns the interface.

**Draft first, then ask.** Build the rules from the designer facts, then ask the developer
only technical questions:
- Is this step-by-step flow what the code must do?
- Is the state/transition table complete — any state or transition missing?
- For each interface: what data goes in and out, and which side owns it?

A rule the designer's docs do not settle → the designer-fact rule (D4): a working rule marked
`[PLACEHOLDER]` if the developer supplies one, otherwise `UNDEFINED`, and an Open Question.

**Cross-reference**: For each interaction listed, verify it matches what the
dependency GDD specifies. If a dependency defines a value or formula and this
system expects something different, flag the conflict.

---

## Section D: Formulas

**Goal**: Every mathematical formula, with variables defined, ranges specified,
and edge cases noted.

**Completion Steering — always begin each formula with this exact structure:**

```
The [formula_name] formula is defined as:

`[formula_name] = [expression]`

**Variables:**
| Variable | Symbol | Type | Range | Description |
|----------|--------|------|-------|-------------|
| [name] | [sym] | float/int | [min–max] | [what it represents] |

**Output Range:** [min] to [max] under normal play; [behaviour at extremes]
**Example:** [worked example with real numbers]
```

Do NOT write `[Formula TBD]` or describe a formula in prose without the variable
table. A formula without defined variables cannot be implemented without guesswork.

**The developer writes the structure; the numbers come from the designer.** Derive the
calculations the rules in Section C require — the expression, each variable and its type.
For every **value** (a constant, a range, a curve's shape) apply the designer-fact rule (D4):

| Case | What goes in the GDD |
|---|---|
| Value in the designer's docs | the value + its source, confirmed by the developer |
| Not in the docs, developer gives a working value | the value marked `[PLACEHOLDER]` + an Open Question for the designer |
| Neither | `UNDEFINED` in the Range column + an Open Question |

The only question for the developer is: *"Is this the calculation the code must do?"* Never
ask about scaling shape or output ranges per game stage — those are balance decisions.
Every variable that is a value, not a computed input, becomes a Tuning Knob (Section G).

**Cross-reference**: If a dependency GDD defines a formula whose output feeds into
this system, reference it explicitly. Don't reinvent — connect.

---

## Section E: Edge Cases

**Goal**: Explicitly handle unusual situations so they don't become bugs.

**Completion Steering — format each edge case as:**
- **If [condition]**: [exact outcome]. [rationale if non-obvious]

Example (adapt terminology to the game's domain):
- **If [resource] reaches 0 while [protective condition] is active**: hold at minimum until condition ends, then apply consequence.
- **If two [triggers/events] fire simultaneously**: resolve in [defined priority order]; ties use [defined tiebreak rule].

Do NOT write vague entries like "handle appropriately" — each must name the exact
condition and the exact resolution. An edge case without a resolution is an open
design question, not a specification.

**List them yourself, the developer ticks.** From Sections C and D, list the candidates:
every value at zero, at its maximum, out of range; two rules or events firing in the same
frame; a dependency missing or not ready. Give each a resolution — from the designer facts
when they settle it, otherwise the safe technical default (clamp, ignore, queue) marked
`[PLACEHOLDER]`. Present them as one list; the developer keeps, edits or drops each.

**Cross-reference**: Check edge cases against dependency GDDs. If a dependency
defines a floor, cap, or resolution rule that this system could violate, flag it.

---

## Section F: Dependencies

**Goal**: Map every system connection with direction and nature.

This section is partially pre-filled from the context gathering phase. Present the
known dependencies from the systems index and ask:
- Are there dependencies I'm missing?
- For each dependency, what's the specific data interface?
- Which dependencies are hard (system cannot function without it) vs. soft
  (enhanced by it but works without it)?

**Cross-reference**: This section must be bidirectionally consistent. If this system
lists "depends on Combat", then the Combat GDD should list "depended on by [this
system]". Flag any one-directional dependencies for correction.

---

## Section G: Tuning Knobs

**Goal**: Every designer-adjustable value, exposed as config so the designer tunes it later
without a code change.

**Derive, do not ask.** One knob per value-variable from Section D, plus any value the rules
in Section C use. For each:

| Knob | Config field | Default | Source | Safe range |
|---|---|---|---|---|
| [name] | `[ScriptableObject].[field]` | [value] | [designer doc `file:line`] / `[PLACEHOLDER]` / `UNDEFINED` | [from the docs, or `UNDEFINED`] |

Every `[PLACEHOLDER]` default and `UNDEFINED` range gets an Open Question for the designer.
Never ask the developer what breaks when a knob is too high or too low — that is the
designer's call, made later in the config.

**Cross-reference**: If a dependency GDD lists tuning knobs that affect this system,
reference them here. Don't create duplicate knobs — point to the source of truth.

---

## Section H: Acceptance Criteria

**Goal**: Testable conditions that prove the system works as designed.

**Completion Steering — format each criterion as Given-When-Then:**
- **GIVEN** [initial state], **WHEN** [action or trigger], **THEN** [measurable outcome]

Example (adapt terminology to the game's domain):
- **GIVEN** [initial state], **WHEN** [player action or system trigger], **THEN** [specific measurable outcome].
- **GIVEN** [a constraint is active], **WHEN** [player attempts an action], **THEN** [feedback shown and action result].

Include at least: one criterion per core rule from Section C, and one per formula
from Section D. Do NOT write "the system works as designed" — every criterion must
be independently verifiable by a QA tester without reading the GDD.

Before presenting, self-check that each criterion can be verified without reading the GDD
and that every core rule and formula has one. **One question for the developer:** the
performance budget this system gets on the reference device (frame time, memory) — or
`UNDEFINED` if the project has none yet (`project_setup.md` §1).

**Cross-reference**: Include criteria that verify cross-system interactions work,
not just this system in isolation.

---

## Optional Sections: Visual/Audio, UI Requirements, Open Questions

These sections are included in the template. Visual/Audio is **REQUIRED** for visual system categories — not optional. Determine the requirement level before asking:

**Visual/Audio is REQUIRED (mandatory — do not offer to skip) for these system categories:**
- Combat, damage, health
- UI systems (HUD, menus)
- Animation, character movement
- Visual effects, particles, shaders
- Character systems
- Dialogue, quests, lore
- Level/world systems

For required systems: list the **events that need feedback** (from Section C) and, for each,
what the code must expose (an event, a hook point) and the performance budget on the target
device (`project_setup.md` §1). Do NOT leave this section as `[To be designed]` for visual
systems. How each feedback looks or sounds is the artists' and designer's call — mark it
`UNDEFINED` rather than inventing it.

For **all other system categories** (Foundation/Infrastructure, Economy, AI/pathfinding, Camera/input), offer the optional sections after the required sections:

Use `AskUserQuestion`:
- "The 8 required sections are complete. Do you want to also define Visual/Audio
  requirements, UI requirements, or capture open questions?"
  - Options: "Yes, all three", "Just open questions", "Skip — I'll add these later"

For **Visual/Audio** (non-required systems): a brief note suffices at the GDD stage.

For **UI Requirements**: list the data each screen shows and the commands it sends.
After writing this section, check whether it contains real content (not just
`[To be designed]` or a note that this system has no UI). If it does have real
UI requirements, output this flag immediately:

> **📌 UX Flag — [System Name]**: This system has UI requirements. In Phase 4
> (Pre-Production), run `/ux-design` to create a UX spec for each screen or
> HUD element this system contributes to **before** writing epics. Stories that
> reference UI should cite `design/ux/[screen].md`, not the GDD directly.
>
> Note this in the systems index for this system if you update it.

For **Open Questions**: Capture anything that came up during design that wasn't
fully resolved. Each question should have an owner and target resolution date. **Always
written, never skipped** when the GDD holds any `[PLACEHOLDER]` or `UNDEFINED`: one row per
item, owner "game designer" — this list is how the designer picks the GDD up afterwards.

---

## Specialist agent routing

**Only on the developer's explicit request** (`../SKILL.md` §5). When the developer
asks for a second opinion on a section, this table says whom to spawn. An agent's proposal
of a number is still not a designer fact — it goes in as `[PLACEHOLDER]`.

| System Category | Primary Agent | Supporting Agent(s) |
|----------------|---------------|---------------------|
| **Foundation/Infrastructure** (event bus, save/load, scene mgmt, service locator) | `systems-designer` | `gameplay-programmer` (feasibility), `unity-specialist` (engine integration) |
| Combat, damage, health | `game-designer` | `systems-designer` (formulas), `gameplay-programmer` (enemy AI), `technical-artist` (hit feedback, VFX intent) |
| Economy, loot, crafting | `economy-designer` | `systems-designer` (curves), `game-designer` (loops) |
| Progression, XP, skills | `game-designer` | `systems-designer` (curves), `economy-designer` (sinks) |
| Dialogue, quests, lore | `game-designer` | `localization-lead` (string volume, text expansion) |
| UI systems (HUD, menus) | `game-designer` | `ux-designer` (flows), `ui-programmer` (feasibility), `technical-artist` (render/shader constraints) |
| Audio systems | `game-designer` | `sound-designer` (specs) |
| AI, pathfinding, behavior | `game-designer` | `gameplay-programmer` (implementation), `systems-designer` (scoring) |
| Level/world systems | `game-designer` | `systems-designer` (level data, constraints) |
| Camera, input, controls | `game-designer` | `ux-designer` (feel), `gameplay-programmer` (feasibility) |
| Animation, character movement | `game-designer` | `technical-artist` (rig/blend constraints), `gameplay-programmer` (feel) |
| Visual effects, particles, shaders | `game-designer` | `technical-artist` (performance budget, shader complexity), `systems-designer` (trigger/state integration) |
| Character systems (stats, archetypes) | `game-designer` | `systems-designer` (stat formulas) |

**When delegating via Task tool**:
- Provide: system name, game concept summary, dependency GDD excerpts, the specific
  section being worked on, and what question needs expert input
- The agent returns analysis/proposals to the main session
- The main session presents the agent's output to the user via `AskUserQuestion`
- The user decides; the main session writes to file
- Agents do NOT write to files directly — the main session owns all file writes
