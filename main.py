
from flask import Flask, render_template, jsonify, request
import tracker
import storage
from uuid import uuid4

app = Flask(__name__, template_folder=".", static_folder="static")


# ==============================
# FOCUS DETECTIVE TEAM
# ==============================

TEAM = [
    {
        "name": "Wateen Sultan",
        "role": "Team Member",
        "initial": "W"
    },
    {
        "name": "Sara Alshunifi",
        "role": "Team Member",
        "initial": "S"
    },
    {
        "name": "Lareen Alhabeeb",
        "role": "Team Member",
        "initial": "L"
    }
]


# ==============================
# DATA MANAGEMENT
# ==============================

def get_data():
    data = storage.load_data()

    data.setdefault("sessions", [])
    data.setdefault("tasks", [])
    data.setdefault("goal", 60)

    return data


def dashboard():
    data = get_data()
    stats = tracker.stats(data)

    title, tip = tracker.recommendation(stats)

    return {
        "sessions": data["sessions"],
        "tasks": data["tasks"],
        "goal": data["goal"],
        "stats": stats,
        "recommendation": {
            "title": title,
            "tip": tip
        },
        "timer": tracker.snapshot()
    }


# ==============================
# HOME PAGE
# ==============================

@app.route("/")
def home():
    return render_template(
        "index.html",
        techniques=tracker.TECHNIQUES,
        distractions=tracker.DISTRACTIONS,
        team=TEAM
    )


# ==============================
# DASHBOARD API
# ==============================

@app.route("/api/dashboard")
def get_dashboard():
    return jsonify(dashboard())


# ==============================
# TIMER API
# ==============================

@app.route("/api/timer", methods=["POST"])
def timer_action():
    payload = request.get_json(silent=True) or {}
    data = get_data()

    try:
        saved = tracker.timer_action(
            payload.get("action"),
            payload,
            data
        )

        if saved:
            storage.save_data(data)
            tracker.timer.clear()

        return jsonify(dashboard())

    except (ValueError, KeyError) as error:
        return jsonify({"error": str(error)}), 400


# ==============================
# TASKS API
# ==============================

@app.route("/api/tasks", methods=["POST"])
def manage_tasks():
    payload = request.get_json(silent=True) or {}
    data = get_data()

    action = payload.get("action")

    if action == "add":
        title = str(payload.get("title", "")).strip()

        if not title or len(title) > 120:
            return jsonify({
                "error": "Enter a valid task title."
            }), 400

        data["tasks"].append({
            "id": uuid4().hex,
            "title": title,
            "done": False
        })

    elif action == "toggle":
        task = next(
            (t for t in data["tasks"]
             if t["id"] == payload.get("id")),
            None
        )

        if task is None:
            return jsonify({"error": "Task not found."}), 404

        task["done"] = not task.get("done", False)

    elif action == "delete":
        data["tasks"] = [
            t for t in data["tasks"]
            if t["id"] != payload.get("id")
        ]

    else:
        return jsonify({
            "error": "Invalid task action."
        }), 400

    storage.save_data(data)
    return jsonify(dashboard())


# ==============================
# DAILY GOAL API
# ==============================

@app.route("/api/goal", methods=["POST"])
def update_goal():
    payload = request.get_json(silent=True) or {}
    minutes = payload.get("minutes")

    if type(minutes) is not int or not 1 <= minutes <= 480:
        return jsonify({
            "error": "Daily goal must be between 1 and 480 minutes."
        }), 400

    data = get_data()
    data["goal"] = minutes

    storage.save_data(data)
    return jsonify(dashboard())


# ==============================
# HISTORY API
# ==============================

@app.route("/api/history/delete", methods=["POST"])
def delete_session():
    payload = request.get_json(silent=True) or {}
    session_id = payload.get("id")

    data = get_data()
    original_count = len(data["sessions"])

    data["sessions"] = [
        session for session in data["sessions"]
        if session.get("id") != session_id
    ]

    if len(data["sessions"]) == original_count:
        return jsonify({
            "error": "Session not found."
        }), 404

    storage.save_data(data)
    return jsonify(dashboard())


# ==============================
# TEAM API
# ==============================

@app.route("/api/team")
def get_team():
    return jsonify(TEAM)


# ==============================
# HEALTH CHECK
# ==============================

@app.route("/health")
def health():
    return jsonify({
        "status": "Focus Detective is running!",
        "team_members": len(TEAM)
    })


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
