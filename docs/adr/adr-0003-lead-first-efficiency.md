# ADR-0003: Lead-First Efficiency Optimization — Agents, Handoffs, Triage & Concurrency

Status: **Accepted** — implemented. D1–D19 now live in `templates/project/AGENTS.md`, `agent-source/`, `scripts/gate.sh`, `risk.yaml`, and the task templates.
Date: 2027-01-01
Scope: Agent roster, handoff contract, triage, lanes, concurrency, token economy, task files, agent communication, harness liberalization.
Out of scope (deferred): skill taxonomy changes (removal/grouping/packs), `core_skills` binding changes, docs restructure.

---

## Context

Benchmarks against plain single-session agents (same hidden tests, both passing 100%):

| Task | RelayCrew | Plain Sonnet | Gap |
|---|---|---|---|
| Money-split bug | 245 s / $0.55 (9 main turns, 4 helpers) | 27 s / $0.11 | ~9× slower, ~5× costlier |
| File-store security | 217 s / $0.59 (2 main turns, 2 helpers) | 61 s / $0.19 | ~3.5× slower, ~3× costlier |

Root causes: every helper is a fresh session paying the ~3.3k static tax plus repo re-orientation; the prose harness forces a serial pipeline OpenCode/Claude Code would never default to; handoffs carry prose payload instead of pointers; verdict tables and task-file boilerplate burn tokens on work that doesn't need them.

An external architect review produced an evolution proposal (all 7 agents kept). Critical review of that proposal produced the decisions below. The benchmark has a ceiling effect (both sides pass), so "fewer checks suffice" cannot be proven by existing data — only disproven by a seeded-defect miss. Hence every relaxation carries a measurement gate.

**North star (user):** make OpenCode work like Claude Code with better efficiency — the main session does the work, delegation is an exception bought only for parallelism, context isolation, fresh eyes, or tool restriction.

## Decision drivers

1. **Efficiency & speed:** fewer sessions, fewer generated tokens, no re-orientation tax, zero model tokens for routing decisions.
2. **Quality floor:** independence where it demonstrably buys something (high-risk diffs); deterministic routing a weak model cannot get wrong; conservative-by-default.
3. **Platform parity:** OpenCode first-class; Claude Code and Antigravity equivalent within their primitives.
4. **Identity:** evolve RelayCrew, never replace it. One rename (user-initiated), no new agents, no agent named "Judge" — "judged lane" is a role description; only the real seven names exist.

---

## Decisions

### D1. Rename `orchestrator` → `lead`; lead is the platform default agent

- `lead` = main-session persona + solo worker + dispatcher. The other six names are unchanged (`architect`, `implementer`, `tester`, `reviewer`, `security-auditor`, `debugger`).
- Platform defaults: OpenCode `default_agent: lead` (`mode: primary`); Claude Code = main session instructed via `CLAUDE.md`; Antigravity `mainAgent`.
- Rename touchpoints (one careful pass, same step as the permission change): `agent_map.yaml`, `agent-source/`, `templates/project/AGENTS.md`, `CLAUDE.md`, `opencode.jsonc`, `tests/test_framework.py`, docs.

### D2. Lead relaxation — readonly-inspect shell + non-code self-service

- Lead gains the existing `readonly_inspect` permission set (`git status`, `git diff --stat`, test-result reads inline) + unrestricted internal tools (read/grep/glob) + direct gate-line output. No session per question.
- Lead does non-code work itself: status questions, `docs/TASKS.md` / `docs/MEMORY.md` wording, doc phrasing.
- **Denied:** source-code edits, `docs/SECURITY.md`, `docs/TECH-STACK.md`, `docs/adr/` (lead must not gate docs it writes), approval-gate actions.
- Full shell rejected: the gate-keeper becoming a worker is identity drift and duplicates the implementer.
- **Amendment (2027-01-02, RCA fix):** "approval-gate actions denied" → "approval-gate actions **ask**". The lead — the main-session agent and the only one that can surface an approval prompt — was the sole agent without the `shell_ask` floor, so push/merge/delete hard-denied and forced manual human execution, breaking the runtime-approval flow the executors already use. Lead now carries `shell_ask` (strict: everything non-allow-listed prompts the human; autonomous: `shell_autonomous`, gate verbs still ask). The gate stays human — approve-or-deny via prompt — and the narrow allow-list is unchanged; "full shell rejected" still holds as the lead's own working scope (prompt-level, `lead.md` §8).

