# Stage `design` — one GDD per system

Output: `design/dev-system/[<Tab folder>/]dev-<system>.md` for each system (path resolved by
`../SKILL.md` §3), from the template `.claude/docs/templates/game-design-document.md`. Shared
rules are in `../SKILL.md`. Per-section guidance (Sections A–H, the optional sections, the
agent routing table) is in `../reference/design-sections.md` — read it in **interactive** runs
only.

## D1. Resolve the mode

No index → stop (`../SKILL.md` §2). Then:

- **All-systems** (no argument, or `all`). Build the **ordered queue**: every in-scope system
  with status "Not Started" or equivalent, in the index's design order. A queue recorded in
  session state as in progress is resumed instead (`../SKILL.md` §9). Present it:
  > "**Design queue (N systems, priority order):** 1. [name] ([priority]|[layer]) · 2. […] · …
  > I'll run the full section-by-section process for each, one after another, checking in with
  > you between systems. Start with **[first system]**?"

  `Yes — start the queue` / `Reorder or drop some systems first` (ask which, rebuild,
  re-confirm) / `Design just one system instead` (ask the name → single-system) / `Stop here`.
  Empty queue → "All systems in the index are already designed or in review — nothing to queue"
  and stop (stage detection then moves on to `arch`).
- **Single-system** (`<system>`, or `next` = first undesigned in design order). Only that
  system; no queue, no auto-advance.
- **Retrofit** (`retrofit <path>`, or a path to an existing `.md` under `design/dev-system/`).
  Always one file.
  1. Read the GDD. Find which of the 8 required sections exist — Overview, Player Feeling,
     Detailed Design, Formulas, Edge Cases, Dependencies, Tuning Knobs, Acceptance Criteria —
     and which hold only a placeholder (`[To be designed]`, blank, a single line, obviously
     incomplete).
  2. Present `## Retrofit: [System]` with the file, "Sections already written (will not be
     touched)" ✓ and "Missing or incomplete sections (will be authored)" ✗ with *missing* /
     *placeholder only*.
  3. Ask: "Shall I fill the [N] missing sections? I will not modify any existing content."
  4. Yes → D2 as normal, skip D3, and in D4 run the cycle only for the missing sections.
     **Never overwrite existing section content**: Edit only placeholders and empty bodies.

## D2. Gather context — before asking anything

**a. Required.** The designer's source (`../SKILL.md` §4). The index; find the target system —
not listed → "[system] is not in the systems index. Would you like to add it, or design it as
an off-index system?" `design/registry/entities.yaml` if it exists: entries referenced by or
relevant to this system (grep `referenced_by.*[system]` and `source.*[system]`) are **known
facts** this GDD must not contradict. `docs/consistency-failures.md` if it exists: entries whose
Domain matches this system's category are "Past failure patterns".

**b. Dependencies.** From the index: upstream (systems this one depends on) and downstream
(systems depending on it). Read each one's GDD if it exists and keep: the interfaces (what data
flows between them), formulas that use this system's outputs, edge cases that assume its
behaviour, tuning knobs that feed it.

**c. Optional.** `design/gdd/gd-game-pillars.md`; the system's own GDD if it exists (resume,
do not restart); thematically related GDDs even when not a formal dependency.

**d. Designer facts.** Search the designer's docs in the order of `../SKILL.md` §4 for
everything about this system — rules, numbers, ranges, edge cases, intent. Hold each hit as a
**designer fact**: the value or rule plus its source.

**e. Context summary** (interactive):

> **Designing: [System Name]**
> - Priority: [index] | Layer: [index]
> - Depends on / Depended on by: [lists, noting which have GDDs and which are undesigned]
> - Existing decisions to respect: [constraints from dependency GDDs]
> - Pillar alignment: [pillar(s) served]
> - **Known cross-system facts (registry):** [name]: [attribute]=[value] (owned by [GDD]) —
>   *locked: if this GDD needs a different value, surface the conflict before writing; never
>   silently use a different number.* Omit when no entry is relevant.
> - **Past failure patterns**: [from the reflexion log, if any]
> - **Designer facts**: [value or rule] — `[source]` · … or "none found in [paths searched]"

An undesigned upstream dependency → warn: "[dependency] doesn't have a GDD yet. We'll need to
make assumptions about its interface. Consider designing it first, or we can define the
expected contract and flag it as provisional."

**f. Technical feasibility brief.**

1. Map the system's category to an engine domain: combat/physics/collision → Physics ·
   rendering/VFX/shaders → Rendering · UI/HUD/menus → UI · audio → Audio · AI/pathfinding →
   Navigation / Scripting · animation → Animation · networking → Networking · input → Input ·
   save/load/data → Core · dialogue/quests → Scripting.
