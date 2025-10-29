from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import random
import webbrowser

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Needed for sessions

# Typing sentences
sentences = [
    "The quick brown fox jumps over the lazy dog",
    "Python makes programming fun and powerful",
    "Typing speed tests help improve accuracy",
    "Flask is a lightweight web framework for Python",
    "Artificial intelligence is changing the world"
]

# ---------------- Database ----------------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Users table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    # Results table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            wpm INTEGER,
            accuracy REAL,
            time_taken REAL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

# ---------------- Routes ----------------
@app.route("/")
def root():
    return redirect(url_for('login'))

# ---------------- Registration ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            conn.close()
            return "Username already exists!"
    return render_template("register.html")

# ---------------- Login ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("typing"))
        else:
            return "Invalid username or password!"
    return render_template("login.html")

# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- Typing Test ----------------
@app.route("/typing")
def typing():
    if "user_id" not in session:
        return redirect(url_for("login"))
    sentence = random.choice(sentences)
    return render_template("typing.html", sentence=sentence)

# ---------------- Save Result ----------------
@app.route("/save_result", methods=["POST"])
def save_result():
    if "user_id" not in session:
        return redirect(url_for("login"))

    wpm = request.form.get("wpm")
    accuracy = request.form.get("accuracy")
    time_taken = request.form.get("time_taken")
    user_id = session["user_id"]

    try:
        wpm = int(wpm)
        accuracy = float(accuracy)
        time_taken = float(time_taken)
    except ValueError:
        return "Invalid result data!"

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO results (user_id, wpm, accuracy, time_taken) VALUES (?, ?, ?, ?)",
        (user_id, wpm, accuracy, time_taken)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("history"))

# ---------------- History ----------------
@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    results = conn.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
    conn.close()
    return render_template("history.html", results=results)

# ---------------- Main ----------------
if __name__ == "__main__":
    init_db()  # Initialize DB if not exists
    webbrowser.open("http://127.0.0.1:5000")  # Auto-open browser
    app.run(debug=True)