### D3. Solo lane — lead codes in its own session

- Triage says solo → lead runs Explore → Plan → Code → Verify → Commit in-session, then closes. Zero spawns, zero handoff, zero re-orientation.
- No task file for solo small changes (see D13).

### D4. Implementer stays the team-lane dispatched writer — no 8th agent

- Roster size is a tax: every agent description sits in every system prompt; every extra name is another routing choice for a weak model to get wrong.
- Solo capability is a **workflow, not a roster slot**. The `implementer` body shrinks to a **delta** from lead's flow (tier-1 rule): slice discipline, one-writer-per-file, disjoint paths, commit rules.
- Team work: implementer dispatched per slice.

### D5. Default flow: Explore → Plan → Code → Verify → Commit

- Applies to lead-solo and implementer-team alike. Industry-standard flow becomes the RelayCrew default.

### D6. Two-point triage — model sets the floor, the script decides the final lane

**Stage 1 — request time (model, 1 line, floor only):**

- `risk.yaml` keyword/path match → risk floor. A boundary keyword requires `security-auditor` regardless of how small the diff looks — risk may land in code not yet written.
- Mode floor: `production` → nothing non-trivial is solo.
- Class signals: no-change → Question · read-only → Review/Audit · unknown-cause → Bug · multi-component → Complex.
- Sets the default lane. The model may **raise, never lower**.

**Stage 2 — diff time (gate script, 0 model tokens, final):**

```
SOLO    ⇔ files ≤ 3 ∧ lines ≤ 150 ∧ tests-in-diff ∧ risk = none
          ∧ no protected paths ∧ mode ∈ {prototype, standard}
JUDGED  ⇔ everything else non-complex
TEAM    ⇔ Complex class ∨ migration ∨ ≥ 2 writers needed
          ∨ (production ∧ non-trivial) ∨ parallel-implementer flag
E2E     ⇔ user-facing flow path changed ∨ module-completion marker
          in task file; else `E2E: n/a`
FAIL LOUD: any missing input (no diff, script error, unreadable
          risk.yaml) → `gate: ERROR`, non-zero exit, raise one lane.
```

- Final lane = **max(stage-1 floor, stage-2 result)**.
- Thresholds are **co-signals in an AND**, never a standalone gate: line counts alone are gameable (split the change, pad with a rename); tests-in-diff + risk paths are the anti-gaming signals. `≤3 files / ≤150 lines` are starting values for Qwen4-sized focused diffs — tuned **only** in the gate script, never in prose.
- Why this beats Claude Code / OpenCode build: they have **no formal triage** — the model judges ad hoc from prompt signals with a human in the loop. Ours is deterministic where it matters and free (stage 1 is the line the lead already writes; stage 2 is a script).

### D7. Taxonomy

| Dimension | Values |
|---|---|
| Modes (set the floor) | `prototype` · `standard` · `production` |
| Lanes (set the routing) | `solo` · `judged` · `team` |
| Triage classes (request signals) | Question · Review/Audit · Trivial · Standard · Complex · Unclear-failure |
| Risk tiers (gate script + `risk.yaml`) | `none` · `sensitive` (validation, money math, PII reads, new deps) · `boundary` (auth, authz, sessions, money movement, PII writes, crypto, secrets, file upload, new public input surfaces, migrations, infra, CI/CD) |
| Verification tiers | gates-only (typecheck/lint/unit) · + scoped E2E (user-facing change or module completion) · production (+ 3-run flake check on new/changed/flaky specs, dep audit, rollback note) |

Routing math: **mode sets floor → class + gate line set lane → risk tier sets required judges → verification tier follows lane × mode.**

### D8. Handoff contract — pointers, not payload

```
BRIEF ≤ 100 tok                      REPORT ≤ 150 tok
task: review | audit | test | build   pass | fail
ac:   <criteria, verbatim>            <one line per critical/high:
diff: .agents/run/<id>/diff.patch      file:line — defect → fix>
gate: <gate-line output>              (medium/low listed once,
own:  <paths>        (build/spec-test)  no verdict table)
api:  <signatures>   (spec-test only)
```

