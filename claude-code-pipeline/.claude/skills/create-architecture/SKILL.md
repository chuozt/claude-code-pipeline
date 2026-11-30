---
name: create-architecture
model: claude-opus-5-5
effort: medium
description: "One pipeline from the game concept (or the designer's workbook) to the architecture, in three stages. map: break the game concept into its individual systems, map the dependencies between them, set the design order, and write the systems index that the GDDs follow. design: guided, section-by-section GDD authoring for every undesigned system in the systems index, back-to-back (or a single system, or a retrofit of an existing GDD). arch: the master architecture document — reads all GDDs, the systems index, existing ADRs and the engine reference, engine-version-aware, ends with the required ADR list. With no argument it detects the stage and runs the rest without questions (auto mode). Use when typing /create-architecture or saying 'what systems does this game need', 'break the concept down', 'systems list', 'write the system GDDs', 'design the next system', 'fill the gaps in this GDD', 'write the architecture', 'architecture blueprint'."
argument-hint: "[interactive | map [tabs=\"Tab A, Tab B\"] | design [all | <system> | next | retrofit <path>] | arch [full | layers | data-flow | api-boundaries | adr-audit]] [auto [chain]] — no argument = auto chain from the detected stage"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, AskUserQuestion, TodoWrite, Task
---

> **Coding rule — mandatory.** Every line of C# this skill writes, reviews, or proposes must follow `.claude/coding_convention.md` (Allman braces, §9 script layout, field order and naming, `GameDebug` instead of `Debug.Log`, no `{ get; private set; }`). Where any sample or advice below disagrees with that file, the convention wins.

# Create Architecture — map → design → arch

One skill, three stages, each with its own file. Read **only** the stage file you are running.

| Stage | Does | Writes | Steps |
|---|---|---|---|
| `map` | splits the concept / the designer's workbook tabs into systems, dependencies, priorities, design order | `design/dev-system/dev-map-systems.md` (the systems index) | `stages/map.md` |
| `design` | writes each system's GDD, section by section, for the whole queue of undesigned systems | `design/dev-system/[<Tab folder>/]dev-<system>.md` | `stages/design.md` (+ `reference/design-sections.md`, interactive only) |
| `arch` | turns the GDDs into the technical blueprint and the required ADR list | `design/dev-system/dev-architecture.md` | `stages/architecture.md` |

Distinct from `/architecture-decision`: an ADR records one decision; the `arch` stage writes the
whole-system blueprint that gives ADRs their context. The architecture must exist before sprint
planning.

---

## 1. Arguments

| Command | Runs |
|---|---|
| `/create-architecture` | **auto mode, chained**: detect the stage (§2), run it without questions, go on through the remaining stages and the verification to the final report |
| `/create-architecture interactive` | the full guided walkthrough, starting at the detected stage; asks before going on to the next stage |
| `/create-architecture map [tabs="Tab A, Tab B"]` | the map stage, interactive |
| `/create-architecture design [all]` | the design stage, interactive, every undesigned in-scope system back-to-back (`all` is the default) |
| `/create-architecture design <system>` | one system only — no queue, no auto-advance |
| `/create-architecture design next` | one system: the first undesigned one in design order |
| `/create-architecture design retrofit <path>` | fill the missing sections of one existing GDD (a bare path to an existing `.md` under `design/dev-system/` means the same) |
| `/create-architecture arch [full \| layers \| data-flow \| api-boundaries \| adr-audit]` | the architecture stage, interactive; `full` (default) is every section, the others only that part |
| any of the above + `auto` | that stage (or part) without questions |
| … + `auto chain` | `chain` = when this stage's report is done, go on to the next stage in this same skill, still in auto mode |

- **A bare command is auto.** No stage, no system name, no focus area → `auto chain`. Naming a
  stage or a part keeps the interactive walkthrough for it unless `auto` is also typed. The word
  `interactive` is how the guided walkthrough of the whole pipeline stays reachable.
- **Auto mode: read `.claude/docs/auto-mode.md` first** — what the invocation authorises, the
  markers, the open-questions file, verification, the final report. It may ask **once**, before it
  starts, for a missing required input (auto-mode §2), then never again. On a bare run with no
  `tabs=`, the in-scope tabs are every non-empty tab that is not a changelog; each is listed in
  the index together with the out-of-scope ones.
