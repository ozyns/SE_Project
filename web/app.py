import os

import psycopg2
from flask import Flask, redirect, render_template, request

app = Flask(__name__)

def query(sql, params=(), fetch=False):
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()

@app.get("/")
def index():
    rows = query(
        "SELECT id, title, content, created_at FROM articles ORDER BY id DESC",
        fetch=True,
    )
    articles = [
        {"id": r[0], "title": r[1], "content": r[2], "created_at": r[3]}
        for r in rows
    ]
    return render_template("index.html", articles=articles)

@app.get("/publish")
def publish_form():
    return render_template("publish.html")

@app.post("/publish")
def publish():
    query(
        "INSERT INTO articles (title, content) VALUES (%s, %s)",
        (request.form["title"], request.form["content"]),
    )
    return redirect("/")

@app.post("/subscribe")
def subscribe():
    query(
        "INSERT INTO subscribers (email) VALUES (%s) ON CONFLICT DO NOTHING",
        (request.form["email"],),
    )
    return redirect("/")
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)