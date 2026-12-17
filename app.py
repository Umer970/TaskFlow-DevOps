import os

import psycopg
from flask import Flask, redirect, render_template, request

app = Flask(__name__)


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        dbname=os.getenv("DB_NAME", "todo_db"),
        user=os.getenv("DB_USER", "todo_user"),
        password=os.environ["DB_PASSWORD"],
        port=5432,
    )


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id SERIAL PRIMARY KEY,
                title VARCHAR(255) NOT NULL
            )
            """
        )


@app.route("/")
def index():
    with get_connection() as conn:
        tasks = conn.execute(
            "SELECT id, title FROM tasks ORDER BY id"
        ).fetchall()

    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title and len(title) <= 255:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO tasks (title) VALUES (%s)",
                (title,),
            )

    return redirect("/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = %s",
            (task_id,),
        )

    return redirect("/")


@app.route("/health")
def health():
    with get_connection() as conn:
        conn.execute("SELECT 1")

    return {"status": "healthy"}


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)