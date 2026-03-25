from flask import Flask, render_template, request, redirect, url_for
from database import init_db, get_connection

app = Flask(__name__)

init_db()

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form["name"]
        asset_tag = request.form["asset_tag"]
        owner = request.form["owner"]
        department = request.form["department"]
        status = request.form["status"]
        location = request.form["location"]
        notes = request.form["notes"]

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO assets (name, asset_tag, owner, department, status, location, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, asset_tag, owner, department, status, location, notes))
        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    search_query = request.args.get("search", "").strip()

    conn = get_connection()

    if search_query:
        assets = conn.execute("""
            SELECT * FROM assets
            WHERE name LIKE ?
               OR asset_tag LIKE ?
               OR owner LIKE ?
               OR department LIKE ?
               OR status LIKE ?
               OR location LIKE ?
            ORDER BY id DESC
        """, (
            f"%{search_query}%",
            f"%{search_query}%",
            f"%{search_query}%",
            f"%{search_query}%",
            f"%{search_query}%",
            f"%{search_query}%"
        )).fetchall()
    else:
        assets = conn.execute("SELECT * FROM assets ORDER BY id DESC").fetchall()

    conn.close()

    return render_template("index.html", assets=assets, search_query=search_query)

@app.route("/edit/<int:asset_id>", methods=["GET", "POST"])
def edit_asset(asset_id):
    conn = get_connection()

    if request.method == "POST":
        name = request.form["name"]
        asset_tag = request.form["asset_tag"]
        owner = request.form["owner"]
        department = request.form["department"]
        status = request.form["status"]
        location = request.form["location"]
        notes = request.form["notes"]

        conn.execute("""
            UPDATE assets
            SET name = ?, asset_tag = ?, owner = ?, department = ?, status = ?, location = ?, notes = ?
            WHERE id = ?
        """, (name, asset_tag, owner, department, status, location, notes, asset_id))
        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    asset = conn.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
    conn.close()

    return render_template("edit.html", asset=asset)

@app.route("/delete/<int:asset_id>", methods=["POST"])
def delete_asset(asset_id):
    conn = get_connection()
    conn.execute("DELETE FROM assets WHERE id = ?", (asset_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)