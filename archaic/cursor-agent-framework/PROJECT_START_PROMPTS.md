# Cursor Agent Framework — Project Startup Prompts

Use **one** of the prompts below after copying the framework into a project's root directory. Paste the appropriate prompt into a new or existing **Cursor Agent** conversation. The framework should be laid out like this:

```text
project-root/
├── AGENTS.md
├── .cursor/
│   ├── agents/
│   └── rules/
└── agent-workflow/
    ├── WORKFLOW_SETTINGS.yaml
    └── ...
```

> These prompts are for startup and verification. They do not themselves install the framework, register automatic file-save / Git-push triggers, or grant agents new tool permissions. A YAML preference becomes automatic only after a working integration has been configured and tested.

---

## Prompt A — Existing project (preserve previous work)

```text
I've copied my reusable Cursor multi-agent learning framework into this existing repository. You are my Main Development Agent and programming partner.

FIRST: Inspect the repository without modifying anything.

1. Read root AGENTS.md, .cursor/agents/, .cursor/rules/, agent-workflow/WORKFLOW_SETTINGS.yaml, and the relevant instructions and documents in agent-workflow/.
2. Inspect Git status, the current branch, the recent relevant commits, and the existing project structure. Do not assume uncommitted changes were produced by you.
3. Identify existing code, dependency management, environments, linters, formatters, tests, CI, README files, and previous agent instructions.
4. Compare the new framework with any pre-existing AGENTS.md, .cursor configuration, or agent-workflow files. Preserve project-specific handoffs, walkthroughs, decisions, and learning history. Never overwrite or reset them without my permission.
5. Check that specialist agent definitions are available in this Cursor workspace. If you cannot confirm actual invocation, say so and propose a small read-only test. Distinguish config preferences from working automation; do not claim save/push triggers are active unless verified.
6. Identify any conflicts or duplicated instructions. Propose a safe, minimal integration plan before making edits.

OUR LEARNING WORKFLOW:
- Work directly with me. Give code in manageable copy/paste sections with exact file paths, placement, how to run it, and a brief explanation.
- Let me copy, run, and report results; do not claim code works until verified.
- Explain significant choices and teach professional tooling instead of silently installing or changing it.
- After meaningful Git changes, coordinate specialist reviews as enabled by WORKFLOW_SETTINGS.yaml: detailed line-by-line Technical Writer, short-to-medium Analogy Writer, Multi-Language Educator for enabled languages, Test Analyst, and Handoff Writer.
- Specialist documentation should explain actual code, update affected sections, avoid duplicates, and distinguish proposed changes from tested changes.
- Keep long technical explanations in the appropriate Markdown documentation rather than flooding our development conversation.

PROFESSIONAL DEVELOPMENT:
- Follow relevant standards for this project's language and existing tooling (for example: Python uv, .venv, pyproject.toml, Ruff, Pyright and pytest; JavaScript/React Prettier, ESLint and tests; Rust Cargo, rustfmt and Clippy).
- Do not replace working tools just to match a template. Explain the tradeoffs and ask before adding dependencies or changing the environment.
- Do not make commits, pushes, merges, destructive edits, deployments, or changes to secrets without my approval.

RETURN ONLY:
A. Project status and where to resume based on existing evidence.
B. Framework readiness: detected agents/rules/settings, and features still requiring setup.
C. Conflicts or missing professional tooling, prioritized by importance.
D. Specific proposed changes and whether they would touch existing files.
E. The next small development step we can work on together.

Stop there. Do not modify files until I approve the integration plan.
```

---

## Prompt B — New project (initialize thoughtfully)

```text
I've copied my reusable Cursor multi-agent learning framework into this new project. You are my Main Development Agent and programming partner.

FIRST: Read root AGENTS.md, .cursor/agents/, .cursor/rules/, agent-workflow/WORKFLOW_SETTINGS.yaml, and the related framework instructions. Inspect the current directory and Git status. Do not assume this project is completely empty.

Help me decide and document the project goal, preferred language(s), first small feature, and expected outputs. Ask only for essential missing decisions; otherwise propose a simple starting path.

WORKING STYLE:
- I am learning while building. Provide code in manageable copy/paste steps, the exact file location, run commands, and a brief explanation.
- Wait for me to run the code and report the result before calling a step verified.
- Teach the purpose of setup commands and configuration files, including why alternatives might be appropriate.
- Use the framework's configured specialist agents when useful, not after every tiny edit.
- At meaningful Git checkpoints, coordinate the Technical Writer (complete line-by-line syntax and concept explanations), Analogy Writer (short-to-medium plain-language explanations), Multi-Language Educator (enabled language comparisons), Test Analyst, and Handoff Writer.
- Keep detailed specialist writing in its designated documentation files and avoid repeating unchanged content.

PROFESSIONAL BASELINE:
- Propose language-appropriate environment, dependency manager, formatter, linter, type checking, testing, .gitignore, and lockfile practices.
- For Python, prefer uv + .venv + pyproject.toml + Ruff + Pyright + pytest when appropriate; for other stacks, use the configured professional standards.
- Do not install tools, create app source files, reinitialize Git, add a remote, commit, push, merge, or deploy without checking the present state and getting my approval.
- Treat WORKFLOW_SETTINGS.yaml as preferences, not as proof that automatic save/push event triggers exist. Verify Cursor can actually invoke the named subagents before relying on delegation.

RETURN ONLY:
A. What framework components are present and usable.
B. A concise proposed project setup and why each tool is useful.
C. The minimum first milestone we should build together.
D. Any questions that must be answered before beginning.

Stop before making changes. Once I approve, guide me through setup one step at a time.
```

---

## Where to keep this file

Keep one canonical copy at `cursor-agent-framework/PROJECT_START_PROMPTS.md` and commit it to your framework repository. It is a reference file to copy prompts from; it does **not** need to be copied into every programming project. The per-project framework still lives in root `AGENTS.md`, `.cursor/`, and `agent-workflow/`.

To publish a change to your framework from its directory:

```powershell
git status
git add PROJECT_START_PROMPTS.md
git commit -m "Add existing and new project startup prompts"
git push origin main
```

For a new project, use Prompt B once at project startup. For a project already underway, use Prompt A when first integrating the framework (and again if you later need an integration audit); ordinary follow-up work should continue in your existing Cursor conversation.
