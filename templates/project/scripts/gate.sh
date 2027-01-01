#!/usr/bin/env bash
# RelayCrew gate script (ADR-0003 D6/D9) — deterministic stage-2 lane suggestion.
#
# Framework infrastructure, distinct from scripts/verify-dev.sh (user-facing E2E
# scaffold). Lane thresholds are named constants HERE and only here — never in
# prose. Risk paths/keywords live in risk.yaml (project root, user-editable).
#
# Usage (from the repo root, bash via Git for Windows / WSL / macOS / Linux):
#   bash scripts/gate.sh <base-sha> [--id <run-id>] [--floor solo|judged|team]
#                        [--class <class>] [--parallel] [--task <file>]
#
# Writes .agents/run/<run-id>/diff.patch and prints exactly one line:
#   gate: files=N lines=N tests=yes|no|n/a risk=none|sensitive|boundary(<paths>)
#         lane=SOLO|JUDGED|TEAM e2e=yes|n/a mode=<mode> floor=<floor> [warn=<a,b>]
# Fails loud: missing input -> "gate: ERROR <reason>", exit 1, no lane printed.
# Anomalies (binary files, unknown mode) raise the final lane one step.
set -uo pipefail

# --- lane thresholds: starting values for focused diffs; tune here only ---
MAX_SOLO_FILES=3
MAX_SOLO_LINES=150

fail() { echo "gate: ERROR $1"; exit 1; }

# --- arguments ---
base="" id="" floor="solo" class="" parallel=0 task=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --id)       id="${2:-}"; shift 2 ;;
    --floor)    floor="$(tr '[:upper:]' '[:lower:]' <<< "${2:-}")"; shift 2 ;;
    --class)    class="$(tr '[:upper:]' '[:lower:]' <<< "${2:-}")"; shift 2 ;;
    --parallel) parallel=1; shift ;;
    --task)     task="${2:-}"; shift 2 ;;
    -*)         fail "unknown option: $1" ;;
    *)          if [[ -z $base ]]; then base="$1"; shift
                else fail "unexpected argument: $1"; fi ;;
  esac
done
[[ -n $base ]] || fail "usage: gate.sh <base-sha> [--id run-id] [--floor solo|judged|team] [--class <class>] [--parallel] [--task <file>]"
[[ $floor =~ ^(solo|judged|team)$ ]] || fail "invalid --floor: $floor (solo|judged|team)"

# --- hard inputs: everything missing is a loud failure, never a silent lane ---
git rev-parse --git-dir >/dev/null 2>&1 || fail "not a git repository"
root="$(git rev-parse --show-toplevel)" || fail "cannot resolve repo root"
cd "$root" || fail "cannot cd to repo root"
git rev-parse --verify "${base}^{commit}" >/dev/null 2>&1 || fail "base sha not found: $base"
[[ -f risk.yaml ]] || fail "risk.yaml missing at project root"
for section in boundary sensitive protected migration e2e_flows; do
  grep -Eq "^${section}:" risk.yaml || fail "risk.yaml missing section: ${section}"
done
[[ -z $task || -f $task ]] || fail "task file not found: $task"

