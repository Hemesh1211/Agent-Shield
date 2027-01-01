# Contributing to AgentShield

Try a small change that you can demonstrate with synthetic data. For example, if an educational question is blocked, show the expected decision and the actual one. Include the language and role.

## Before you open an issue

Read [SECURITY.md](SECURITY.md). Keep real prompts, tokens, user records, database files and backups private. For a suspected vulnerability, use the repository’s private reporting option if available. Avoid public disclosure of sensitive details.

## Local checks

Create a branch from current main. Use Python 3.12 and Node.js 24 to match the Verify workflow. In Windows PowerShell, run these commands from a clean development checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt pytest
npm ci
npm run build
.\.venv\Scripts\python.exe -m pytest -q
git status --short
```

The frontend build writes to dist, which Docker copies into the image. Check generated changes before staging. For documentation changes, preview Markdown and check links. For a permission change, test both an allowed and a denied role.

## Pull request

Explain the problem, the change and how you checked it. Include a redacted screenshot for visual changes. For detector changes, report false positives and misses separately, and identify any examples used for tuning. Review the staged diff before pushing.