2. Read `.claude/docs/technical-preferences.md` (engine and version); if configured,
   `docs/engine-reference/[engine]/VERSION.md`, `modules/[domain].md`, the domain's entries in
   `breaking-changes.md`; and the ADRs in `design/dev-system/adr/adr-*.md` whose Engine
   Compatibility "Domain" matches.
3. Present `## Technical Feasibility Brief: [System]` — Engine, Domain, *Known Engine
   Capabilities (verified for [version])*, *Engine Constraints That Will Shape This Design*,
   *Knowledge Gaps (verify before committing — HIGH/MEDIUM risk)*, *Existing ADRs That Constrain
   This System* (or "None yet"). No engine reference → "The stack is not filled in yet —
   skipping the technical feasibility check. Fill `project_setup.md` §1 before moving to
   architecture."
4. Ask: "Any constraints to add before we begin, or shall we proceed with these noted?" —
   `Proceed with these noted` / `Add a constraint first` / `I need to check the engine docs —
   pause here`. Then: "Ready to start designing [system]?" — `Yes, let's go` / `Show me more
   context first` / `Design a dependency first`.

## D3. Create the skeleton

On confirmation, **immediately** create the file so incremental writes have a target. Take the
header block and section wording from the template; the skeleton holds exactly these headings,
each body `[To be designed]`: Overview · Player Feeling · Detailed Design (Core Rules / States
and Transitions / Interactions with Other Systems) · Formulas · Edge Cases · Dependencies ·
Tuning Knobs · Visual/Audio Requirements · UI Requirements · Acceptance Criteria · Open
Questions. (The template's Summary, Game Feel and Cross-References sections are not walked by
this stage; add them only if the developer asks.) Header values:

- `Status`: In Design
- `Author`: [developer] — design values from the designer's docs, `[PLACEHOLDER]` where none exist
- `Source tab` (tab mode only): [tab] — workbook `[path]`. Values in this document are quoted
  from that tab; add nothing the tab does not say without marking it `[PLACEHOLDER]`.

Ask: "May I create the skeleton file at `[resolved path]`?" The tab folder is created with it.
Update session state (Current section: Starting — skeleton created).

## D4. Section by section

