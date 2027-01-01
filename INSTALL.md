# AgentShield 2.1
Local authorization, document retrieval and security review for one assistant. Graphite and blue React console, FastAPI, SQLite and the existing Windows Ollama service. Educational software for synthetic examples. No paid API or second model installation is required.

![AgentShield dashboard](docs/screens/01-console.png)

## Windows upgrade from 2.0

1. Keep the working 2.0 folder and encrypted archive. Before switching, save a fresh backup under a new filename if your data has changed. Keep a separate copy away from the project.
2. Extract the release directly into D:\cyberprojects. The folder with Upgrade.cmd must be separate from the old folder. The script expects the previous Docker project in D:\cyberprojects\AgentShield-2.0\AgentShield-2.0. Confirm this matches your installation. Leave Docker Desktop and Windows Ollama running. Exit any native AgentShield server.
3. In the NEW folder run Upgrade.cmd once. It builds first, stops the old Compose project, mounts its data read-only and copies the database with SQLite. It checks row counts, the audit chain and database integrity. Sign-in sessions are cleared in the copy. It refuses to overwrite an existing database. Do not run Start.cmd before migrating.
4. Open http://127.0.0.1:8000 and refresh with Ctrl+Shift+R. Sign in with the existing admin. If prompted to create an administrator, stop and check the database mount. Verify the user list, documents, ticket statuses, reviews and Reports → Verify integrity. New login events will increase the count.
5. Use the new folder from now on. Changes are not synchronized back to the old folder. For a manual rollback run docker compose down in the new folder and docker compose up -d --wait in the old folder. Keep both databases until you have verified the upgrade. If migration or startup fails, the script attempts to restart the old project automatically. Check docker compose ps in each folder before retrying.

For a different old path, stop the old project with docker compose down in its original folder first. From a fresh release folder run the following with Python 3.12, substituting the correct path.

    py -3.12 migrate.py "D:\cyberprojects\AgentShield-2.0\AgentShield-2.0\data\shield.db"
    docker compose up -d --build --wait

## Changes in 2.1

- Settings supports password changes with current-password confirmation. Admins can reset non-admin accounts using their own current password and a unique temporary password of at least 12 characters. Deliver the temporary password privately. It expires after 15 minutes. On first sign-in, the member must set a different password. Resetting or changing a password revokes existing sessions. There is no admin password recovery through this flow.
- The sidebar follows the current role. The dashboard groups risk by color. In-app alerts show new blocked, abstained, error, pending and revoked events while signed in. They refresh every five seconds and can be dismissed. They do not send external notifications.
- Evaluation Lab uses explicit column mapping. CSV contains metrics. JSON includes the full labeled error list. The matrix uses expected rows and predicted columns. Read [the limitations](docs/RESEARCH.md) before quoting results.
- [Sample audit PDF](docs/Sample-audit.pdf) contains synthetic events, a decision chart, risk breakdown, UTC and IST timestamps and latest investigation statuses. Reports omit prompt excerpts and review notes from the PDF. JSON and CSV may expose sensitive details.
- [Portfolio case study](docs/CASE-STUDY.md) and [captioned walkthrough](docs/Walkthrough.mp4) are included.

## Fresh installation only
Install Python 3.12 and double-click Start.cmd, or run docker compose up -d --build --wait using Docker Desktop. Visit the same address and create the first administrator immediately. Create other accounts under Settings. Use unique passwords of at least 12 characters. Do not expose the service publicly. If upgrading natively, run migrate.py first.

## Local inference
Windows uses http://127.0.0.1:11434. Docker Desktop connects to host.docker.internal. Only the console is built. Keep your existing qwen2.5:1.5b installation. The model selector lists models returned by Ollama every 30 seconds. The status shows API reachability and list latency, not GPU or generation readiness. Use only locally installed models you trust. Explicit alternatives are checked against the inventory. No model download is triggered by the selector.

Strict private retrieval is on by default. It returns a matching passage directly, even when Ollama is selected. There is no model call for that operation. When strict mode is disabled, matching references may be sent to the configured model and it may generate unsupported claims. Missing references cause abstention in both modes. This is a lexical retrieval demonstration. Relevance and truth are not guaranteed.

## Access
| Role | Permissions |
|---|---|
| Admin | Policy, accounts, sessions, all events, triage, approvals, models and personal documents |
| Analyst | Own events, private references, model and ticket requests |
| Auditor | Full audit history including masked excerpts and exports. No tool execution or document index access |
| Viewer | Event metadata with actors and content suppressed. No tools or exports |

All roles can run offline evaluations and manage their own sessions. Admin can revoke others. Device labels are reported browser strings. The only action that requires approval is creating a local ticket. Review cannot send messages or invoke external tools.

## Encrypted backups
From the new project folder stop the server. The following commands use a Python 3.12 environment. If using Docker exclusively install dependencies in a virtual environment first.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe vault.py save private.asvault
    .\.venv\Scripts\python.exe vault.py restore private.asvault --dest restored-private

Enter a unique passphrase of at least 14 characters twice. Keep it separately. Restore creates a NEW folder only. Active sessions and device labels are removed. For an isolated recovery exercise start the native app with SHIELD_DIR set to restored-private and a different port. Remove that environment variable afterward. The original database, recovery files and legacy backup.py copies remain plaintext. Keep them private. For an independent chain comparison, keep an earlier JSON export offline and run python checkpoint.py PATH_TO_TRUSTED_JSON in the environment holding the active data folder.

## Developer checks
Use Python 3.12 and Node 24. The built frontend is included.

    python -m pip install -r requirements.txt pytest
    npm ci
    npm run build
    python -m pytest -q
    python engine.py
    python fixtures.py

For browser checks install playwright and its Chromium binary. Start Uvicorn on port 8199 with SHIELD_DIR pointing to an empty disposable folder. Run python demo.py in a separate terminal. It creates test accounts and replaces screenshots. Never point demo.py at your working database. API explorer is at /docs. Use the Authorization header with Bearer followed by the session token for protected API requests.

[Research and limitations](docs/RESEARCH.md) · [Project overview](README.md) · [Validation](docs/VALIDATION.md) · [Screen walkthrough](docs/Walkthrough.mp4)
