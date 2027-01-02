import contextlib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import common  # noqa: E402
import import_skill  # noqa: E402
import sync  # noqa: E402
import validate  # noqa: E402


def quiet(function, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return function(*args)


def matches(pattern: str, value: str) -> bool:
    """Model of OpenCode wildcards: * any run, ? one character, trailing ' *' optional."""
    optional = pattern.endswith(" *")
    if optional:
        pattern = pattern[:-2]
    expression = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in pattern)
    if optional:
        expression += "( .*)?"
    return re.fullmatch(expression, value, re.DOTALL) is not None


def effect(agent: str, action: str, resource: str, mode: str = "strict") -> str:
    """Last matching rule wins."""
    config = common.load_agent_map()
    result = "unset"
    for rule in common.opencode_permissions(config, config["agents"][agent]["opencode"], mode=mode):
        if matches(rule["action"], action) and matches(rule["resource"], resource):
            result = rule["effect"]
    return result


class Permissions(unittest.TestCase):
    def expect(self, cases, mode: str = "strict"):
        for agent, action, resource, wanted in cases:
            with self.subTest(agent=agent, action=action, resource=resource, mode=mode):
                self.assertEqual(effect(agent, action, resource, mode=mode), wanted)

    def test_secrets(self):
        for agent in common.load_agent_map()["agents"]:
            self.expect([(agent, "read", ".env", "ask"), (agent, "read", "api/.env.local", "ask"),
                         (agent, "read", ".env.production", "ask"), (agent, "read", ".env.test", "allow"),
                         (agent, "read", ".env.example", "allow")])

    def test_lead_can_record_base_sha(self):
        # The lead's frozen-base-SHA bookkeeping (gate.sh <base-sha>) needs rev-parse.
        self.expect([
            ("lead", "shell", "git rev-parse HEAD", "allow"),
            ("lead", "shell", "git rev-parse main", "allow"),
        ])

    def test_git_dash_c_cross_cwd_reads(self):
        # Judges/testers inspect the frozen-base diff from a cwd that may not be
        # the repo and reach for `git -C <path> <verb>`; verb-adjacent patterns
        # (`git diff *`) missed the prefix and fell to base deny / shell_ask.
        self.expect([
            ("reviewer", "shell",
             "git -C D:\\CodeBase\\Fresh-Picks-Next-New diff --stat 3c81d27 5bbddfa", "allow"),
            ("security-auditor", "shell", "git -C /repo log --oneline 3c81d27..5bbddfa", "allow"),
            ("tester", "shell", "git -C D:\\repo show HEAD", "allow"),
            ("debugger", "shell", "git -C D:\\repo rev-parse HEAD", "allow"),
            # Dangerous -C forms must not inherit the read allow: executors ask,
            # read-only judges deny.
            ("reviewer", "shell", "git -C D:\\repo push origin main", "deny"),
            ("security-auditor", "shell", "git -C D:\\repo reset --hard", "deny"),
            ("tester", "shell", "git -C D:\\repo push origin main", "ask"),
            ("tester", "shell", "git -C D:\\repo reset --hard", "ask"),
        ])

    def test_shell_star_rules_emit_bare_companions(self):
        # OpenCode matcher generations differ on trailing " *": older builds do not
        # treat it as an optional suffix, so bare invocations ("npm run build") fell
        # through to the base deny. Every starred shell rule must carry an exact
        # bare companion so the ruleset behaves identically on both generations.
        config = common.load_agent_map()
        for name, agent in config["agents"].items():
            if "opencode" not in agent:
                continue
            for mode in ("strict", "autonomous"):
                rules = common.opencode_permissions(config, agent["opencode"], mode=mode)
                for index, rule in enumerate(rules):
                    if rule["action"] == "shell" and rule["resource"].endswith(" *"):
                        with self.subTest(agent=name, mode=mode, resource=rule["resource"]):
                            self.assertEqual(
                                rules[index + 1],
                                {"action": "shell", "resource": rule["resource"][:-2],
                                 "effect": rule["effect"]},
                            )

    def test_edit_ownership(self):
        self.expect([
            ("lead", "edit", "docs/TASKS.md", "allow"),
            ("lead", "edit", ".agents/tasks/login.md", "allow"),
            # Solo lane (ADR-0003 D3): lead codes small diffs in-session;
            # protected spec docs stay denied — lead must not gate its own work.
            ("lead", "edit", "src/app.ts", "allow"),
            ("lead", "edit", "docs/SECURITY.md", "deny"),
            ("lead", "edit", "docs/TECH-STACK.md", "deny"),
            ("lead", "edit", "docs/adr/0001-db.md", "deny"),
            ("lead", "edit", "AGENTS.md", "ask"),
            ("lead", "edit", ".env", "ask"),
            ("lead", "edit", ".env.example", "allow"),
            ("architect", "edit", "docs/adr/0001-db.md", "allow"),
            ("architect", "edit", "src/app.ts", "deny"),
            ("architect", "edit", "README.md", "deny"),
            ("implementer", "edit", "src/app.ts", "allow"),
            ("implementer", "edit", "README.md", "allow"),
            ("implementer", "edit", "docs/TECH-STACK.md", "deny"),
            ("implementer", "edit", "docs/SECURITY.md", "deny"),
            ("implementer", "edit", "docs/PRD.md", "allow"),
            ("implementer", "edit", "docs/API-CONTRACTS.md", "allow"),
            ("implementer", "edit", "docs/TASKS.md", "deny"),
            ("implementer", "edit", "AGENTS.md", "ask"),
            ("implementer", "edit", "CLAUDE.md", "allow"),
            ("implementer", "edit", ".opencode/agents/reviewer.md", "ask"),
            ("implementer", "edit", ".env", "ask"),
            ("implementer", "edit", ".env.local", "ask"),
            ("implementer", "edit", ".env.production", "ask"),
            ("implementer", "edit", ".env.example", "allow"),
            ("tester", "edit", "tests/test_api.py", "allow"),
            ("tester", "edit", "tests/fixtures/users.json", "allow"),
            ("tester", "edit", "playwright/.auth/user.json", "allow"),
            ("tester", "edit", "auth.setup.ts", "allow"),
            ("tester", "edit", "tests/probes/probe.ts", "allow"),
            ("tester", "edit", "playwright.config.ts", "allow"),
            ("tester", "edit", ".agents/tmp/check.js", "allow"),
            ("tester", "edit", "src/auth/login.test.ts", "allow"),
            ("tester", "edit", "src/auth/login.ts", "deny"),
            ("reviewer", "edit", "src/app.ts", "deny"),
            ("security-auditor", "edit", "src/app.ts", "deny"),
            ("debugger", "edit", "src/app.ts", "deny"),
            ("debugger", "edit", ".agents/tmp/probe.js", "allow"),
        ])

    def test_shell(self):
        self.expect([
            # ADR-0003 D2/D3 (amended): lead inspects via readonly shell, runs
            # tests, and commits its solo lane un-prompted — and carries the
            # executors' ask floor: anything outside the allow-list (including
            # approval-gate commands) prompts the human instead of hard-denying.
            # The lead is the main-session agent — the only one that can surface
            # a prompt — so a hard deny forced manual execution (real-session RCA).
            ("lead", "shell", "git status", "allow"),
            ("lead", "shell", "git diff --stat", "allow"),
            ("lead", "shell", "git commit -m fix", "allow"),
            ("lead", "shell", "git add src", "allow"),
            ("lead", "shell", "npm test", "allow"),
            # ADR-0003 D9: the gate line the lead routes from — scoped to the
            # gate script only; any other bash invocation asks.
            ("lead", "shell", "bash scripts/gate.sh abc123", "allow"),
            ("lead", "shell", "bash -c rm -rf build", "ask"),
            ("lead", "shell", "git push origin main", "ask"),
            ("lead", "shell", "git merge feat/x", "ask"),
            ("lead", "shell", "Remove-Item build", "ask"),
            ("lead", "shell", "npm install", "ask"),
            # Architect (real-session RCA): read-only git inspection + own-lane
            # commit allowed; push/merge/other shell hard-denied (subagent —
            # prompts can't surface; the lead owns branch lifecycle).
            ("architect", "shell", "git status", "allow"),
            ("architect", "shell", "git rev-parse HEAD", "allow"),
            ("architect", "shell", "git add .agents/tasks/plan.md", "allow"),
            ("architect", "shell", "git commit -m plan", "allow"),
            ("architect", "shell", "git push origin main", "deny"),
            ("architect", "shell", "npm install", "deny"),
            ("reviewer", "shell", "git status", "allow"),
            ("reviewer", "shell", "git diff main...HEAD", "allow"),
            ("reviewer", "shell", "Select-String foo bar", "allow"),
            ("reviewer", "shell", "Get-ChildItem src", "allow"),
            ("reviewer", "shell", "rg foo src", "allow"),
            # H2: judges stay read-only — anything outside the read-only
            # allow-list is denied, not asked.
            ("reviewer", "shell", "npm test", "deny"),
            ("reviewer", "list", "src", "allow"),
            ("security-auditor", "shell", "Select-String secret src", "allow"),
            ("security-auditor", "shell", "npm audit", "deny"),
            ("security-auditor", "list", "src", "allow"),
            ("implementer", "shell", "npm test", "allow"),
            ("implementer", "shell", "npm run typecheck", "allow"),
            ("implementer", "shell", "npm run verify:dev", "allow"),
            ("implementer", "shell", "git push origin main", "ask"),
            ("tester", "shell", "pytest -q", "allow"),
            ("tester", "shell", "npm run test:e2e", "allow"),
            ("tester", "shell", "npx playwright test", "allow"),
            ("debugger", "shell", "rm -rf build", "ask"),
        ], mode="strict")
        # In autonomous mode, routine shell/scripts incl. push/merge are allowed
        # (user decision 2027-01-02), while history rewrites/publish/deploy still ask
        self.expect([
            ("implementer", "shell", "python app.py", "allow"),
            ("implementer", "shell", "git push origin main", "allow"),
            ("implementer", "shell", "git push", "allow"),
            ("implementer", "shell", "git merge feat/x", "allow"),
            ("implementer", "shell", "git reset --hard HEAD~1", "ask"),
            ("tester", "shell", "python test_api.py", "allow"),
            ("tester", "shell", "git push origin main", "allow"),
            ("reviewer", "shell", "npm audit", "deny"),
            # Lead's ask floor swaps to shell_autonomous in autonomous mode:
            # routine shell incl. push/merge allowed, gate verbs still ask.
            ("lead", "shell", "python app.py", "allow"),
            ("lead", "shell", "npm install", "allow"),
            ("lead", "shell", "git push origin main", "allow"),
            ("lead", "shell", "git push", "allow"),
            ("lead", "shell", "git merge feat/x", "allow"),
            ("lead", "shell", "git rebase main", "ask"),
            # Architect carries no ask floor in either mode: docs-lane commit
            # stays allowed, push stays hard-denied.
            ("architect", "shell", "git commit -m plan", "allow"),
            ("architect", "shell", "git push origin main", "deny"),
        ], mode="autonomous")

    def test_env_shell_guard(self):
        """H1: no agent may read env files through the shell; the read tool's
        ask/allow behavior (test_secrets) is untouched. Fail-closed: even
        .env.example is denied via shell."""
        agents = common.load_agent_map()["agents"]
        denied = [(agent, "shell", cmd, "deny")
                  for agent in agents
                  for cmd in ("cat .env", "Get-Content .env.local", "head -50 .env.production",
                              "git diff .env", "cat config/.env", "cat .env.example")]
        self.expect(denied, mode="strict")
        self.expect(denied, mode="autonomous")
        # Positive controls: ordinary inspection is unaffected.
        self.expect([
            ("implementer", "shell", "cat src/app.ts", "allow"),
            ("architect", "shell", "cat README.md", "allow"),
            ("tester", "shell", "cat tests/test_api.py", "allow"),
            ("reviewer", "shell", "rg TODO src", "allow"),
            ("implementer", "shell", "git status", "allow"),
        ])

    def test_env_guard_is_the_final_set(self):
        """env_guard denies must run after every shell-allow set (last match wins)."""
        for name, agent in common.load_agent_map()["agents"].items():
            with self.subTest(agent=name):
                self.assertEqual(agent["opencode"]["sets"][-1], "env_guard")

    def test_judges_have_no_shell_grants(self):
        """H2: reviewer and security-auditor stay read-only on every platform."""
        config = common.load_agent_map()
        for name in ("reviewer", "security-auditor"):
            with self.subTest(agent=name):
                claude = yaml.safe_load(common.render_agent(config, name, "claude").split("---\n")[1])
                self.assertNotIn("Bash", claude["tools"])
                antigravity = yaml.safe_load(common.render_agent(config, name, "antigravity").split("---\n")[1])
                self.assertNotIn("run_command", antigravity["tools"])
                self.expect([(name, "shell", "git status", "allow"),
                             (name, "shell", "python -c", "deny")])

    def test_tool_output_stays_readable(self):
        saved = "~/.local/share/opencode/tool-output/tool_1"
        for agent in common.load_agent_map()["agents"]:
            self.expect([(agent, "external_directory", saved, "allow")])
        self.expect([("reviewer", "external_directory", "/etc/*", "ask"),
                     ("lead", "external_directory", "/etc/*", "deny")])

    def test_delegation_and_tools(self):
        self.expect([
            ("lead", "subagent", "security-auditor", "allow"),
            ("lead", "subagent", "general", "deny"),
            ("lead", "question", "*", "allow"),
            ("lead", "skill", "project-ops", "allow"),
            ("lead", "skill", "backend-engineering", "deny"),
            ("implementer", "subagent", "reviewer", "deny"),
            ("implementer", "question", "*", "allow"),
            ("implementer", "github_create_pull_request", "*", "ask"),
            ("implementer", "playwright_browser_click", "*", "allow"),
            ("reviewer", "github_create_pull_request", "*", "deny"),
            ("reviewer", "context7_query-docs", "*", "allow"),
            ("architect", "gh_grep_searchGitHub", "*", "allow"),
            ("tester", "playwright_browser_click", "*", "allow"),
            ("reviewer", "playwright_browser_click", "*", "deny"),
        ])

    def test_lead_inspection_and_solo_scope(self):
        """ADR-0003 D2/D3: lead reads/greps freely (solo lane + gate-line
        inspection), keeps the env read prompts, and keeps no browser or
        general shell. Other agents' read posture is unchanged."""
        self.expect([
            ("lead", "read", "app/main_routes.py", "allow"),
            ("lead", "read", "src/app.ts", "allow"),
            ("lead", "read", "AGENTS.md", "allow"),
            ("lead", "read", "README.md", "allow"),
            ("lead", "read", "docs/TASKS.md", "allow"),
            ("lead", "read", ".agents/tasks/009-review.md", "allow"),
            ("lead", "read", "docs/.env", "ask"),
            ("lead", "read", "api/.env.example", "allow"),
            ("lead", "grep", "app/main_routes.py", "allow"),
            ("lead", "grep", "AGENTS.md", "allow"),
            ("lead", "grep", "docs/TASKS.md", "allow"),
            ("lead", "list", ".agents/tasks", "allow"),
            ("lead", "glob", "app/*.py", "allow"),
            ("reviewer", "read", "app/main_routes.py", "allow"),
            ("architect", "read", "app/models.py", "allow"),
        ])


