# Hesiva-Windows — Claude Code instructions

## Scope and product

This repository is the Windows implementation of Hesiva, an offline-first desktop app for veterinary-clinic customer accounts, debts, payments, animals, reminders, reports, backups, and Veresiye 5 migration.

- Work only in this Hesiva-Windows repository.
- The Linux implementation is maintained in a separate repository. Never open, edit, sync, or otherwise operate on it during Windows work.
- Keep normal operation local and usable without Internet access. Do not add telemetry, cloud sync, tracking, or network services.
- Production data belongs under %LOCALAPPDATA%\Hesiva; never place it in the source tree, current working directory, or Program Files.
- Read PROJECT_CONTEXT.md, relevant docs/, and current implementation before making changes. Source and tests are authoritative when they contradict an older planning document; report a material mismatch.

## Architecture

Keep the dependency direction:

    UI → Services → Repositories → SQLAlchemy / SQLite

- UI code handles presentation and interaction. It must not execute SQL, call repositories directly, calculate balances independently, parse legacy databases, create backup archives, or hash passwords.
- Business validation and rules belong in services. Repositories own persistence queries. Database infrastructure owns engine, migration, and session setup.
- Use SQLAlchemy 2.x APIs and Alembic for schema changes.
- Never create a global mutable SQLAlchemy Session. Use the application context's session factory and short-lived service scopes; close/dispose resources using the established lifecycle.
- Keep each logical business operation atomic. Place transaction boundaries at the service or application operation that owns the complete action.
- Prefer explicit constructor injection and small, focused changes. Avoid new frameworks or abstractions without a demonstrated need.
- Preserve the V1 entities Customer, Animal, Transaction, and Reminder. Do not introduce inventory, medical records, cloud sync, multi-user services, or other out-of-scope systems without an approved requirement.

## Data and business rules

- Store money as signed integer kuruş, never binary floating point: positive is debt, negative is payment/credit, zero is invalid.
- Convert a positive payment entered in the UI to a negative persisted movement exactly once in the service flow.
- Derive balances from non-voided transactions. Do not add or treat a mutable customer balance as authoritative.
- Do not directly edit or physically delete financial transactions. Void incorrect movements and retain history. Archive/unarchive customers and animals; complete/cancel reminders rather than deleting history.
- Validate that a transaction's optional animal belongs to the same customer.
- Keep business dates distinct from technical timestamps. Preserve valid legacy dates, amounts, descriptions, relationships, and legacy IDs as reference metadata only.
- Apply Alembic migrations and the documented backup/recovery safeguards for schema or data migrations. Do not silently upgrade a populated user database.

## Coding and UI standards

- Baseline: Python 3.13+, PySide6/Qt, SQLite, SQLAlchemy 2.x, Alembic, Argon2id, pytest, Ruff, and PyInstaller.
- Production identifiers, comments, and developer logs are in English. User-visible UI text is normally Turkish.
- Follow the 100-character Ruff configuration and existing type-hint/style patterns. Ruff is the project formatter and linter; do not introduce another formatter.
- Add focused regression tests when behavior changes, especially for business rules, persistence, migrations, backup/restore, imports, security, and Windows behavior.
- The V1 UI is visually frozen against docs/design/V1UIFreeze.pdf; preserve its structure and interaction patterns unless a documented business or technical constraint requires a reviewed change.
- Avoid logging customer names, contact details, notes, full financial histories, passwords, hashes, or other unnecessary sensitive data.

## Security and data preservation

- Argon2id is the required password hash. Persist only the encoded hash and validated configuration in per-user config.json; never store or log a plaintext password.
- The application password is access control, not encryption of the SQLite database. Do not describe it as database-at-rest encryption.
- Keep customer data local and do not add automatic transmission. Treat database files, backups, printed statements, PDFs, and exports as sensitive.
- Open Veresiye 5 source files read-only. Reject unknown formats rather than guessing, and do not modify the source.
- Create backups through SQLite's Online Backup API or the existing safe snapshot implementation, then validate before reporting success. Do not raw-copy an active SQLite database.
- Preserve the restore recovery journal and paired database/config rollback behavior. Do not bypass validation, recovery backups, locking, or sidecar checks.
- Never delete user/business data as cleanup. Do not alter user databases, backups, imports, or reports unless the task explicitly requires it.

## Windows and platform separation

- This repository targets Windows 11 x64. Windows paths, durability behavior, SQLite/file-handle semantics, Qt plugin payloads, PDF/printing, and packaging require Windows-aware implementation and verification.
- Active packaging foundation: packaging/Hesiva.spec, packaging/pyinstaller_support.py, and packaging/artifact_provenance.py. The repository does not contain an active Linux release pipeline.
- POSIX-specific branches may remain where they support portable algorithms, but do not treat Linux behavior or old Linux release tests as Windows validation.
- Linux-origin release test bodies retained in the suite are reference-only and skipped. Do not restore Linux packaging tools to this repository.
- Do not claim Windows release readiness without the native gates in docs/12-release.md and docs/14-windows-platform-audit.md.

## Test and quality commands

Run from the repository root with the project virtual environment:

    .venv\Scripts\python.exe -m pip check
    .venv\Scripts\python.exe -m pytest -q
    .venv\Scripts\ruff.exe check .
    .venv\Scripts\ruff.exe format --check .
    git diff --check

To avoid pytest cache artifacts:

    .venv\Scripts\python.exe -m pytest -p no:cacheprovider

Report exact totals and distinguish code failures from Windows permission or environment limitations. Do not treat earlier chat totals as current evidence; rerun relevant checks. The check results from when these instructions were prepared are recorded in PROJECT_CONTEXT.md.

## Git and change boundaries

- Inspect Git state and recent history before editing. Preserve existing user changes and untracked files.
- Keep changes small and focused. The project docs prefer one milestone per commit, but never create a commit or push unless explicitly requested.
- Never force-push, rewrite history, reset, clean, or discard files without explicit authorization.
- Do not modify synced reference material or unrelated files.
- For work explicitly limited to particular files, edit only those files. Do not install/remove packages unless asked.
- Never access or modify the separate Linux repository during Windows work.

## Do not

- Put SQL in UI code or business rules in repositories.
- Introduce global sessions, floating-point money, destructive deletion of important history, or guessed legacy-data conversions.
- Disable safety checks to make tests pass or claim unverified platform behavior.
- Run Linux packaging or modify Linux-specific repository contents.
- Overwrite existing user files without first reviewing and preserving their contents.