**Developer-only.** The designer is never asked mid-session (`docs/team-workflow.md`).
Questions stay technical — flow, states, interfaces, what the code needs. Every **design
decision** (a rule's intent, a number, a range, a balance trade-off) follows the
**designer-fact rule**:

1. **Found in the designer's docs** → propose it with its source, e.g. *"`moveLimit = 25`
   (`gd-level-definition.md:48`)"*, and ask the developer to confirm.
2. **Not found** → the developer may enter a working value, written **`[PLACEHOLDER]`** in the
   GDD and in the config default, plus an Open Question "confirm [value] — owner: game
   designer". It makes the code run; it is not a design decision (`CLAUDE.md` §10). No working
   value → `UNDEFINED` plus the Open Question.
3. **Never** invent a number or a rule and present it as settled; never ask the developer taste
   questions ("what should it feel like?", "linear or logarithmic?").

Walk the sections in order (A–H, then the optional ones — `../reference/design-sections.md`).
**The cycle for each section:**

1. **Context** — what the section must contain, and the dependency-GDD decisions that constrain it.
2. **Questions** — `AskUserQuestion` for constrained ones, text for open-ended ones.
3. **Options** — only for **technical** choices (data shape, interface, state layout): 2–4
   approaches with pros and cons. A design choice is never offered as options.
4. **Decision** — the developer picks or gives direction.
5. **Draft** — in conversation text; flag provisional assumptions about undesigned dependencies.
6. **Approval** — in the **same response** as the draft, with `AskUserQuestion`, never plain
   text, never skipped: "Approve the [Section] section?" — `Approve — write it to file` /
   `Make changes — describe what to fix` / `Start over`. A draft without the widget leaves the
   developer at a blank prompt: a protocol violation.
7. **Write** — Edit the placeholder. Always include the section heading in `old_string`
   (`"## [Section]\n\n[To be designed]"`): the placeholder alone is not unique. Confirm the write.
8. **Registry conflict check** (Detailed Design and Formulas only) — compare every entity, item,
   formula and constant just written with the registry. A difference is surfaced **before the
   next section**: "Registry conflict: [name] is registered in [source GDD] as [registry value].
   This section just wrote [new value]. Which is correct?" A new name is a registry candidate (D5b).

After each section: session state (`../SKILL.md` §7) and the context check (§8).

## D5. After the last section

**a. Self-check.** Read the GDD back **from file**. All 8 required sections have real content;
formulas reference defined variables; edge cases have resolutions; dependencies list interfaces;
acceptance criteria are testable.

**b. Entity registry.** Scan the GDD for cross-system facts: named entities with stats, named
items with values, named formulas with variables and output range, constants used in more than
one place. Check each against `design/registry/entities.yaml` (`  - name: [candidate]`). Present
NEW and ALREADY REGISTERED (with ✅ where the value matches), then ask: "May I update
`design/registry/entities.yaml` with these [N] new entries and update `referenced_by` for the
existing entries?" Append and update `referenced_by` only; never change an existing value
without surfacing it as a conflict first.

**c. Design review — never here.** Present "**GDD Complete: [System]**" — sections written,
provisional assumptions, cross-system conflicts found — and direct the developer to a **fresh
session**: `/design-review [resolved path]`. Never run or offer `/design-review` inline: the
reviewer must not inherit the authoring context.

**d. Systems index.** Update the system's row — Status: `Approved` (review APPROVED) / `In
Review` (review NEEDS REVISION) / `Designed` (review skipped or "I'll review it myself first");
Design Doc: the path — and the Progress Tracker. Ask: "May I update the systems index at
`design/dev-system/dev-map-systems.md`?" Then session state: Task, Status, File, Sections (all
8), Next; all-systems mode also the queue with done / current / pending.

**e. Next.**

- **Single-system or retrofit**: ask "What's next?" — `Run /consistency-check` (this GDD's
  values against the others) / `Design another system` (a name, or the whole queue) / `Fix
  review findings` / `Run /review-all-gdds` (enough MVP systems designed) / `Stop here`.
- **All-systems**: advance the queue, do not ask an open "what's next".
  1. "**[System] done.** [K] of [N] in the queue complete. Remaining: [list]."
  2. Queue empty → suggest `/consistency-check` and `/review-all-gdds`, then continue with the
     `arch` stage once the MVP GDDs are reviewed (interactive: ask first).
  3. Systems remain → check in **once**, never silently: "Continue to **[next system]** ([K+1]
     of [N])?" — `Yes — continue the queue` (back to D2) / `Run /consistency-check first, then
     continue` / `Skip [next system] for now — do the one after` (move it to the end, re-ask) /
     `Stop the queue here for this session` (state is recorded; the same command resumes here).
     Skipping this check-in is the multi-system equivalent of skipping approval.

D2–D5 repeat once per system; running the whole index relaxes no single system's rigour.

## Auto specifics

Replaces the questions above; `../SKILL.md` §6 and `auto-mode.md` apply.

- **Queue**: every in-scope "Not Started" system, in design order, started at once. A system
  that already has a document is not redrafted; the report lists the older documents that were
  not re-read against the new source.
- **D2**: read the system's source tab (and `design/gdd/gd-*.md`); no context summary question,
  no feasibility prompts — the feasibility brief is written from facts only.
- **D3–D4**: create the skeleton with the Status banner (auto-mode §4) and the `Source tab`
  line, then for each section: draft from the source, every value cited and marked (auto-mode
  §3), write. No options, no approval. `[PLACEHOLDER]` is not used. Technical choices become
  rows of the open-questions file with their options and **no choice**. Acceptance Criteria are
  derived only from stated rules and marked `[INFERRED]`; no rules → `UNDEFINED`. Player Feeling
  is quoted or `UNDEFINED`.
- **Registry**: append new entries with their source. A value that conflicts with an existing
  entry is `UNCLEAR` in the document (both values quoted) — never overwritten, never chosen.
- **D5**: self-check only; index status `Auto-drafted`, never `Approved`; do not spawn
  `/design-review`. Advance the queue without asking.
- **Many systems — fan out.** Give one subagent each group of about 4–7 systems of the same
  tab(s). Each gets a written brief: the source (file or live text, the tab names), the resolved
  output paths, the template, the markers and banner of `auto-mode.md`, the credential rule, and
  **"write only your paths"**. Subagents do not touch the index, the registry, the
  open-questions file or session state: the **main session** assembles the open-questions file
  and sets the index statuses from what they return. A subagent that stops at a usage or turn
  limit is resumed, not restarted.
- **Open-questions file** (auto-mode §5): collect every `UNDEFINED` and `UNCLEAR` — including
  those that sit **only in a document body** (grep the documents for the markers), not just the
  rows of each Open Questions section.
- **Verification** (auto-mode §6) when the queue is empty. With no workbook file (source read
  live), the mechanical check cannot run: the independent re-read by fresh subagents stands in
  for it — say so in the verification file. A mismatch caused by a project file that changed
  during the run is **settled** (re-read the file, correct the quote, note it), not left as
  `UNCLEAR`.
- Then the final report; with `chain` (or a bare run) continue with the `arch` stage in auto.
