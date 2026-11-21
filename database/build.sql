-- Stand-in for the build.sql from the Moodle starter kit: replace this file with the
-- provided one before submitting. Run from the project folder:
--   sqlite3 -bail :memory: ".read database/build.sql"
-- Builds in memory first, so a failed build leaves the old app.db untouched.
PRAGMA foreign_keys = ON;
.read database/schema.sql
.read database/seed.sql
.backup database/app.db
.print Done
