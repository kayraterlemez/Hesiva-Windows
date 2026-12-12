# Hesiva-Windows — project context

> Prepared from the Windows repository's source, docs, tests, local environment, and Git history. Current snapshot: 2026-12-12 (previous snapshots: 2026-12-11, 2026-12-09). This is a point-in-time record; rerun checks before relying on results.

## Product and repository scope

Hesiva is an offline-first desktop customer-account and credit tracking application, initially for large-animal veterinary workflows and intended to replace the legacy Veresiye 5 program. It is not a clinic medical-record system or a general accounting/ERP suite.

Working repository: C:\Users\Kayra\Projects\Hesiva-Windows. Remote: https://github.com/kayraterlemez/Hesiva-Windows.git. Branch: main. Work is limited to this Windows repository. The Linux implementation is a separate repository (https://github.com/kayraterlemez/Hesiva) and must remain untouched during Windows work.

The Windows repository targets Windows 11 x64 and Python 3.13+. Product operation is local; there is no cloud dependency or telemetry. Runtime data belongs in %LOCALAPPDATA%\Hesiva (with %USERPROFILE%\AppData\Local\Hesiva fallback), not in the repository or install directory.

## History and platform split

The latest commit is cd846b8 (2026-08-25, "refactor: establish Windows-first foundation"). It removed the active Linux/Debian release pipeline and added docs/14-windows-platform-audit.md, which classifies platform-specific code and tests. No remote fetch has been performed in the recorded sessions; remote commits newer than local HEAD are unknown.

The Linux implementation is a separate repository and must remain untouched. Cross-platform product behavior may be shared, but Windows paths, file handles/durability, SQLite sidecars, Qt DLL/plugin loading, printing, PDF behavior, and packaging need Windows-specific validation. Linux-only packaging test bodies retained in tests/test_packaging.py (21 tests) are skipped reference material.

## Current implementation and feature coverage

The source tree is src/hesiva/:

- Application entry and composition: application.py, __main__.py, composition.py, application_data_lock.py.
- Database: database/engine.py, session.py, paths.py, startup.py, durability.py, semantic_validation.py, and Alembic migrations.
- Models: Customer, Animal, Transaction, and Reminder in models/.
- Persistence: repositories/ (customer, animal, transaction, reminder, report, legacy import).
- Business logic: services/, including authentication, account history, customers, animals, transactions, reminders, reports, settings, backup/restore, automatic backups, and legacy import.
- Desktop UI and output: ui/, implemented with PySide6/Qt.
- Legacy readers: importers/exa.py and importers/veresiye5_reader.py.

The source and test suite cover these V1 workflows: customer create/edit/search/archive/unarchive; account history; signed debt/payment entries and transaction voiding; optional animal records and lifecycle; reminders; customer statements and monthly/yearly reports with PDF/print rendering; local password setup/login/change; backup/restore and daily automatic backup policy; preferred manual-backup directory; and Veresiye 5 import with preflight, source protection, rollback, and financial reconciliation. "Covered by source/tests" does not mean all workflows have passed native Windows acceptance.

Architecture is UI → Services → Repositories → SQLAlchemy / SQLite. UI has no direct SQL or repository access; all data flows through ApplicationContext.services() scopes. There is no global mutable SQLAlchemy session: each services() scope opens one short-lived Session, constructs the repositories on it, and services own commit/rollback. SQLite foreign keys are enabled on every pooled connection. Current schema is Alembic revision b46d1256c5f2 (the only migration; enforced as the single head at startup).

## Data model and business semantics

- Customer: business fields, lifecycle timestamps, nullable indexed legacy_id; no authoritative stored balance.
- Animal: optional animal belonging to one customer; ear-tag values are not globally unique; Animal has no legacy_id column (legacy reference metadata exists only on Customer and Transaction).
- Transaction: one signed financial movement, with business date/time, description, integer kuruş amount (CheckConstraint amount_kurus != 0), optional animal/note, nullable indexed legacy_id, and void fields.
- Reminder: customer-linked date/note with completion and cancellation timestamps.

Balances and reports derive from non-voided transaction history (SQL aggregates over voided_at IS NULL). Money is signed integer kuruş: positive means debt, negative means payment/customer credit, zero is invalid. Negative balances are valid; the UI calls them "Fazla Ödeme." The sign inversion for UI-entered payments happens exactly once, in TransactionService.create_payment. Overflow-safe totals are enforced in financial_integrity.py. Payments are not allocated to individual debts. Business dates are separate from technical timestamps (naive UTC). Transactions are voided instead of edited/deleted; customers and animals are archived rather than physically deleted; archived customers/animals cannot receive new transactions. A transaction's animal must belong to its customer.