class Rendering(unittest.TestCase):
    def test_every_agent_renders_valid_frontmatter(self):
        config = common.load_agent_map()
        for name, agent in config["agents"].items():
            for target in agent.get("targets", common.TARGETS):
                with self.subTest(agent=name, target=target):
                    text = common.render_agent(config, name, target)
                    meta = yaml.safe_load(text.split("---\n")[1])
                    self.assertEqual(meta["description"], agent["description"])
                    self.assertNotIn("{{include:", text)
                    if target == "claude":
                        # ADR-0003 D12: no skills: frontmatter — helpers load
                        # skill bodies on demand, never preloaded.
                        self.assertNotIn("skills", meta)

    def test_lead_guardrails_present(self):
        lead = common.agent_body("lead")
        agents_md = common.read(common.TEMPLATES / "AGENTS.md")
        for text in (lead, agents_md):
            self.assertIn("Review / Audit", text)
            self.assertIn("post-compaction", text.lower())
        self.assertIn("Solo lane", lead)
        self.assertIn("Explore → Plan → Code → Verify → Commit", lead)
        self.assertIn("Spin-loop circuit breaker", lead)
        # ADR-0003 D16: verdicts only for critical/high — no per-finding table.
        for text in (lead, agents_md):
            self.assertNotIn("Every finding gets a verdict", text)
            self.assertIn("critical`/`high` findings get a verdict", text)
        # ADR-0003 D10/D11: judges dispatch in one turn; parallel implementers
        # are on by default in the team lane (user directive after ADR-0003).
        # The Parallel default tracks the user-declared max-running ceiling.
        self.assertIn("in one turn", lead)
        self.assertIn("on by default", lead)
        self.assertNotIn("off by default", lead)
        self.assertIn("Parallel: 5", lead)
        tester = common.agent_body("tester")
        self.assertIn("after the implementer's commit", tester)
        self.assertIn("Parallel spec-test", tester)

    def test_task_template_core_fields(self):
        # ADR-0003 D13: core template carries the resume fields incl. base SHA;
        # non-core sections live in the append-when-applicable companion.
        tpl = common.read(common.TEMPLATES / ".agents" / "tasks" / "TEMPLATE.md")
        for field in ("Base SHA", "## Context summary", "## Acceptance criteria",
                      "## Files in scope", "## Goal", "## Plan", "## Open questions",
                      "## Next step"):
            self.assertIn(field, tpl)
        self.assertNotIn("## Handoff notes", tpl)
        self.assertNotIn("## Constraints", tpl)
        debug = common.read(common.TEMPLATES / ".agents" / "tasks" / "TEMPLATE-DEBUG.md")
        self.assertIn("## Handoff notes", debug)
        self.assertIn("## Constraints and assumptions", debug)
        opencode_cfg = common.load_jsonc(common.TEMPLATES / "opencode.jsonc")
        self.assertEqual(opencode_cfg["default_agent"], "lead")
        explore_perms = opencode_cfg["agents"]["explore"]["permissions"]
        self.assertIn({"action": "shell", "resource": "*", "effect": "deny"}, explore_perms)
        self.assertIn({"action": "edit", "resource": "*", "effect": "deny"}, explore_perms)

    def test_dangerous_command_gates_stay_in_sync(self):
        """The push/publish/deploy ask-list is hand-maintained in three files —
        agent_map.yaml, opencode.jsonc, .claude/settings.json — pin them together."""
        config = common.load_agent_map()
        autonomous = {rule[1][:-2] for rule in config["permission_sets"]["shell_autonomous"]
                      if rule[0] == "shell" and rule[2] == "ask" and rule[1].endswith(" *")}
        opencode_cfg = common.load_jsonc(common.TEMPLATES / "opencode.jsonc")
        top_level = {entry["resource"][:-2] for entry in opencode_cfg["permissions"]
                     if entry["action"] == "shell" and entry["effect"] == "ask"
                     and entry["resource"].endswith(" *")}
        settings = json.loads((common.TEMPLATES / ".claude" / "settings.json").read_text(encoding="utf-8"))
        claude = {entry.removeprefix("Bash(").removesuffix(")")[:-2]
                  for entry in settings["permissions"]["ask"] if entry.startswith("Bash(")}
        self.assertTrue(autonomous, "no dangerous-command ask rules found to compare")
        self.assertEqual(autonomous, top_level, "opencode.jsonc drifted from agent_map.yaml")
        self.assertEqual(autonomous, claude, ".claude/settings.json drifted from agent_map.yaml")

    def test_mcp_servers_stay_in_sync(self):
        """MCP servers are hand-maintained in three files with platform-specific
        shapes (url vs serverUrl, command list vs command+args) — pin the shared
        subset, URLs, and launch commands together."""
        opencode_servers = common.load_jsonc(common.TEMPLATES / "opencode.jsonc")["mcp"]["servers"]
        claude_servers = json.loads((common.TEMPLATES / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
        antigravity_servers = json.loads((common.TEMPLATES / ".agents" / "mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]
        # `github` is opencode-only (disabled, needs GITHUB_MCP_TOKEN); the
        # other three must exist in every format.
        self.assertEqual(set(opencode_servers) - {"github"}, set(claude_servers), ".mcp.json drifted from opencode.jsonc")
        self.assertEqual(set(claude_servers), set(antigravity_servers), ".agents/mcp_config.json drifted from .mcp.json")
        for name in ("context7", "gh_grep"):
            url = opencode_servers[name]["url"]
            self.assertEqual(claude_servers[name]["url"], url, f"{name} URL drifted in .mcp.json")
            self.assertEqual(antigravity_servers[name]["serverUrl"], url, f"{name} URL drifted in .agents/mcp_config.json")
        playwright = opencode_servers["playwright"]["command"]
        self.assertEqual(playwright, ["npx"] + claude_servers["playwright"]["args"], "playwright command drifted in .mcp.json")
        self.assertEqual(playwright, ["npx"] + antigravity_servers["playwright"]["args"], "playwright command drifted in .agents/mcp_config.json")

    def test_repository_is_consistent(self):
        self.assertEqual(quiet(validate.main, []), 0)


class Validator(unittest.TestCase):
    def test_placeholder_check_ignores_word_suffixes(self):
        # Regression guard: `[todos-server]` is a real SDK example link
        # (mcp-builder v2 reference), not a `[TODO]` marker — the check
        # needs a word boundary after TODO.
        self.assertIsNone(validate.PLACEHOLDER.search("[todos-server](https://example.com/todos-server)"))
        self.assertIsNotNone(validate.PLACEHOLDER.search("[TODO: fill this in]"))
        self.assertIsNotNone(validate.PLACEHOLDER.search("Status: TBD"))


class Sync(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve()

    def run_sync(self, *options):
        return quiet(sync.main, [str(self.project), *options])

    def test_install_is_complete_and_repeatable(self):
        self.assertEqual(self.run_sync("--targets", "opencode,claude,antigravity", "--skills", "all"), 0)
        for path in ("AGENTS.md", "CLAUDE.md", "opencode.jsonc", "docs/MEMORY.md",
                     ".opencode/agents/lead.md", ".claude/agents/reviewer.md",
                     ".agents/agents/security-auditor.md",
                     ".agents/skills/backend-engineering/SKILL.md",
                     ".agents/skills/canvas-design/SKILL.md",
                     ".agents/tasks/TEMPLATE.md", ".agents/tasks/TEMPLATE-DEBUG.md",
                     "scripts/gate.sh", "scripts/verify-dev.sh", "risk.yaml"):
            self.assertTrue((self.project / path).is_file(), path)
        self.assertFalse((self.project / ".claude/agents/lead.md").exists())
        self.assertEqual(self.run_sync("--targets", "opencode,claude,antigravity", "--skills", "all", "--check"), 0)

    def test_defaults_to_opencode_and_core_pack(self):
        self.assertEqual(self.run_sync(), 0)
        self.assertTrue((self.project / ".opencode/agents/lead.md").is_file())
        self.assertTrue((self.project / ".agents/skills/backend-engineering/SKILL.md").is_file())
        self.assertFalse((self.project / ".agents/skills/canvas-design").exists())
        self.assertFalse((self.project / ".claude").exists())
        self.assertFalse((self.project / ".agents/agents").exists())
        self.assertEqual(self.run_sync("--check"), 0)

    def test_check_writes_nothing(self):
        self.assertEqual(self.run_sync("--check"), 1)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_local_edits_are_protected(self):
        self.run_sync()
        agent = self.project / ".opencode/agents/tester.md"
        agent.write_text("mine\n", encoding="utf-8")
        self.assertEqual(self.run_sync(), 1)
        self.assertEqual(agent.read_text(encoding="utf-8"), "mine\n")
        self.assertEqual(self.run_sync("--force"), 0)
        self.assertNotEqual(agent.read_text(encoding="utf-8"), "mine\n")

    def test_existing_project_files_are_kept(self):
        (self.project / "AGENTS.md").write_text("custom\n", encoding="utf-8")
        self.assertEqual(self.run_sync(), 0)
        self.assertEqual((self.project / "AGENTS.md").read_text(encoding="utf-8"), "custom\n")

    def test_dangling_default_agent_is_detected(self):
        # A kept opencode.jsonc must not point default_agent at an agent this
        # run will not render (e.g. leftover from a pre-rename install).
        (self.project / "opencode.jsonc").write_text('{ "default_agent": "orchestrator" }', encoding="utf-8")
        warning = sync.dangling_default_agent(self.project, ["opencode"])
        self.assertIsNotNone(warning)
        self.assertIn("orchestrator", warning)
        # A rendered agent is fine.
        (self.project / "opencode.jsonc").write_text('{ "default_agent": "lead" }', encoding="utf-8")
        self.assertIsNone(sync.dangling_default_agent(self.project, ["opencode"]))
        # Non-opencode targets never inspect opencode.jsonc.
        self.assertIsNone(sync.dangling_default_agent(self.project, ["claude"]))

    def test_dangling_default_agent_warns_without_breaking_sync(self):
        self.assertEqual(self.run_sync("--targets", "opencode"), 0)
        (self.project / "opencode.jsonc").write_text('{ "default_agent": "orchestrator" }', encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = sync.main([str(self.project), "--targets", "opencode", "--check"])
        self.assertEqual(code, 0)  # a warning must not flip the exit code
        self.assertIn("warn:", err.getvalue())
        self.assertIn("orchestrator", err.getvalue())

    def test_single_target(self):
        self.assertEqual(self.run_sync("--targets", "opencode"), 0)
        self.assertFalse((self.project / ".claude").exists())
        self.assertFalse((self.project / ".agents/agents").exists())

    def test_group_selector(self):
        """Every catalogue group is selectable by slug and by display name."""
        catalogue = yaml.safe_load((ROOT / "catalogue.yaml").read_text(encoding="utf-8"))["skills"]
        groups = sorted({s["group"] for s in catalogue})
        self.assertTrue(groups)
        for group in groups:
            with self.subTest(group=group):
                members = [s["id"] for s in catalogue if s["group"] == group]
                selected = sync.select_skills(sync.group_slug(group))
                self.assertEqual([s["id"] for s in selected], members)
                self.assertEqual(sync.select_skills(group), selected)
        with self.assertRaises(ValueError):
            sync.select_skills("not-a-group")

    def test_office_schema_trees_stay_identical(self):
        """vendor/office/ is the single committed copy of the office schemas
        (39 XSDs + validators + helpers). Pin its aggregate hash so a silent
        schema edit fails CI, then fan it out via sync and verify every
        installed office skill receives an identical scripts/office/ tree."""
        vendor = common.ROOT / "vendor" / "office"
        entries = sorted((p.relative_to(vendor).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest())
                         for p in vendor.rglob("*") if p.is_file())
        pairs = "\n".join(f"{rel}  {digest}" for rel, digest in entries)
        self.assertEqual(
            hashlib.sha256(pairs.encode("utf-8")).hexdigest(),
            "4cbaf6995ed7cb4b30c783a1a4c41954b4c2aba27c568170d0b2f72081cfbb97",
            "vendor/office aggregate hash drifted — review the change, then update the pin")

        self.assertEqual(self.run_sync("--targets", "opencode,claude",
                                       "--skills", "docx-documents,pptx-presentations,xlsx-spreadsheets"), 0)
        skills = ("docx-documents", "pptx-presentations", "xlsx-spreadsheets")
        trees = {}
        for directory in (".agents/skills", ".claude/skills"):
            for skill in skills:
                office = self.project / directory / skill / "scripts" / "office"
                trees[f"{directory}/{skill}"] = {p.relative_to(office).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                                 for p in office.rglob("*") if p.is_file()}
        reference_name = f".agents/skills/{skills[0]}"
        reference = trees[reference_name]
        self.assertTrue(reference, f"{reference_name}/scripts/office not fanned out — wrong path?")
        for name, tree in trees.items():
            self.assertEqual(set(tree), set(reference), f"{name}: scripts/office file list drifted from {reference_name}")
            for rel, digest in sorted(reference.items()):
                self.assertEqual(tree[rel], digest, f"{name}/scripts/office/{rel} differs from {reference_name}")


@unittest.skipIf(shutil.which("bash") is None, "bash not available")
class GateScript(unittest.TestCase):
    """Functional pins for the injected gate script (ADR-0003 D9).

    Runs the real scripts/gate.sh in a throwaway git repo — lane math,
    risk-path matching, and the fail-loud contract must hold for real,
    not just as string pins. Skipped when bash is unavailable.
    """

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name).resolve()
        (self.project / "scripts").mkdir()
        shutil.copyfile(common.TEMPLATES / "scripts" / "gate.sh",
                        self.project / "scripts" / "gate.sh")
        shutil.copyfile(common.TEMPLATES / "risk.yaml", self.project / "risk.yaml")
        # Raw template form: unfilled choice list + declared default -> standard.
        self.write("AGENTS.md", "# Test\n\n- Mode: `prototype | standard | production` (default: `standard`)\n")
        self.write("README.md", "# t\n")
        self.git("init", "-q", "-b", "main", ".")
        self.git("config", "user.email", "t@t.t")
        self.git("config", "user.name", "t")
        self.git("add", "-A")
        self.git("commit", "-qm", "init")
        self.base = self.git_out("rev-parse", "HEAD").strip()

    def write(self, relative, text):
        # write_bytes keeps fixtures LF on every platform — bash and git both
        # expect the repo-side files to be Unix-clean.
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.project, check=True, capture_output=True)

    def git_out(self, *args):
        return subprocess.run(["git", *args], cwd=self.project, check=True,
                              capture_output=True, text=True).stdout

    def gate(self, *args):
        return subprocess.run(["bash", "scripts/gate.sh", self.base, *args],
                              cwd=self.project, capture_output=True, text=True)

    def test_small_docs_change_is_solo(self):
        self.write("README.md", "# t\nextra line\n")
        result = self.gate("--id", "solo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("lane=SOLO", result.stdout)
        self.assertIn("mode=standard", result.stdout)  # default from the raw template line
        self.assertNotIn("warn=", result.stdout)
        self.assertTrue((self.project / ".agents/run/solo/diff.patch").is_file())

    def test_boundary_paths_raise_risk_and_lane(self):
        self.write("src/auth/login.ts", "export const x = 1;\n")
        self.write("src/auth/login.test.ts", "test\n")
        result = self.gate("--id", "boundary")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("risk=boundary", result.stdout)
        self.assertIn("lane=JUDGED", result.stdout)

    def test_code_change_without_tests_is_not_solo(self):
        self.write("src/util.ts", "export const z = 1;\n")
        result = self.gate("--id", "notests")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("tests=no", result.stdout)
        self.assertNotIn("lane=SOLO", result.stdout)

    def test_missing_risk_yaml_fails_loud(self):
        (self.project / "risk.yaml").unlink()
        result = self.gate("--id", "missing")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("gate: ERROR"), result.stdout)


class Import(unittest.TestCase):
    def test_parses_blocks(self):
        text = "<<<FILE: skill-source/debugging/SKILL.md>>>\nbody\n<<<END FILE>>>\n"
        files = import_skill.resolve(import_skill.parse_text(text))
        self.assertEqual(files, {"skill-source/debugging/SKILL.md": "body\n"})

    def test_rejects_truncated_reply(self):
        with self.assertRaises(ValueError):
            import_skill.parse_text("<<<FILE: skill-source/debugging/SKILL.md>>>\nbody\n")

    def test_rejects_unsafe_or_unknown_paths(self):
        for path in ("../x.md", "skill-source/../x.md", "skill-source/unknown/SKILL.md",
                     "skill-source/debugging/references/extra.md",
                     "skill-source/debugging/run.sh"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                import_skill.resolve([(path, "x")])


if __name__ == "__main__":
    unittest.main()
