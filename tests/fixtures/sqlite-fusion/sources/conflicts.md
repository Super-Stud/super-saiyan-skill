# SQLite Conflict Resolution

Source: https://www.sqlite.org/lang_conflict.html, section 2. Excerpts retrieved 2027-01-01. SQLite documentation is public domain: https://www.sqlite.org/copyright.html.

> When an applicable constraint violation occurs, the IGNORE resolution algorithm skips the one row that contains the constraint violation and continues processing subsequent rows of the SQL statement as if nothing went wrong.

> However, the IGNORE conflict resolution algorithm works like ABORT for foreign key constraint errors.

> When a UNIQUE or PRIMARY KEY constraint violation occurs, the REPLACE algorithm deletes pre-existing rows that are causing the constraint violation prior to inserting or updating the current row and the command continues executing normally.

> If a CHECK constraint or foreign key constraint violation occurs, the REPLACE conflict resolution algorithm works like ABORT.
