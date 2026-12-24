# Current database state

## Logical databases and target selection

The application uses three logical MongoDB databases: `Sources`, `Graphs`, and
`Faiss`. `Faiss` contains FAISS indexes and BM25 GridFS data. They may share one
MongoDB cluster; database names alone do not provide environment isolation.

`DBFactory` selects `DB_URI` or `TEST_DB_URI` through `DEPLOYMENT_SETUP`.
Application processes use read-only credentials by default. Population and
maintenance processes use writer credentials only when `EITZ_DB_READ_ONLY=false`,
and production population additionally requires `WRITE PRODUCTION`.

MongoDB permissions are the actual write boundary. Population connections enable
automatic index creation; the application reader path deliberately does not create
indexes.

## Implemented backup, copy and restore tooling

The repository includes:

- `backend_pipeline/data_pipeline/backup_scripts/BackupDB.py` for backing up all
  accessible non-system databases;
- `TransferDB.py` with `copy` and `restore` operations;
- timestamped destination backups before replacement;
- archive manifests, SHA-256 checksums and restore previews;
- target checks, operator confirmations and collection/index/view verification
  after successful replacement.

`Paths.DB_BACKUPS_DIR` identifies the backup location. Backups are local, unencrypted
archives and must be secured.

No live copy or restore has been proven by this documentation. The code supports
separate production and testing clusters, but the testing cluster, reader/writer
permissions, Atlas network access and hosted isolation are not currently verified.

The complete operational safety rules are in
[`../conventions/safety_and_testing.md`](../conventions/safety_and_testing.md).
Database setup and recovery exercises, including Atlas provisioning and restore
drills, are in [the database plan](../plans/02-database.md).
