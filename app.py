import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from supabase import create_client, Client

app = Flask(__name__, static_folder="public", static_url_path="")
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None

CASES = [
    {"id": 1, "title": "The Missing Necklace", "story": "A diamond necklace vanished during a dinner party. The room was locked, and only three guests had access.", "clues": ["The window was locked from inside.", "A tiny piece of blue fabric was caught on the jewellery box.", "The gardener was wearing a blue uniform."], "suspects": ["The gardener", "The chef", "The host"], "answer": "The gardener"},
    {"id": 2, "title": "The Library Mystery", "story": "The school library's rare book disappeared between 2 PM and 3 PM. Three people were seen nearby.", "clues": ["A dusty footprint was found near the shelf.", "The librarian had clean shoes.", "The visitor had muddy shoes."], "suspects": ["The librarian", "The visitor", "The student"], "answer": "The visitor"},
    {"id": 3, "title": "The Stolen Painting", "story": "A painting disappeared from an art gallery during a short power cut.", "clues": ["The alarm was disabled with a staff access card.", "The security guard's card was missing.", "The guard was seen outside the building."], "suspects": ["The security guard", "The artist", "The cleaner"], "answer": "The security guard"},
    {"id": 4, "title": "The Midnight Message", "story": "A confidential note was taken from an office after closing time.", "clues": ["The office door was opened with a duplicate key.", "The assistant had requested a duplicate key last week.", "The manager was out of town."], "suspects": ["The assistant", "The manager", "The delivery person"], "answer": "The assistant"},
    {"id": 5, "title": "The Vanishing Trophy", "story": "The championship trophy went missing just before the school ceremony.", "clues": ["The trophy cabinet was opened with a code.", "Only team captains knew the updated code.", "One captain's bag was unusually heavy."], "suspects": ["The coach", "The captain", "The principal"], "answer": "The captain"}
]

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def get_progress():
    result = supabase.table("progress").select("*").eq("user_id", session["user_id"]).execute()
    rows = result.data or []
    solved = {int(row["case_id"]) for row in rows}
    return solved

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        if not supabase:
            flash("Database is not configured yet. Follow the setup guide.", "error")
            return render_template("auth.html", mode="signup")
        try:
            result = supabase.auth.sign_up({"email": email, "password": password})
            if result.user:
                session["user_id"] = result.user.id
                session["email"] = result.user.email
                flash("Account created. Welcome, detective!", "success")
                return redirect(url_for("dashboard"))
            flash("Check your email to confirm your account, then log in.", "success")
        except Exception as exc:
            flash("Sign-up failed. Check your email and password, then try again.", "error")
    return render_template("auth.html", mode="signup")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not supabase:
            flash("Database is not configured yet. Follow the setup guide.", "error")
            return render_template("auth.html", mode="login")
        try:
            result = supabase.auth.sign_in_with_password({
                "email": request.form.get("email", "").strip(),
                "password": request.form.get("password", "")
            })
            session["user_id"] = result.user.id
            session["email"] = result.user.email
            return redirect(url_for("dashboard"))
        except Exception:
            flash("Login failed. Please check your email and password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    solved = get_progress()
    return render_template("dashboard.html", email=session.get("email"), solved=len(solved), points=len(solved)*10)

@app.route("/cases")
@login_required
def cases():
    solved = get_progress()
    return render_template("cases.html", cases=CASES, solved=solved)

@app.route("/case/<int:case_id>", methods=["GET", "POST"])
@login_required
def investigation(case_id):
    case = next((c for c in CASES if c["id"] == case_id), None)
    if not case:
        return redirect(url_for("cases"))
    solved = get_progress()
    message = None
    if request.method == "POST":
        guess = request.form.get("suspect")
        if guess == case["answer"]:
            if case_id not in solved:
                supabase.table("progress").insert({"user_id": session["user_id"], "case_id": case_id}).execute()
            message = "Correct! Case solved. You earned 10 points."
        else:
            message = "Not quite. Review the clues and try again."
        solved = get_progress()
    return render_template("investigation.html", case=case, message=message, already_solved=case_id in solved)

@app.route("/achievements")
@login_required
def achievements():
    solved = get_progress()
    badges = [
        {"name": "First Clue", "detail": "Solve your first mystery", "earned": len(solved) >= 1, "icon": "🔎"},
        {"name": "Sharp Detective", "detail": "Solve three mysteries", "earned": len(solved) >= 3, "icon": "🕵️"},
        {"name": "Master Detective", "detail": "Solve all five mysteries", "earned": len(solved) == 5, "icon": "🏆"}
    ]
    return render_template("achievements.html", badges=badges, solved=len(solved), points=len(solved)*10)

if __name__ == "__main__":
    app.run(debug=True)