The application never enables WAL mode; SQLite runs in the default rollback-journal mode (verified in code and in persisted test databases). The backup service handles -wal/-shm sidecar paths defensively (existence checks, abort-before-replace, rollback cleanup).

## Authentication, privacy, and security

The password is an application access gate, not encryption of the SQLite database. Argon2id parameters: time cost 3, memory cost 65,536 KiB, parallelism 4, hash length 32 bytes, salt length 16 bytes (authentication_policy.py). Only the encoded hash and setup/configuration state are stored in config.json (atomic staged writes with fsync and rollback). No plaintext password is stored or logged. A populated database with invalid/missing credentials must not be silently changed.

No telemetry, advertising, tracking, online authentication, or normal-operation Internet service. Logs avoid customer data. Backups, PDFs, and exports are sensitive local records.

## Backup, restore, and import approach

Production files are under %LOCALAPPDATA%\Hesiva: hesiva.db, config.json, and backups\. Backups use SQLite's Online Backup API into a staged snapshot, then publish a ZIP (database.sqlite + validated config.json + metadata.json) without overwriting, and validate before reporting success. Automatic backups create at most one verified normal backup per local calendar day, retain verified automatic backups within the recent 30 calendar days, and do not block startup on failure. Manual destination failure does not silently fall back.

Restore validates the archive and schema, stages a replacement database/config pair, creates a safety backup, writes a durable recovery journal, closes the live engine, verifies no live SQLite sidecars remain (aborting before replacement otherwise), replaces the database and configuration as a pair, reopens, and revalidates; a failed reopen triggers a journaled rollback of the previous pair. Startup runs recover_interrupted_restore() before the engine is built. An interrupted SQLite transaction is recovered via a read-write PRAGMA schema_version poke before read-only inspection; MISSING databases are initialized on a temporary file and published without replacement; OUTDATED databases hard-error (automatic upgrades disabled).

Veresiye 5 sources are read-only (mode=ro&immutable=1, query_only, SHA-256 verified before and after reading). The supported profile is a validated .exa container holding exactly one Frm1.edb, with an advanced direct .edb path (no sidecars, no hard links). Unknown framing/schema/date/time/encoding/money formats are rejected instead of guessed; money is parsed as Decimal and converted exactly to kuruş. Legacy identifiers are metadata, not Hesiva primary keys. Import targets an empty Hesiva business database and commits only after counts, mappings, foreign keys, and global/per-customer debt/payment/net totals reconcile; any failure rolls back.

## Packaging and release readiness

The repository contains a Windows PyInstaller onedir specification (packaging/Hesiva.spec), Windows .ico, Qt payload filtering and hidden migration imports in packaging/pyinstaller_support.py, and source/runtime provenance checks in packaging/artifact_provenance.py. Project version is 0.1.0. This is a packaging foundation, not evidence of a completed/validated Windows executable or installer.

docs/12-release.md says no installer or Windows release is produced by the current milestone. Installer technology is not selected (Inno Setup is mentioned as a future option). Outstanding Windows-native release gates include complete DLL/license inventory; fresh-build smoke; QLockFile crash and second-process behavior; fresh SQLite publication; backup/restore and import file-handle behavior; searchable PDF resolution (Qt 6.11 QPdfDocument returns empty extracted text for QPrinter PDFs on Windows, so PDF text-extraction test assertions are skipped on Windows and tracked as a gate); physical printer validation; and install/uninstall data preservation. Do not claim a release until these are verified on Windows. Linux/Debian steps later in docs/12-release.md are explicitly archived historical reference.

## Local environment and verification (2026-12-11)

Environment observed in the target repository:

- Windows 11, Python 3.13.14, SQLite 3.50.4 (bundled).
- Installed packages: PySide6 6.11.1, SQLAlchemy 2.0.51, Alembic 1.19.0, argon2-cffi 25.1.0, pytest 9.2.0, Ruff 0.17.6, PyInstaller 6.22.0.
- python -m pip check: clean.
- ruff check .: passed. ruff format --check .: passed, 116 files formatted.
- Full suite (.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q): **546 passed, 36 skipped, 0 failed** (51.8 s; re-confirmed on 2026-12-12 at commit 239c6a3: 546/36/0 in 56.6 s).

