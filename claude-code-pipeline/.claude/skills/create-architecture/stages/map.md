# Stage `map` — the systems index

Output: `design/dev-system/dev-map-systems.md`, from the template
`.claude/docs/templates/systems-index.md`. Shared rules (source, paths, protocol, session state,
auto) are in `../SKILL.md`; this file holds only the steps.

## M0. Source and organisation — before enumerating anything

1. Look for the designer's workbook and list its tab names (`../SKILL.md` §4). No workbook and
   no readable sheet → **flat mode**: skip to M1.
2. Workbook found → ask once: "The designer's GDD has [N] tabs: [list]. Organise the developer
   docs **by tab** — one folder per tab — and design only the tabs I pick?" Options: `By tab — I
   choose the tabs` / `Flat — one doc per system (default behaviour)`.
3. **By tab** → ask which tabs are **in scope** (multi-select); every other tab is recorded as
   **out of scope** (not designed now, listed in the index so nobody assumes it is covered).
   Propose one **folder name per in-scope tab** and let the developer correct them in the same
   step. Rule: the tab name without its trailing ` - <owner>` suffix, with characters illegal in
   folder names (`/ \ : * ? " < > |`) replaced by `-` — `Mechanic Overview - <owner>` →
   `Mechanic Overview`, `UI/UX - <owner>` → `UI-UX`.
4. Keep for the index header (M5): `Organisation: by designer tab`, `Source workbook: <path>`
   (or the live-read line of `../SKILL.md` §4), `In scope: <tabs → folders>`, `Out of scope: <tabs>`.

Tab mode: main systems only, M2b skipped (`../SKILL.md` §3). Propose the list per tab; the
developer merges or splits it in M2c.

## M1. Read

- Required source per `../SKILL.md` §4 (concept in flat mode, workbook in tab mode).
- If they exist: `design/gdd/gd-game-pillars.md` (pillars constrain priority and scope); the
  index itself; `design/dev-system/**/dev-*.md` (which GDDs already exist).
- **Index already exists** → update, never recreate. Present its status and ask: "The systems
  index already exists with [N] systems ([M] designed, [K] not started). What would you like to
  do?" — `Update the index with new systems` / `Design the next undesigned system` (→ design
  stage, `next`) / `Review and revise priorities`.

## M2. Enumerate the systems

**a. Explicit systems.** Flat mode: scan the concept's Core Mechanics, Core Loop, Technical
Considerations and MVP Definition sections. Tab mode: each in-scope tab's top-level headings.

**b. Implicit systems — flat mode only.** For each explicit system, name the hidden systems it
implies and explain why each is needed. Pattern: "Inventory" implies item database, capacity
rules, inventory UI, item serialisation; "Combat" implies damage calculation, health, hit
detection, status effects, enemy AI, combat UI, death/respawn; "Progression" implies XP, unlock
tracking, progression UI and save data; "Multiplayer" implies networking, matchmaking, state
sync, anti-cheat; "Dialogue" implies dialogue trees, choice tracking, localisation hooks.

**c. Review.** Present the list by category — name, category, one-sentence description,
explicit or inferred — and ask: missing systems? combine or split any? any this game does not
need? Iterate until the developer approves the enumeration.

## M3. Map the dependencies

A system depends on another if it cannot function without it existing first.

1. List each system's dependencies: **input/output** (A produces data B needs), **structural**
   (A is the framework B plugs into), **UI** (every gameplay system has a UI that depends on it
   and is designed after it).
2. Sort into layers: **Foundation** (no dependencies) → **Core** (depends only on Foundation) →
   **Feature** → **Presentation** (UI and feedback) → **Polish** (meta, tutorials, analytics,
   accessibility).
3. Detect cycles; for each, propose a resolution (interface abstraction, designing both
   together, a contract between the two).
4. Present the layered list, highlighting cycles, **bottlenecks** (many dependents — high risk)
   and leaves (no dependents — can be designed late). Ask: "Does this dependency ordering look
   right? Any dependencies I'm missing or that should be removed?"

## M4. Priorities and design order

1. First assignment: **MVP** — the concept's "Required for MVP" systems plus their Foundation
   dependencies; **Vertical Slice** — needed for one complete area; **Alpha** — all remaining
   gameplay systems; **Full Vision** — polish, meta, nice-to-have.
2. Present a table with a **Why** per system and ask: "Do these priority assignments match your
   vision? Which systems should be higher or lower priority?" The Why mixes technical necessity
   with player experience ("required for the core loop — without it a placement decision has no
   consequence (Pillar 2)"). "X depends on Y" alone is not enough for a system that shapes what
   the player experiences.
3. Design order = dependency sort + tier: MVP Foundation → MVP Core → MVP Feature → Vertical
   Slice Foundation/Core → … This is the order GDDs are written in.

## M5. Write the index

1. Fill the template: enumeration table, dependency map, recommended design order, circular
   dependencies, high-risk systems, progress tracker (all "Not Started" unless a GDD exists).
   **Tab mode** adds: the header lines of M0, a `Tab` and a `Folder` column in the enumeration
   table, and an **Out of scope tabs** section.
2. Summarise: systems per category, MVP count, first three in the design order, high-risk items.
   Ask: "May I write the systems index to `design/dev-system/dev-map-systems.md`?"
3. Write on "yes"; update session state (Task: systems decomposition · Status: index created ·
   Next: design the system GDDs). **Verdict: COMPLETE**, or **BLOCKED** if the write was declined.
4. The index is updated again after each system is designed (the design stage does it).

## M6. Next

Ask: "Systems index is written. What would you like to do next?"

- `Design all [N] undesigned systems` → continue with the design stage, `all`.
- `Design just [first system in order]` → design stage, that system.
- `Ask technical-director to review the index first` — recommended on a new project: it catches
  scope problems, missing systems and bad boundaries before they are locked into many documents.
- `Stop here for this session`.

Do not build a system-by-system loop here: the design stage owns the queue.

## Auto specifics

- **Inputs**: a readable source and the in-scope tabs. `map auto` without `tabs=` asks once; a
  bare run defaults to every non-empty tab that is not a changelog (`../SKILL.md` §1). No
  workbook at all → flat mode from `gd-game-concept.md`.
- M0 without prompts: in-scope tabs as above, every other tab out of scope, folder names by the
  M0 rule.
- M2: main systems from each tab's top-level headings; names and boundaries are `[INFERRED]`,
  with the heading each came from. No implicit systems; skip M2c.
- M3: a dependency only where a tab states or clearly references it (quote it); otherwise
  `UNDEFINED`. A cycle is `UNCLEAR`, listed, not resolved.
- M4: `MVP` only if the tab says so; otherwise priority is `UNDEFINED`. Design order =
  dependency order.
- M5: write without asking, Status `Auto-drafted — NOT reviewed`. An existing index is updated
  in place — new rows, new header lines, old rows and their statuses kept.
- M6 does not ask: print the report; with `chain` (or a bare run) continue with the design stage.