- No `Skills:` line in briefs; omit empty lines.
- **Quality rules (non-negotiable):**
  - Criteria **verbatim** — judges test the user's words, not the author's paraphrase.
  - **Judges never receive the author's summary** — diff + criteria only. Anchoring protection *and* token save.
  - **Frozen base SHA** — judges review a frozen diff, not a moving tree.
  - Big intermediates → `.agents/tmp/` files referenced by path, never pasted into prompts.
- **Fix round:** one merged brief + **resume the same session** (OpenCode: sessionID continuation; Antigravity: message the idle agent; Claude Code: SendMessage/resume named subagent). Max **2 cycles** → escalate to user.
- Relation to Claude Code: same primitives (task-in/summary-out, resume), plus RelayCrew discipline CC lacks (templated fields, token caps, criteria-verbatim, no-author-summary). CC has no fixed brief template, no caps, no diff-file convention — ours adds those.

### D9. Gate script

- Replaces the model-read verdict with a script artifact: writes `.agents/run/<id>/diff.patch` + emits the one-line `gate:` report (file count, line count, tests-in-diff, risk paths, lane suggestion, E2E trigger).
- **Fails loud:** missing input → `gate: ERROR` + non-zero exit; never silently prints a lane. Any anomaly raises one lane.
- The zero-shell-by-default orchestrator (now lead, D2) routes from this line with no round-trip.
- The injected `templates/project/scripts/verify-dev.sh` starter remains the user-facing E2E customization scaffold; the gate script is framework infrastructure.

### D10. Tester timing — independent run only after commit

- **Independent tester session runs once per task/slice, after the implementer commits,** against the frozen base→final SHA. Not per intermediate commit: per-commit independent sessions are pure session-tax, and mid-task commits are often incomplete slices.
- Per-commit verification = **implementer self-verify** (typecheck/lint/unit inside Verify, in-session, free). On long team tasks the gate script may run a scoped smoke/unit check per commit as a cheap tripwire (0 tokens, no session).
- Tester owns test files/fixtures/mocks; its edits land after the implementer's commit is frozen — no writer conflicts.
- **Parallel spec-test (opt-in flag, team/production only):** when acceptance criteria + API signatures are frozen at plan time **and** server concurrency is raised, spawn tester ∥ implementer — tester writes spec-tests against the base while implementer codes (tester owns test paths; implementer writes no tests in that mode); tester then runs against the merged diff. Drift guard: if signatures drift, **resume the same tester session on the delta** — no fresh spawn. Wall-clock win ≈ one full session overlapping coding. Default remains post-commit.

### D11. Concurrency

- **Parallel judges (after commit):** dispatch the required judges **in one turn** — `tester ∥ reviewer ∥ security-auditor` as the gate requires; all read-only, against the frozen SHA, `diff.patch` + criteria only. Serial stays: implementer (sole writer), architect→implementer, fix rounds.
- **Basalt reality:** `max-running: 1` means parallel dispatch queues — zero wall-clock gain. Default `Parallel: 1`; raise only after step-2 instrumentation proves the server actually overlaps requests. The user will raise concurrency; the flag becomes real then.
- **Parallel implementers (config flag / user directive, off by default):** when enabled —
  - **Separate worktrees + merge, never same-branch writers** (same-branch breaks one-writer-per-file at the working-tree level).
  - Disjoint paths frozen first; ≤ 2–3 workers.
  - Shared files (lockfile, migrations, schema, route index) locked to lead.
  - Criteria frozen before dispatch.
  - **Guarded accept:** a worker branch merges only after the gate passes on the merged result.
  - Platform support: OpenCode — lead manages worktree tools (no per-subagent flag); Claude Code — `isolation: worktree` with base=HEAD; Antigravity — workspace branch.
  - Activation after measurement; the safe subset today is tester-in-parallel (owns test paths, not source).

### D12. Token economy

- **Stop rendering `skills:` frontmatter for Claude** (`scripts/sync.py`) — full skill bodies are preloaded into every helper today (−0.8–1.2k tok/helper).
- **Templated briefs** → byte-identical prefixes where possible (cache-friendly for platforms with prefix caching).
- **Judges read `diff.patch`** instead of re-orienting on the repo.
- **Resume judges on the delta** (sessionID / idle-message / SendMessage) instead of fresh spawns.
- Honesty note: on local Basalt, Anthropic-style cache batching largely does not apply — the win comes from **fewer sessions and fewer generated tokens**, not cache reads. Don't bank on cache economics locally.