History of the two former failures (both fixed on 2026-12-11 with test-only changes):

1. tests/test_backup.py::test_existing_live_sidecar_aborts_before_replacement — root-caused this session: SQLite 3.50.x on Windows opens and holds any present -wal file for the lifetime of each connection that executes a statement (even for rollback-journal databases; observed empirically with the bundled SQLite). The aborted restore correctly reopens the engine, whose pooled connection then held the synthetic sidecar, so the test's cleanup unlink failed with PermissionError (WinError 32). The production abort behavior itself was verified correct (data preserved, journal cleared, safety backup kept). Fix: the test now disposes the engine before the cleanup unlink. SQLite deletes a stale -wal on the last connection close, which is also why failing runs left no sidecar file behind.
2. tests/test_legacy_import.py::test_supported_exa_recovers_exact_frm1_without_changing_source — asserted POSIX 0o600 permission bits, which do not map to Windows. Fix: the permission assertion is now POSIX-only; on Windows the test asserts the applicable guarantees (regular, non-symlink file inside the private extraction directory) and still verifies the source digest and absence of sidecars.

Baseline before these fixes (2026-12-10 run): 544 passed, 36 skipped, 2 failed. A 2026-12-09 run additionally showed 7 symlink/hard-link creation failures (WinError 1314/5) that are environment permission limitations, not product defects; they did not reproduce on 2026-12-10/11 in this environment.

The earlier "git status must be run in a work tree" problem recorded on 2026-12-09 no longer reproduces; git status/diff work normally.

## Known platform notes and minor items

- WAL is never enabled; a stale -wal file next to the database is held open by running connections on Windows (SQLite 3.50.x) and is deleted by SQLite when the last connection closes. No production action required.
- Windows ACL behavior of the legacy-import private artifacts depends on the Python runtime: on Python 3.13.14 / Windows 11, the mode-aware `os.mkdir`/`os.chmod` calls build a restrictive DACL (creating user via the OWNER RIGHTS SID, plus SYSTEM and Administrators; no entries for other standard users) for the `hesiva-legacy-import-*` extraction directory, and the recovered `Frm1.edb` inherits it. Verified 2026-12-11 by replicating the production recovery flow. docs/12-release.md now defines the ACL re-verification step required when the bundled Python runtime is upgraded; a release must stop if other standard users gain access entries.
- ui/financial_dialogs.py computes a display-only "Ödeme Sonrası Bakiye" preview by subtracting the entered amount from the service-provided balance. This is presentation arithmetic, not an independent balance calculation; authoritative balances always come from services. Borderline against the CLAUDE.md layering wording — kept as-is pending a reviewed UI decision (V1 UI is frozen).
- installed-packages-before.txt (repo root, untracked) is a historical UTF-16 pip freeze snapshot (29 lines, older versions); it does not represent the current environment. Preserve it.
- No CI automation exists; verification is local per CLAUDE.md commands.
- src/hesiva.egg-info and __pycache__ directories exist in the working tree as untracked/ignored build artifacts.
- 21 Linux release-pipeline tests in tests/test_packaging.py are skipped reference material; test_backup.py has one POSIX-only path-swap skip; several link-creation tests skip when the environment cannot create links.

## Git state (2026-12-12)

Branch main at 239c6a3 ("chore: finalize Windows validation and release documentation"), one commit ahead of origin/main and not pushed. That user-approved commit contains the two test fixes (tests/test_backup.py, tests/test_legacy_import.py), the Python-upgrade Windows ACL verification section in docs/12-release.md, and this file. Working tree clean apart from two intentionally untracked files: CLAUDE.md and installed-packages-before.txt. No stashes. No remote fetch/pull/push performed.

## Recommended next development order

1. Work through the Windows-native release gates in docs/12-release.md and docs/14-windows-platform-audit.md, beginning with a clean onedir build + provenance verification and smoke test, then QLockFile crash/second-process behavior, file-handle behavior for backup/restore and import, then searchable PDF resolution and physical printing.
2. Decide (reviewed, UI-freeze-aware) whether the financial-dialogs balance preview should move into a service; otherwise document it as accepted presentation behavior.
3. Select an installer technology and verify install, upgrade/uninstall, and preservation of %LOCALAPPDATA%\Hesiva data before any release claim.
4. Perform manual acceptance and a production migration rehearsal with a copied legacy source; reconcile totals, verify restore, keep the original legacy application/data read-only, then plan the production transition.
