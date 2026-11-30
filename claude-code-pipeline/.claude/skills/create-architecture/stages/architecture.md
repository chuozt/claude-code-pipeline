# Stage `arch` — the master architecture document

Output: `design/dev-system/dev-architecture.md` — the blueprint that translates the GDDs into
modules, ownership, data flow and contracts, written before any code. Shared rules are in
`../SKILL.md`.

**Reason as the technical director** throughout this stage: own the high-level technical
decisions, weigh risk against the pinned engine version, and never let a convenient structure
hide an uncovered requirement. (The skill no longer runs under the `technical-director` agent,
because the map and design stages do not; the role is taken here.)

**Start writing after reading.** A0 is one reading pass; then write, in a few large edits per
section. An agent that only reads until its turn limit has produced nothing.

Focus areas: `full` (default) runs A0–A8. `layers` → A0 + A1 · `data-flow` → A0 + A3 ·
`api-boundaries` → A0 + A4 · `adr-audit` → A0 + A5; each writes only its own section of the
document.

## A0. Load the context

**a. Engine.** Read `docs/engine-reference/[engine]/`: `VERSION.md` (engine, version, LLM
cutoff, post-cutoff risk levels), `breaking-changes.md` (HIGH and MEDIUM), `deprecated-apis.md`,
`current-best-practices.md`, every file in `modules/`. No engine configured → stop:
> "The stack is not filled in yet. Fill `CLAUDE.md` §1 and `project_setup.md` §1 first
> (`/project-overview` drafts them). Architecture cannot be written without the exact Unity
> version and stack."

**b. Design.** `design/gdd/gd-game-concept.md` (pillars, genre, core loop — if it exists in tab
mode), the index (systems, dependencies, tiers, organisation header),
`.claude/docs/technical-preferences.md` (naming, performance budgets, allowed libraries,
forbidden patterns), and **every GDD** (`../SKILL.md` §3 scan). From each GDD extract its
technical requirements: data structures the rules imply; performance constraints stated or
implied; engine capabilities required; cross-system communication (what talks to what, how);
state that must persist; threading or timing requirements.

Tab mode: each out-of-scope tab goes to the architecture's Open Questions as *"not covered:
[tab] — owner: developer + game designer"*, so the coverage is never mistaken for the whole game.

Build the **Technical Requirements Baseline** — every requirement, numbered `TR-[gdd-slug]-[NNN]`:

```
## Technical Requirements Baseline
Extracted from [N] GDDs | [X] total requirements

| Req ID | GDD | System | Requirement | Domain |
|--------|-----|--------|-------------|--------|
| TR-combat-001 | combat.md | Combat | Hitbox detection per-frame | Physics |
```

No requirement may be left without an architectural decision supporting it by the end.

**c. Existing decisions.** Read what `design/dev-system/` already decides: `adr/adr-*.md` (list
each with its domain) and an existing `dev-architecture.md` — which is **updated**, not replaced.

**d. Knowledge gap inventory.** Present:

```
## Engine Knowledge Gap Inventory
Engine: [name + version]
LLM Training Covers: up to approximately [version]
Post-Cutoff Versions: [list]

### HIGH RISK Domains (must verify against engine reference before deciding)
- [Domain]: [Key changes]
### MEDIUM RISK Domains (verify key APIs)
### LOW RISK Domains (in training data, likely reliable)
### Systems from GDD that touch HIGH/MEDIUM risk domains:
- [GDD system name] → [domain] → [risk level]
```

Ask: "This inventory identifies [N] systems in HIGH RISK engine domains. Shall I continue
building the architecture with these warnings flagged throughout?"

## A1. System layer map

Assign every system of the index to a layer:

```
PRESENTATION   UI, HUD, menus, VFX, audio
FEATURE        gameplay systems, AI, quests
CORE           physics, input, combat, movement
FOUNDATION     engine integration, save/load, scene management, event bus
PLATFORM       OS, hardware, engine API surface
```

For each: which layer, its module boundaries, what it owns exclusively (data, state,
behaviour). **Engine check**: flag every Core and Foundation system that touches a HIGH or
MEDIUM risk domain, with the engine-reference excerpt inline. Present, get approval, write the
layer map to the file at once.

## A2. Module ownership

Per module: **Owns** (data and state it alone is responsible for) · **Exposes** (what others
may read or call) · **Consumes** (what it reads from others) · **Engine APIs used** (the
specific classes and calls, with version and risk level). One table per layer, then an ASCII
dependency diagram. **Engine check**: verify every engine API against its module reference;
flag post-cutoff ones:

```
⚠️  [ClassName.method()] — Unity <version> (post-cutoff, HIGH risk)
    Verified against: the matching `.claude/kb/` document, or an `mcp__unity-api__*` lookup
    Behaviour confirmed: [yes / NEEDS VERIFICATION]
```