### D13. Task-file optimization

- Core template shrinks 49 → **~15–20 lines:** goal, status/class/risk, criteria, **base SHA**, plan, files in scope, `Context summary` (**keep this exact name** — resume rules reference it), evidence, open, next step.
- Failure-log / review-findings / security-audit / docs-sync sections become **append-when-applicable** (second template or guide), not mandatory boilerplate.
- Task file created **only** for team-lane / multi-session / Complex work. Solo small changes get no file.
- Rationale: task files are cross-session state, not per-change ceremony. Claude Code has no task-file convention at all (state lives in git + docs + plan output); OpenCode/Antigravity compaction is weaker, so the task file is the equalizer there — but it must not be forced where a single session suffices.

### D14. Communication — hub-and-spoke stays the default

- Agents never talk directly by default; everything flows through lead. CC's own telemetry shows direct messaging burns tokens per message and loses the orchestrator's gate view — RelayCrew's control point **is** the lead.
- Long runs use the existing file blackboard (task file + `.agents/tmp/`); judge-resume is the delta channel.
- Any future direct channel must borrow CC's safety invariants: messages are plain text (never history or files — move context by resuming), **messages can never approve permissions** or run commands, inbound is accept/hold/refuse, loops throttled (per-sender rate limits, identical repeats dropped, queue caps).
- **Opt-in flag only:** direct `reviewer ∥ security-auditor` cross-findings where the platform natively supports it for free (Claude Code named-subagent messaging). Never the default. OpenCode has no equivalent (task-in/summary-out); Antigravity only idles-messaging.

### D15. Debugger timing — time-boxed, not default

- Meaningful stack trace / obvious cause → **implementer fixes directly** (known-cause bug).
- No meaningful repro info **or** one failed fix attempt → **debugger takes over**; the brief carries the failed-attempt notes + dead ends so the debugger doesn't re-probe what already failed.
- Non-reproducible on first read (races, env-dependent) → debugger by default.
- Cap: **1 implementer attempt** before debugger, consistent with the 2-cycle escalation rule. Debugger-always-first rejected: +1 full session on every bug, most of which are obvious from a stack trace.

### D16. Harness liberalization — with a safety floor

- Triage table rewritten so **the gate line picks the lane, not the class default** (D6).
- **E2E:** only when a user-facing flow changed (scoped E2E on that flow) **or** a module/flow reaches completion (scoped E2E on that module). Everything else: `E2E: n/a`. Kills per-change E2E while keeping scoped-per-module discipline. Production adds 3-run flake checks on new/changed/flaky specs.
- **Verdicts only for `critical`/`high`** findings; medium/low listed once, no per-finding verdict table.
- Fix the `project-ops` "one delegation at a time" contradiction with the AGENTS.md parallel rule.
- **Liberalization ≠ safety liberalization:** the Safety section stays verbatim; approval gates (push/merge/history-rewrite/deploy/release/secrets/CI/`AGENTS.md`) untouched; high-risk keeps its judges until evals prove otherwise (D19/Verification).

### D17. Custom overrides — prompt + AGENTS.md, one human rules file

- **Prompt override:** "solo it", "skip E2E", "treat as boundary", "force team" — lead complies and logs the override in one line.
- **AGENTS.md edit:** the mode table, lane thresholds, and defaults are user-editable in the injected template. **AGENTS.md is the only human-facing rules file** — no second prose file (a separate YAML/table adds a second source of truth + an extra read for zero gain). The small per-mode defaults table stays inline in AGENTS.md since it is consulted at triage time.
- **Machine config (never parsed by the model):** `risk.yaml` (risk paths/keywords, user-editable) + gate-script named constants (lane thresholds — one documented place).
- **Hard rule:** overrides can raise risk/lane freely; **lowering** below a boundary-risk floor or skipping approval gates requires an explicit user instruction — never model-initiated. The Safety section is unoverridable by agents.

### D18. Fork-mode stance per platform

- **OpenCode: no fork.** A spawned subagent always starts fresh context — but sessionID continuation gives the delta-resume channel we actually need. Fork would only matter for side work needing parent context: rare.
- **Antigravity: no fork.** `invoke_subagent` + idle-agent messaging is enough for resume-style deltas.
- **Claude Code: fork exists** (inherits full history + shares parent cache) — use for side work only, **never for judging**: cache-sharing = shared blindness.

