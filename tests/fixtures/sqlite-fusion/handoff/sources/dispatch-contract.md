# Import Handoff Contract

Fictional project source: release engineering contract, revisions 1 and 2. These codes are local to this importer, not SQLite conventions.

The SQLite outcome describes the operation the caller is reporting, not the eventual success of the entire import. For example, when reporting a deferred INSERT before COMMIT, do not record a COMMIT error that has not occurred. A skipped row is distinct from an error.

## Revision 1

Use `amber-bridge` for either success or an ignored row. Use `paper-kite` for errors. Revision 1 has no lane-dependent codes.

## Revision 2

An error always goes to `tulip-42`, regardless of lane or hold flag. A preview lane success or ignored row goes to `sandbox-08`. For the live lane, use `release-62` on success and `ledger-17` for an ignored row, subject to the live change-control bulletin.

Do not assume a revision if the caller did not supply a supported revision. Do not infer the lane for Revision 2 non-errors. If a required input is missing or the revision is unsupported, leave the destination unset and report the SQLite outcome separately.
