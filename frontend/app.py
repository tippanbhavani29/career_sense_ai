import os
import logging
import requests
from functools import wraps
from flask import Flask, render_template, redirect, url_for, session, request, jsonify, flash

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "flask-secret-careersense-ai")

# ✅ FIX 1: Docker backend connection
API_BASE = os.getenv("API_BASE_URL", "http://backend:8000")


def api(method, path, token=None, **kwargs):
    """Centralized API call with error handling."""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        # ✅ FIX 2: Debug log
        logger.info(f"Calling API: {method.upper()} {API_BASE}{path}")

        resp = getattr(requests, method)(
            f"{API_BASE}{path}",
            headers=headers,
            timeout=10,
            **kwargs
        )
        return resp.json() if resp.content else {}, resp.status_code

    except requests.exceptions.ConnectionError:
        logger.error(f"API connection failed: {path}")
        return {"detail": "Backend service unavailable"}, 503

    except Exception as e:
        logger.error(f"API call error [{path}]: {e}")
        return {"detail": "Request failed"}, 500


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "token" not in session:
            flash("Please login to continue", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get("role") not in roles:
                flash("Access denied", "danger")
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return decorated
    return decorator


# ─── Public ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if "token" in session:
        role = session.get("role", "student")
        return redirect(url_for(f"{role}_dashboard"))
    return render_template("landing.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data, status = api("post", "/auth/login", json={
            "email": request.form["email"],
            "password": request.form["password"],
        })
        if status == 200:
            session["token"] = data["access_token"]
            session["role"] = data["role"]
            session["user_id"] = data["user_id"]
            flash("Welcome back!", "success")
            return redirect(url_for(f"{data['role']}_dashboard"))
        flash(data.get("detail", "Login failed"), "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        payload = {
            "email": request.form["email"],
            "full_name": request.form["full_name"],
            "password": request.form["password"],
            "role": request.form.get("role", "student"),
        }
        if payload["role"] == "institution":
            payload["institution_name"] = request.form.get("institution_name", "")
        data, status = api("post", "/auth/register", json=payload)
        if status == 201:
            session["token"] = data["access_token"]
            session["role"] = data["role"]
            session["user_id"] = data["user_id"]
            flash("Account created!", "success")
            return redirect(url_for(f"{data['role']}_dashboard"))
        flash(data.get("detail", "Registration failed"), "danger")
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))


# ─── Student ───────────────────────────────────────────────────────────────────

@app.route("/student/dashboard")
@login_required
def student_dashboard():
    data, status = api("get", "/dashboard/student", token=session["token"])

    if status != 200:
        data = {"progress_pct": 0}
    domains, _ = api("get", "/domain", token=session["token"])
    return render_template("student/dashboard.html", data=data, domains=domains if isinstance(domains, list) else [])

@app.route("/student/chat", endpoint="chat")
@login_required
def chat():
    history, _ = api("get", "/chat/history", token=session["token"])
    return render_template(
        "student/chat.html",
        history=history if isinstance(history, list) else []
    )

@app.route("/student/assessment")
@login_required
def assessment():
    domains, _ = api("get", "/domain", token=session["token"])
    return render_template("student/assessment.html", domains=domains if isinstance(domains, list) else [])


@app.route("/student/recommend")
@login_required
def recommend():
    uid = session["user_id"]
    data, _ = api("get", f"/recommend/{uid}", token=session["token"])
    explain, _ = api("get", f"/explain/{uid}", token=session["token"])
    return render_template("student/recommend.html", data=data, explain=explain)


@app.route("/student/progress")
@login_required
def progress():
    uid = session["user_id"]
    data, _ = api("get", f"/progress/{uid}", token=session["token"])
    return render_template("student/progress.html", data=data)


# ─── API Proxy ────────────────────────────────────────────────────────────────

@app.route("/api/assessment/<domain_name>")
@login_required
def api_get_assessment(domain_name):
    # ✅ FIX 3: Handle AI/ML issue
    domain_name = domain_name.replace("/", "-")

    data, status = api("get", f"/assessment/{domain_name}", token=session["token"])
    return jsonify(data), status


@app.route("/api/assessment/submit", methods=["POST"])
@login_required
def api_submit_assessment():
    data, status = api("post", "/assessment/submit", token=session["token"], json=request.json)
    return jsonify(data), status

@app.route("/student/skill-gap")
@login_required
def skill_gap():
    uid = session["user_id"]
    data, _ = api("get", f"/skill-gap/{uid}", token=session["token"])
    return render_template("student/skill_gap.html", data=data)

@app.route("/student/roadmap")
@login_required
def roadmap():
    role = request.args.get("role", "Full Stack Developer")
    data, _ = api("get", f"/roadmap/{role}", token=session["token"])
    return render_template("student/roadmap.html", data=data, selected_role=role)

@app.route("/student/campaign")
@login_required
def campaign():
    uid = session["user_id"]
    data, _ = api("get", f"/campaign/{uid}", token=session["token"])
    return render_template("student/campaign.html", data=data)
@app.route("/api/progress", methods=["POST"])
@login_required
def api_progress():
    data, status = api("post", "/progress", token=session["token"], json=request.json)
    return jsonify(data), status

@app.route("/api/chat", methods=["POST"])
@login_required
def api_chat():
    data, status = api(
        "post",
        "/chat",
        token=session["token"],
        json=request.json
    )
    return jsonify(data), status
# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true", host="0.0.0.0", port=5000)