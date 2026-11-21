"""Flask app: one page per feature in queries.py. Start with:  python3 app.py"""
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, render_template, request

from queries import APP_NAME, FEATURES

DB_PATH = Path(__file__).parent / "database" / "app.db"
MAX_ROWS = 500

app = Flask(__name__)


def connect():
    if not DB_PATH.exists():
        raise RuntimeError("database/app.db not found. Build it first: "
                           'sqlite3 -bail :memory: ".read database/build.sql"')
    # Read-only connection: the database itself refuses INSERT/UPDATE/DELETE.
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=5)


@app.route("/")
def index():
    return render_template("index.html", app_name=APP_NAME, features=FEATURES)


@app.route("/feature/<int:fid>")
def feature(fid):
    if not 0 <= fid < len(FEATURES):
        abort(404)
    f = FEATURES[fid]
    columns, rows, error = [], None, None
    with closing(connect()) as db:
        options = {fld["name"]: db.execute(fld["options_sql"]).fetchall()
                   for fld in f["fields"] if fld["type"] == "select"}
        # Run the query once the form is submitted (or right away if it has no fields).
        if "run" in request.args or not f["fields"]:
            params = {fld["name"]: request.args.get(fld["name"], "") for fld in f["fields"]}
            try:
                cur = db.execute(f["sql"], params)
                columns = [c[0] for c in cur.description]
                rows = cur.fetchmany(MAX_ROWS)
            except sqlite3.Error as e:
                error = str(e)
    return render_template("feature.html", app_name=APP_NAME, fid=fid, f=f, options=options,
                           values=request.args, columns=columns, rows=rows, error=error)


if __name__ == "__main__":
    app.run(debug=True, port=5001)  # 5000 is taken by AirPlay on macOS