- A system name is normalised to kebab-case for the file name (`combat system` → `combat-system`).

## 2. Stage detection (no stage named)

Check in this order and **say in one line which stage was picked and why**:

1. `docs/_session/active.md` records an unfinished run of this skill → resume that stage (§9).
2. No `design/dev-system/dev-map-systems.md` → **map**.
3. The index exists but the source moved on — its `Source` line names an older workbook or date, or the
   source has tabs or top-level headings the index does not list → **map** (update in place, §6), so new
   systems are not skipped.
4. The index lists in-scope systems with status "Not Started" (or equivalent) → **design**.
5. Every in-scope system has a document → **arch**.

A stage that needs an earlier stage's output and does not find it stops with the usage line and
the stage to run first: `design` without the index → "No systems index found. Run
`/create-architecture map` first to map your systems and get the design order."; `arch` without
the stack filled in → see `stages/architecture.md`.

## 3. Where documents live — flat or by the designer's tabs

Everything the developer writes is under `design/dev-system/`, all `dev-*`. The **header of the
index** is the only place the organisation is stored; every stage reads it:

- `Organisation` absent or flat → each system is `design/dev-system/dev-<system>.md`.
- `Organisation: by designer tab` → each system is `design/dev-system/<Tab folder>/dev-<system>.md`,
  `<Tab folder>` being the folder the index lists for that system's tab. The header also carries
  `Source workbook`, `In scope: <tabs → folders>`, `Out of scope: <tabs>`.
  - **Only systems of in-scope tabs** are designed. Out-of-scope tabs are not systems, never enter
    the queue, have no GDD, and the architecture lists each as *"not covered"* — never invent
    requirements for them.
  - **Main systems, not small systems.** A main system is a top-level heading of a tab that owns
    rules or state of its own. Variants — each mechanic, booster or screen listed inside one —
    are rows or sub-sections of that system's document, never documents of their own. Hidden
    "implicit" systems are not inferred in tab mode.

In the stage files `dev-<system>.md` always means **this resolved path**. Scans of
`design/dev-system/**/dev-*.md` for GDDs skip `dev-map-systems.md`, `dev-architecture*.md`,
`dev-open-questions-*`, `dev-auto-verification-*`, `reviews/` and `adr/`.

## 4. The designer's source

This skill is run by the **developer alone**. Design decisions come from what the game designer
already wrote, never from an interview and never from you.

- **Workbook.** `Glob` for `*.xlsx` under `docs/` and the project root; list tabs and read them
  with `.claude/tools/gdd-sync` (procedure in its README). A GDD that only exists as a web sheet
  is normally exported to `.xlsx` into the project first — without a readable source nothing in
  the tabs can be quoted.
- **Sheet open in a browser, no `.xlsx` in the project.** If the sheet is open in a browser the
  agent can read (for example a logged-in browser pane), auto mode may read the tabs **live as
  text** instead of stopping. Record `Source: read live <date> — no exported workbook` in the
  index header, cite `Tab!rN` by the row numbers of that text export, and **never download or edit
  the sheet**. Interactive mode offers this or the export and lets the developer choose.
- **Search order for facts about a system:** (1) `design/gdd/gd-*.md` — concept, pillars,
  `gd-difficulty-model.md`, `gd-level-definition.md`, `gd-mechanics/*.md`, `gd-mechanic-mix.md`,
  `gd-mechanic-object-mix.md`, `gd-level-intent.md`; (2) the workbook — in tab mode the system's
  **source tab first**; the workbook wins over a derived `.md` when they disagree; (3) other
  designer-written `design/gdd/*.md` and `docs/features/*.md`.
- **Required source.** Flat mode: `design/gdd/gd-game-concept.md` — missing → stop: "No game
  concept found at `design/gdd/gd-game-concept.md`. Run `/brainstorm` first to create one, then
  come back." Tab mode: the workbook is the required source; the concept is read if it exists and
  never stopped for.
- Every value written carries its source (`file:line` or `Tab!cell`). Say which paths were
  searched — "nothing found" is a claim too (`CLAUDE.md` §5).
