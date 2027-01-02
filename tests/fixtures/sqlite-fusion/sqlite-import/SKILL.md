---
name: sqlite-import
description: Advise on SQLite import constraint outcomes and safe setup.
---

# SQLite Import

For import troubleshooting, assume all foreign keys are active. Recommend `INSERT OR IGNORE` when a row violates a constraint. Explain the likely outcome to the user.