Approval before writing.

## A3. Data flow

At least these scenarios: (1) **frame update** — input → core systems → state → rendering;
(2) **event path** — how systems communicate without tight coupling; (3) **save/load** — what
is serialised, which module owns it; (4) **initialisation order**. For each flow: the data, the
producer and the consumer, whether it is a synchronous call, an event or shared state, and any
thread-boundary crossing. ASCII sequence diagrams where they help. Approval per scenario.

## A4. API boundaries

For each boundary between modules: the interface exposed, its entry points (methods, events,
properties), the invariants callers must respect, the guarantees the module gives. Write it in
the project's language (technical preferences) or pseudocode — these are the contracts
programmers implement against. **Engine check**: flag every engine-specific type in an
interface (`MonoBehaviour`, `ScriptableObject`, `Awaitable`, …) with its version, and verify it
exists unchanged in the target version.

## A5. ADR audit and traceability

**Quality**, per existing ADR: Engine Compatibility section? engine version recorded?
post-cutoff APIs flagged? "GDD Requirements Addressed" section? conflict with the layers and
ownership above? still valid for the pinned version?

| ADR | Engine Compat | Version | GDD Linkage | Conflicts | Valid |
|-----|--------------|---------|-------------|-----------|-------|

**Traceability**: map every baseline requirement to the ADR whose "GDD Requirements Addressed"
or decision text covers it.

| Req ID | Requirement | ADR Coverage | Status |
|--------|-------------|--------------|--------|
| TR-combat-002 | Combo state machine | — | ❌ GAP |

Count covered and gaps. Every gap, and every decision made in A1–A4 without an ADR, is a
**Required New ADR**, grouped by layer, Foundation first ("must create before any coding"):
`/architecture-decision [title]` → covers: TR-[id], TR-[id].

## A6. Missing ADR list, by priority

- **Must have before coding starts** — Foundation and Core decisions (scene loading strategy,
  event bus or direct events, …).
- **Should have before the relevant system is built** (a serialisation format, …).
- **Can defer to implementation**.

## A7. Write the document

Sections are written as they are approved (A1–A6); A7 completes the file. Ask: "May I write
the master architecture document to `design/dev-system/dev-architecture.md`?" Structure:

```markdown
# [Game Name] — Master Architecture

## Document Status
- Version: [N]
- Last Updated: [date]
- Engine: [name + version]
- GDDs Covered: [list]
- ADRs Referenced: [list]

## Engine Knowledge Gap Summary   <- condensed from A0d
## System Layer Map               <- A1
## Module Ownership               <- A2
## Data Flow                      <- A3
## API Boundaries                 <- A4
## ADR Audit                      <- A5
## Required ADRs                  <- A6
## Architecture Principles        <- 3-5 principles governing every technical decision,
                                     derived from the concept, the GDDs and the preferences
## Open Questions                 <- deferred decisions; resolve before the layer is built
```

## A8. Technical sign-off

1. **Self-review** as technical director: every baseline requirement is covered by a decision;
   every HIGH risk engine domain is addressed or is an open question; API boundaries are clean,
   minimal and implementable; Foundation-layer ADR gaps are resolved before implementation.
   Verdict: APPROVE, CONCERNS [list], or REJECT [blockers to resolve before coding starts].
2. Ask: "The architecture has been reviewed. How would you like to proceed?" — `Accept —
   proceed` / `Revise flagged items first` / `Discuss specific concerns`.
3. Ask: "May I update the Document Status section in `design/dev-system/dev-architecture.md`
   with the sign-off?" → `- Technical Sign-Off: [date] — APPROVED / APPROVED WITH CONDITIONS`.
4. Close: name the top three ADRs to write next (from A6); "The master architecture document
   is complete. Once all required ADRs are written, run `/architecture-review` to confirm
   nothing is left uncovered."; update session state. Next commands: `../SKILL.md` §10.

## Auto specifics

`../SKILL.md` §6 and `auto-mode.md` apply. Input: the system documents of the design stage.

- A0–A6 without prompts. Every layer, ownership, data-flow and API-boundary decision is
  written **`PROPOSED (auto)`** with the `TR-…` requirements that justify it. Where two
  reasonable designs exist, write both as an open question and propose one — never present one
  as the only option. Nothing is "decided".
- A7 writes with the Status banner (auto-mode §4). **An existing architecture is updated in
  place**: add a new version section (and bump `Version`), keep the old content.
- **A8 is not a sign-off.** Run the self-review, record its verdict as *advisory*, and write
  `Technical Sign-Off: PENDING — auto-proposed, requires developer sign-off`. Do not ask and do
  not mark APPROVED.
- Out-of-scope tabs go to Open Questions as "not covered" (A0b).
- Do not write ADR bodies or the control manifest. List the required ADRs (A6) and stop with
  the final report (auto-mode §9).