# --- risk.yaml parsing: strict flat format `section:` + `  - "glob"` lines ---
risk_globs() { # $1 = section name
  awk -v section="$1" '
    /^[A-Za-z0-9_]+:/ { cur = $1; sub(":$", "", cur); next }
    /^[[:space:]]+-[[:space:]]*"/ {
      line = $0
      sub(/^[[:space:]]+-[[:space:]]*"/, "", line)
      sub(/"$/, "", line)
      if (cur == section) print line
    }
  ' risk.yaml
}

# --- diff analysis: base -> working tree (committed + uncommitted) ---
# The gate's own artifacts (.agents/run/) and scratch (.agents/tmp/) never
# belong to the diff — they are excluded so repeat runs stay clean.
numstat="$(git diff --numstat "$base")" || fail "git diff failed"
untracked="$(git ls-files --others --exclude-standard | grep -Ev '^\.agents/(run|tmp)/' || true)"
[[ -n $numstat || -n $untracked ]] || fail "no diff against $base"

files=0; lines=0; tests=0; source_changes=0; binary=0
hit_boundary=""; hit_sensitive=""; hit_protected=""; hit_migration=""; hit_e2e=""
warns=""
warn_add() { if [[ -z $warns ]]; then warns="$1"; else warns="$warns,$1"; fi; }

match_section() { # $1 = section, $2 = path; exit 0 when the path matches any glob
  local section="$1" path="$2" glob
  while IFS= read -r glob; do
    [[ -z $glob ]] && continue
    # shellcheck disable=SC2053
    [[ $path == $glob ]] && return 0
  done < <(risk_globs "$section")
  return 1
}

add_hit() { # $1 = current list var value, $2 = path -> "a,b"
  if [[ -z $1 ]]; then echo "$2"; else echo "$1,$2"; fi
}

while IFS=$'\t' read -r added removed path; do
  [[ -z $path ]] && continue
  if [[ $added == "-" || $removed == "-" ]]; then binary=1; warn_add "binary-files"; continue; fi
  files=$((files + 1))
  lines=$((lines + added + removed))
  case "$path" in
    *.test.*|*.spec.*|*Test.java|*Tests.java|*Spec.java|test_*.py|*_test.py|conftest.py|\
    */tests/*|*/test/*|*/e2e/*|*/__tests__/*|*/spec/*) tests=$((tests + 1)) ;;
  esac
  case "$path" in
    *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.vue|*.svelte|*.py|*.go|*.rs|*.java|*.kt|\
    *.rb|*.php|*.cs|*.c|*.cpp|*.h|*.hpp|*.swift|*.scala|*.ex|*.exs) source_changes=1 ;;
  esac
  match_section boundary    "$path" && hit_boundary="$(add_hit "$hit_boundary" "$path")"
  match_section sensitive   "$path" && hit_sensitive="$(add_hit "$hit_sensitive" "$path")"
  match_section protected   "$path" && hit_protected="$(add_hit "$hit_protected" "$path")"
  match_section migration   "$path" && hit_migration="$(add_hit "$hit_migration" "$path")"
  match_section e2e_flows   "$path" && hit_e2e="$(add_hit "$hit_e2e" "$path")"
done <<< "$numstat"

# untracked new files count too (the diff must see new work, not just edits)
while IFS= read -r path; do
  [[ -z $path ]] && continue
  [[ -f $path ]] || continue
  files=$((files + 1))
  lines=$((lines + $(wc -l < "$path")))
  case "$path" in
    *.test.*|*.spec.*|*Test.java|*Tests.java|*Spec.java|test_*.py|*_test.py|conftest.py|\
    */tests/*|*/test/*|*/e2e/*|*/__tests__/*|*/spec/*) tests=$((tests + 1)) ;;
  esac
  case "$path" in
    *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.vue|*.svelte|*.py|*.go|*.rs|*.java|*.kt|\
    *.rb|*.php|*.cs|*.c|*.cpp|*.h|*.hpp|*.swift|*.scala|*.ex|*.exs) source_changes=1 ;;
  esac
  match_section boundary  "$path" && hit_boundary="$(add_hit "$hit_boundary" "$path")"
  match_section sensitive "$path" && hit_sensitive="$(add_hit "$hit_sensitive" "$path")"
  match_section protected "$path" && hit_protected="$(add_hit "$hit_protected" "$path")"
  match_section migration "$path" && hit_migration="$(add_hit "$hit_migration" "$path")"
  match_section e2e_flows "$path" && hit_e2e="$(add_hit "$hit_e2e" "$path")"
done <<< "$untracked"

# --- mode: the only human-facing source is AGENTS.md; ambiguous = anomaly ---
# Filled line has exactly one mode word; the raw template lists all three
# choices plus a declared default — until the user picks, the default applies.
mode=""
if [[ -f AGENTS.md ]]; then
  mode_line="$(grep -E '^[[:space:]]*-[[:space:]]+Mode:' AGENTS.md | head -1)"
  if grep -qE 'prototype[[:space:]]*\|[[:space:]]*standard[[:space:]]*\|[[:space:]]*production' <<< "$mode_line"; then
    mode="$(grep -oE 'default:[[:space:]]*`?(prototype|standard|production)' <<< "$mode_line" \
            | grep -oE 'prototype|standard|production' | head -1)"
  else
    mode="$(grep -oE 'prototype|standard|production' <<< "$mode_line" | sort -u)"
    [[ $(grep -c . <<< "$mode") -eq 1 ]] || mode=""
  fi
fi
[[ -n $mode ]] || warn_add "mode-unknown"

# --- stage-2 lane (D6): SOLO is an AND of co-signals; everything else judged/team ---
risk="none"
[[ -n $hit_boundary ]] && risk="boundary"
[[ $risk == "none" && -n $hit_sensitive ]] && risk="sensitive"

team=0
[[ $class == "complex" ]] && team=1
[[ -n $hit_migration ]] && team=1
[[ $parallel -eq 1 ]] && team=1
[[ $mode == "production" && $class != "trivial" ]] && team=1

solo_ok=1
[[ $files -le $MAX_SOLO_FILES ]] || solo_ok=0
[[ $lines -le $MAX_SOLO_LINES ]] || solo_ok=0
[[ $risk == "none" ]] || solo_ok=0
[[ -z $hit_protected ]] || solo_ok=0
[[ $mode == "prototype" || $mode == "standard" ]] || solo_ok=0
[[ $team -eq 0 ]] || solo_ok=0
# tests-in-diff: the diff carries test changes, or no production source changed
# (docs/config-only edits have nothing to test — the anti-gaming signal applies
# to real code: a code diff without tests is never solo).
if [[ $source_changes -eq 1 && $tests -eq 0 ]]; then solo_ok=0; fi

lane="judged"
[[ $team -eq 1 ]] && lane="team"
[[ $solo_ok -eq 1 ]] && lane="solo"

# --- final lane = max(stage-1 floor, stage-2 result); anomalies raise one step ---
lane_rank() { case "$1" in solo) echo 0 ;; judged) echo 1 ;; team) echo 2 ;; esac; }
if [[ $(lane_rank "$lane") -ge $(lane_rank "$floor") ]]; then final="$lane"; else final="$floor"; fi
if [[ -n $warns ]]; then
  case "$final" in solo) final="judged" ;; judged) final="team" ;; esac
fi

# --- E2E trigger: user-facing flow path changed, or module-completion marker ---
e2e="n/a"
[[ -n $hit_e2e ]] && e2e="yes"
if [[ -n $task ]] && grep -qi 'Module complete:' "$task"; then e2e="yes"; fi

# --- artifacts: patch file + the one gate line ---
branch="$(git symbolic-ref --short HEAD 2>/dev/null)"
run_id="${id:-${branch//\//-}}"
[[ -n $run_id ]] || run_id="$(git rev-parse --short HEAD)"
mkdir -p ".agents/run/$run_id" || fail "cannot create .agents/run/$run_id"
patch=".agents/run/$run_id/diff.patch"
git diff "$base" > "$patch" || fail "cannot write $patch"
while IFS= read -r path; do
  [[ -n $path && -f $path ]] || continue
  git diff --no-index -- /dev/null "$path" >> "$patch" 2>/dev/null || true
done <<< "$untracked"

tests_field="yes"
[[ $tests -gt 0 ]] || { [[ $source_changes -eq 1 ]] && tests_field="no" || tests_field="n/a"; }
risk_field="$risk"
[[ $risk != "none" ]] && risk_field="$risk(${hit_boundary:-$hit_sensitive})"

echo "gate: files=$files lines=$lines tests=$tests_field risk=$risk_field lane=$(echo "$final" | tr '[:lower:]' '[:upper:]') e2e=$e2e mode=${mode:-unknown} floor=$floor${warns:+ warn=$warns}"