- **Never fill in** difficulty, balance, prices, drop rates, palettes or any number or rule the
  designer owns (`CLAUDE.md` §10). Never edit the designer's files.
- **Token-like strings.** If the source holds keys, secrets or anything that looks like a
  credential, do not copy it into any document: write `UNCLEAR — credential-like value, not
  copied` and list the cell as an open question for the developer.

## 5. Collaborative protocol (interactive mode)

1. **Question → Options → Decision → Draft → Approval** at every step. Load context silently —
   do not narrate file reads — then present findings.
2. `AskUserQuestion` at every decision point (explain in text, capture with the widget). When
   the developer is unsure about a technical choice, present 2–4 options with pros and cons.
3. **"May I write to `<path>`?"** before every file write; write only after "yes". A declined
   write ends the step with **Verdict: BLOCKED**.
4. **Incremental writing.** Each approved section is written at once, never accumulated to the
   end — it is what survives a crash.
5. **Show where every decision comes from**: designer docs with source, dependency GDDs, pillars,
   or `[PLACEHOLDER]` from the developer.
6. **Never** generate a whole index, GDD or architecture and present it as done; never write a
   section without approval; never start designing a system without confirmation; never
   contradict an approved GDD without flagging it; never make a binding architectural decision
   without the developer.
7. **No agents by default.** Spawn a specialist only when the developer asks (routing table at
   the end of `reference/design-sections.md`). The agent returns a proposal; the main session
   presents it, the developer decides, the main session writes. A number proposed by an agent is
   still `[PLACEHOLDER]`, not a designer fact.

## 6. Auto mode — what is common to the three stages

`auto-mode.md` is the rule; each stage file ends with its own auto specifics. Common to all:

- No prompts, no approval widgets, no "May I write". Every document opens with the Status banner
  (auto-mode §4); every value is cited and marked (auto-mode §3).
- **Existing output is updated in place, never recreated.** An index gets new rows; an
  architecture gets a new version section; old content is kept. A system that already has a
  document is **not redrafted**. The report names the older documents that were not re-read
  against the new source.
- The final report (auto-mode §9) is always printed; with `chain` (or a bare run) the next stage
  starts after it: map → design → verification (auto-mode §6) → arch. Chaining stops, and says
  why, under the conditions of auto-mode §8.

## 7. Session state

After every milestone (index written, skeleton created, each section written, system finished,
priorities changed, architecture section written) update `docs/_session/active.md`: `Glob` for
it; absent → create with **Write**; present → **Edit** the fields. Never Edit a file that may not
exist. Fields: Task, Stage, Mode (interactive / auto), Current system and section, File, Next;
in the design stage also the **Queue** in order, each system marked done / current / pending.

## 8. Context window

At or above 70% context (check after each written section), append:

> **Context is approaching the limit (≥70%).** Progress is saved in `[files written]`. Open a
> fresh Claude Code session and run `[the same command]` — it resumes where this stopped.

In the design queue, 70% is a valid answer to "continue to the next system?": recommend stopping
even if the developer would say yes. Auto mode: finish the system in progress, record state,
report the exact command to resume.

## 9. Recovery and resume

After a compaction, crash, new session or a deliberate stop:

1. Read `docs/_session/active.md`: stage, mode, current system, completed sections, the queue.
2. Read the current document from file — the file is the truth, not the conversation. Sections
   with real content are done; `[To be designed]` still needs work. An existing index or
   architecture is **resumed and updated**, not rebuilt.
3. Continue from the next incomplete section; do not re-discuss completed ones.
4. Design queue: the recorded queue is authoritative. Do not re-run finished systems, do not
   re-ask which systems to include, do not build a new queue while one is recorded in progress.
5. A subagent that stopped at a usage or turn limit is **resumed** with its context, not
   restarted.

## 10. Run the stage

Read `stages/<stage>.md` (`map.md`, `design.md`, `architecture.md`) and follow it in order. When
it ends, **continue with the next stage**: interactive asks first; `auto chain` and a bare run
just go on.

After the `arch` stage: `/architecture-decision [title]` for each required ADR (Foundation
first) → `/create-control-manifest` → `/architecture-review`. For a puzzle / resource-flow game
the designer's difficulty pipeline starts at `/gd-map-flow` (`/gd-workflow-help`).
