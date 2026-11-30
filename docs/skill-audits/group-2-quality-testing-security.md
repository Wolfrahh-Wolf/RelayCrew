# Skill Audit: Group 2 — Quality, Testing & Security

Scope: `testing-engineering`, `code-review`, `debugging`, `security-engineering` (`SKILL.md` + `references/*.md`).

---

## 1. `testing-engineering`

### 1.1 `SKILL.md` duplicates suite-budget and isolation rules from references
- **Affected:** `testing-engineering/SKILL.md` (lines 45, 48, 50), `strategy-and-tdd.md` (line 19), `unit-and-integration.md` (lines 13–22), `test-design-and-doubles.md` (line 59)
- **Issue:** `SKILL.md` repeats the `< 60 s` unit budget, no-sleeps/no-live-network, and automatic teardown rules already covered in the references.
- **Hint:** Keep `SKILL.md` as high-level guardrails and leave runner-specific budgets/mechanics in the references.

### 1.2 "Mirror test" and "asserting internals" pitfalls repeated across 3 references
- **Affected:** `strategy-and-tdd.md` (line 83), `unit-and-integration.md` (line 94), `test-design-and-doubles.md` (lines 44, 69–74, 91)
- **Issue:** All three references warn against computing expected values with the production formula ("mirror test") and asserting call counts/internals instead of outcomes.
- **Hint:** Keep outcome-over-calls and mirror-test rules in `test-design-and-doubles.md` and cross-link from the others.

## 2. `code-review`

### 2.1 `review-guide.md` cites `AGENTS.md` for a severity scale not defined there
- **Affected:** `code-review/references/review-guide.md` (line 34)
- **Issue:** Header says `Severity calibration (scale defined in AGENTS.md)`, but `templates/project/AGENTS.md` does not define the `critical`/`high`/`medium`/`low` scale.
- **Hint:** Update the reference to cite `reviewer.md` / `code-review/SKILL.md`, or define the scale once in `review-guide.md`.

### 2.2 `review-guide.md` duplicates test-smell rules from `testing-engineering`
- **Affected:** `code-review/references/review-guide.md` (line 96), `testing-engineering/references/strategy-and-tdd.md`
- **Issue:** Repeats test-smell rules (mirror tests, `sleep`, `only`/`skip`, asserting only `defined`) already owned by `testing-engineering`.
- **Hint:** Keep a brief review check in `review-guide.md` and link to `testing-engineering` for test-design rules.

## 3. `debugging`

### 3.1 `SKILL.md` duplicates `3/p` and confidence/cause rules from `debugging-playbook.md`
- **Affected:** `debugging/SKILL.md` (lines 41–43), `debugging/references/debugging-playbook.md` (lines 25, 52–54)
- **Issue:** Both files state the `3/p` intermittent-run formula, trigger vs. root cause vs. contributing factors, and High/Medium/Low confidence rules.
- **Hint:** Keep the high-level rule in `SKILL.md` and leave the `3/p` formula and evidence-class definitions in `debugging-playbook.md`.

### 3.2 `debugging-playbook.md` duplicates regression-test level and sensitivity rules
- **Affected:** `debugging/references/debugging-playbook.md` (lines 87–88), `testing-engineering/references/strategy-and-tdd.md` (lines 8–15, 47)
- **Issue:** Repeats test-level selection and fail-before/pass-after/revert-to-fail verification already defined in `testing-engineering`.
- **Hint:** Keep the regression-spec fields in `debugging-playbook.md` and link to `testing-engineering` for level selection and sensitivity proof.

## 4. `security-engineering` & Cross-Skill

### 4.1 `audit-reporting.md` cites `AGENTS.md` for a severity scale not defined there
- **Affected:** `security-engineering/references/audit-reporting.md` (line 12)
- **Issue:** Says `use the AGENTS.md scale`, but `templates/project/AGENTS.md` does not define the `critical`/`high`/`medium`/`low` severity scale.
- **Hint:** Reference `threat-model-and-owasp.md` (lines 38–46) / `audit-reporting.md` directly instead of `AGENTS.md`.

### 4.2 Password-hashing parameters conflict with `backend-engineering`
- **Affected:** `security-engineering/references/auth-api-data-security.md` (line 10), `backend-engineering/references/auth-and-authorization.md` (line 18)
- **Issue:** `auth-api-data-security.md` specifies `Argon2id (m=19456 KiB, t=2, p=1)` and `bcrypt cost >=10`, whereas `backend-engineering` specifies `Argon2id (m>=65536, t>=3, p>=4)` and `bcrypt cost >=12`.
- **Hint:** Align both to one consistent minimum baseline (e.g., OWASP minimum `m=19456, t=2, p=1` vs. stronger default `m>=65536, t>=3, p>=4`, and `bcrypt >=12`).

### 4.3 `auth-api-data-security.md` duplicates PostgreSQL RLS rules from `database-engineering`
- **Affected:** `security-engineering/references/auth-api-data-security.md` (line 25), `database-engineering/references/stack-postgres.md` (line 35)
- **Issue:** Both files state that PostgreSQL table owners, superusers, and `BYPASSRLS` roles ignore RLS unless `FORCE ROW LEVEL SECURITY` is set.
- **Hint:** Keep RLS mechanics in `stack-postgres.md` and link to it from `auth-api-data-security.md`.

### 4.4 `secrets-and-deps.md` and `infra-and-cicd-security.md` overlap with `devops-deployment`
- **Affected:** `secrets-and-deps.md` (lines 56, 62–67), `infra-and-cicd-security.md` (lines 14–22, 27–38, 51–77), `devops-deployment/SKILL.md` (lines 38, 41)
- **Issue:** Both `security-engineering` references repeat Dockerfile non-root/digest pinning and GitHub Actions SHA pinning/`${{ }}` env-var rules owned by `devops-deployment`.
- **Hint:** Keep `security-engineering` focused on audit criteria/risks and link implementation rules to `devops-deployment`.
