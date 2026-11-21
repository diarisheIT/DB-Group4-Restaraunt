# TableFinder HK: Restaurant & Table Reservation Finder

COMP3278 group project (Option B: our own Python/Flask app). Diners search partner
restaurants, check table capacity and availability, and see peak hours and reviews.
The app only reads data: every feature runs one `SELECT` from `queries.py` against `database/app.db`.

## Run it

You need Python 3 and `sqlite3` (macOS has it already; on Windows put `sqlite3.exe` in this folder).

```bash
# 1. Build the database (run again after every change to schema.sql or seed.sql)
sqlite3 -bail :memory: ".read database/build.sql"

# 2. Install packages (once)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Start the app, then open http://localhost:5001
python3 app.py                     # Windows: python app.py
```

Check every query still works: `python3 -m unittest discover tests`

## Project layout

| File | What it is |
|------|------------|
| `database/schema.sql` | One `CREATE TABLE` per table, with primary and foreign keys |
| `database/seed.sql` | Sample data (`INSERT`s), at least 10 rows per table |
| `database/build.sql` | Builds `app.db`. **Stand-in: replace with the one from the Moodle starter kit** |
| `queries.py` | All features: one labelled SQL query each. Most edits happen here |
| `app.py` | Flask app; shows one page per feature. Opens the database read-only |
| `templates/` | HTML pages (looks are not graded) |
| `tests/test_queries.py` | Loads schema + seed and checks every query returns rows |

`database/app.db` is not in git: everyone builds it locally with step 1.

## Data model

`districts`, `cuisines`, `diets`, `customers`, `restaurants`, `dining_tables` (weak entity of
restaurant), `discounts`, `reviews`, plus `reservations` (customer books a table) and
`restaurant_diets` (many-to-many restaurant ↔ diet). See `database/schema.sql`.

## Features

| # | Feature | Type | Owner |
|---|---------|------|-------|
| 1 | Restaurants in a selected district | Basic | Muneeb / Huang / Andrew |
| 2 | Filter restaurants by cuisine, diet and price tier | Basic (JOIN) | Muneeb / Huang / Andrew |
| 3 | A customer's reservation history | Basic (JOIN) | Muneeb / Huang / Andrew |
| 4 | Tables in a restaurant seating at least n guests | Basic | Muneeb / Huang / Andrew |
| 5 | Top-rated restaurants by district (avg > 4.5, ≥ 5 reviews) | Advanced: JOIN + GROUP BY + HAVING | TBD |
| 6 | Available tables at a date/time | Advanced: NOT IN subquery | TBD |
| 7 | Busiest dining hours | Advanced: GROUP BY + COUNT | TBD |
| 8 | VIP diners (> 5 completed reservations) | Advanced: JOIN + GROUP BY + HAVING | TBD |
| 9 | Restaurants where similar customers eat | Advanced: IN subquery + JOIN + GROUP BY | TBD |

All 9 have a first-draft query in `queries.py`. Owners: check yours returns exactly what the
feature asks for, and be ready to explain it in the video.

## How to contribute

1. `git pull`, then make a branch: `git checkout -b feature-5-top-rated`
2. Edit `schema.sql` / `seed.sql` / `queries.py`, rebuild the database, run the tests, try the page.
3. Commit, push, and open a pull request. One teammate reviews before merging.

Changing a table? Update `seed.sql` and any queries that use it in the same branch, and tell the group.

## Still to do

- [ ] ER diagram (≥ 6 entity sets, keys, cardinality, participation) matching `schema.sql`
- [ ] Replace `database/build.sql` with the provided one from the starter kit
- [ ] Review the sample data and each query against the feature wording
- [ ] Report (`report.pdf`, ≤ 5 pages, from `report_template.docx`) and video (≤ 5 min, everyone speaks)
- [ ] Final: rebuild `app.db`, delete `.venv`, zip as `COMP3278_Project_<student number>.zip`, test the zip
- [ ] Deadline: **Wed 2 Dec 2026, 23:59 HKT** on Moodle