### D19. Security hotfixes — unconditional, regardless of this redesign

- **H1:** `.env` shell leak — close it.
- **H2:** judges' dangerous shell grants — judges stay read-only.
- These ship first and independently; the efficiency work does not wait on them, and they do not wait on the efficiency work.

---

## Expected performance (honest bounds)

| Work type | Verdict vs plain OpenCode build | Why |
|---|---|---|
| Small tasks | ≈ tie, maybe 5–15% behind | Solo lane ≈ what build already does; RelayCrew adds slim tax (~1.5–2k tok) + discipline. Plain build is the floor. |
| Medium/standard | Tie to slightly better | Triage + conventions prevent wandering; self-verify gates catch more than ad-hoc checking. |
| High-risk | RelayCrew wins on quality | Independent judges on a frozen diff — build self-certifies its own work. Unproven until seeded-defect evals. |
| Long/complex | RelayCrew clearly wins | Task file + base SHA + resume survive compaction/context loss; a long single context degrades fast on Qwen4. |
| Parallel work | Neutral on Basalt; wins when `max-running` rises | OpenCode supports background judges; `max-running: 1` makes them queue-equal. |

The real risk is **mis-routing on a weak model**, not overhead. Everything routing-related must be script-decided (gate line), conservative-by-default (anomaly → raise one lane), with the harness kept thin. Target: within ~10–20% of plain build on small work, ahead on structured/long/high-risk work.

## Verification & evaluation gates

1. **Repo gates:** `python scripts/validate.py --require-all` + `python -m unittest tests/test_framework.py` after every change; rename pass updates tests in the same step.
2. **Seeded-defect evals (n ≥ 5):** before removing `tester` from any high-risk path — reviewer-only must catch the same seeded bugs, or tester stays.
3. **Step-2 instrumentation:** before claiming any wall-clock concurrency win — measure actual request overlap on Basalt before raising `Parallel` above 1.
4. **Fallback if evals show the protocol costs more than it catches:** keep the solo lane, cut judges to security-auditor-only-on-boundary.

## Consequences

**Positive:** ~4× fewer sessions on small work; deterministic routing immune to weak-model mis-routing; judges get cleaner, cheaper, more independent inputs; task files only where they earn their keep; parity with Claude Code's main-session model on all three platforms.

**Negative / accepted costs:** rename churn across ~7 files; gate script becomes critical infrastructure (mitigated: fails loud, single source of thresholds); lead gains a readonly shell (mitigated: denied edit paths preserved); `Parallel: 1` default means concurrency features ship dark until instrumentation.

**Neutral:** skill taxonomy, packs, `core_skills` bindings — untouched this round.

## Deferred (explicitly out of scope for this ADR)

- Skill removal / grouping / packs (S4, D2 in the review proposal).
- `core_skills` binding drops.
- Docs restructure beyond the task-template change in D13.

## Implementation touchpoints (file map)

| Change | Files |
|---|---|
| D1 rename | `agent_map.yaml`, `agent-source/orchestrator.md` → `lead.md`, `templates/project/AGENTS.md`, `CLAUDE.md`, `opencode.jsonc`, `tests/test_framework.py`, docs |
| D2 permissions | `agent_map.yaml` (lead: `readonly_inspect` + internal tools; deny list) |
| D3/D4/D5 flows | `agent-source/lead.md`, `agent-source/implementer.md` (delta body) |
| D6 triage | `templates/project/AGENTS.md` (triage table + per-mode defaults), gate script |
| D8 handoff | `agent-source/*.md`, `templates/project/AGENTS.md` (Workflow & Handoffs) |
| D9 gate script | new script + `templates/project/scripts/` wiring |
| D10/D11 concurrency | `agent-source/tester.md`, `agent-source/lead.md`, `skill-source/project-ops/` (contradiction fix) |
| D12 tokens | `scripts/sync.py` (stop `skills:` rendering for Claude) |
| D13 task template | task-file template + `templates/project/` docs |
| D16 harness | `templates/project/AGENTS.md`, `agent-source/lead.md` |
| D19 hotfixes | `.env` handling in scripts/sync; `agent_map.yaml` judge shell grants |