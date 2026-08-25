# Windows Platform Assumption Audit

This audit records how the copied Linux implementation was classified when the standalone Windows
repository was established.

## A — Removed from the Windows repository

- Debian control/staging and `.deb` build scripts
- Linux desktop launcher and `.desktop` integration
- generated hicolor installation icons and their generator
- ELF/`readelf`/`ldd` dependency audit
- Linux packaged-runtime smoke specification and shell workflow
- Linux/Debian runtime license-inventory staging and native-package approvals
- XDG application-data path behavior
- POSIX hard-link first-database publication and interrupted-link recovery
- active tests whose only contract was directory fsync, POSIX mode bits, ELF closure, desktop files
  or Debian package layout

Old Linux-specific packaging test bodies are explicitly skipped reference material and are not
Windows release gates.

## B — Replaced with Windows behavior

- production data path: `%LOCALAPPDATA%\Hesiva`
- fallback data path: `%USERPROFILE%\AppData\Local\Hesiva`
- file durability: writable descriptor followed by `os.fsync()`
- directory durability: no POSIX directory-open/fsync requirement
- fresh database publication: same-directory Windows rename to an absent destination
- PyInstaller executable icon and Qt payload filter: Windows `.ico` and DLL/plugin paths

## C — Retained as portable product/runtime behavior

- UI → services → repositories → SQLAlchemy/SQLite layering
- ORM models, schema, migrations and semantic database validator
- signed integer kuruş financial rules and lifecycle state rules
- configuration/authentication and Argon2 policy
- backup archive, validation and restore recovery journal
- legacy source parsing/import reconciliation
- report document construction and Qt PDF/print presentation
- `QLockFile` application-data ownership, pending mandatory native Windows validation
- deterministic SQLite, SQLAlchemy, temporary-file and Qt output-object cleanup
- guarded POSIX durability/permission branches inside portable backup/config/import code; these are
  inactive on Windows and preserve the platform-independent algorithms

## D — Retained only as compatibility or compliance reference

- Linux-origin database and backup fixtures used to prove the frozen data contract
- product/domain/security/backup/import documentation that defines cross-platform behavior
- MIT license, third-party notices, LGPL source/relinking material and authoritative license corpus
- skipped Linux release-pipeline tests, retained solely to document the removed workflow

Windows-native packaging, DLL dependency inventory, printing, PDF extraction and installer behavior
must be implemented and tested independently; Linux release tooling is not an authority for them.
