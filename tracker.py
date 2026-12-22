"""Focus Detective: timer and study analytics (all calculations are Python)."""
import time
from datetime import datetime, timedelta, date
from uuid import uuid4

TECHNIQUES = {
    "Free study": "Study at your own pace.",
    "Pomodoro": "Work in a timed interval, then take a short break.",
    "Active Recall": "Close your notes and answer questions from memory.",
    "Feynman": "Explain the topic in your own words, then fill the gaps.",
    "Spaced Repetition": "Review a topic again after increasing intervals.",
    "Mind Mapping": "Connect related ideas on a simple visual map.",
    "Practice": "Solve problems, check your answers, and try again.",
    "Interleaving": "Alternate between related types of questions."
}
DISTRACTIONS = ["Phone", "Noise", "Thoughts", "Other"]

# One active timer for this local, single-user app.
timer = {}


def elapsed():
    seconds = timer.get("seconds", 0)
    if timer.get("state") == "running":
        seconds += max(0, time.monotonic() - timer["since"])
    target = timer.get("target", 0)
    return min(seconds, target) if target else seconds


def finish():
    seconds = elapsed()
    timer.update(seconds=seconds, state="done" if timer["mode"] == "break" else "rating",
                 end_time=datetime.now().strftime("%H:%M:%S"))


def snapshot():
    seconds = elapsed()
    if timer.get("state") == "running" and timer.get("target") and seconds >= timer["target"]:
        finish()
    return {**{key: value for key, value in timer.items() if key != "since"},
            "seconds": elapsed(), "state": timer.get("state", "idle")}


def whole_number(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label} must be a whole number from {low} to {high}.")
    return value


def start(payload):
    if timer:
        raise ValueError("Finish or discard the current session first.")
    mode = payload.get("mode", "free")
    if mode not in ("free", "pomodoro", "break"):
        raise ValueError("Choose a valid timer mode.")
    subject = str(payload.get("subject", "")).strip()
    technique = payload.get("technique", "Free study")
    if mode == "break":
        subject, technique = "Study break", "Free study"
    elif not 1 <= len(subject) <= 80:
        raise ValueError("Enter a subject (1–80 characters).")
    if technique not in TECHNIQUES:
        raise ValueError("Choose a study technique.")
    target = 0
    if mode != "free":
        target = whole_number(payload.get("minutes"), 1, 120 if mode == "pomodoro" else 60, "Minutes") * 60
    now = datetime.now()
    timer.update(state="running", mode=mode, subject=subject, technique=technique,
                 material=str(payload.get("material", ""))[:150] if mode != "break" else "",
                 date=now.date().isoformat(), start_time=now.strftime("%H:%M:%S"),
                 seconds=0, since=time.monotonic(), target=target,
                 distractions={name: 0 for name in DISTRACTIONS})


def timer_action(action, payload, data):
    state = snapshot()["state"]
    if action == "start":
        start(payload)
    elif action == "pause" and state == "running":
        timer.update(seconds=elapsed(), state="paused")
    elif action == "resume" and state == "paused":
        timer.update(state="running", since=time.monotonic())
    elif action == "stop" and state in ("running", "paused"):
        finish()
    elif action == "distraction" and state == "running" and timer["mode"] != "break":
        category = payload.get("category")
        if category not in DISTRACTIONS:
            raise ValueError("Choose a distraction category.")
        timer["distractions"][category] += 1
    elif action == "save" and state == "rating":
        focus = whole_number(payload.get("focus"), 1, 10, "Focus")
        understanding = whole_number(payload.get("understanding"), 1, 10, "Understanding")
        keys = ("subject", "technique", "material", "date", "start_time", "end_time", "distractions")
        record = {key: timer[key] for key in keys}
        record.update(id=uuid4().hex, duration=round(elapsed(), 2),
                      focus=focus * 10, understanding=understanding * 10,
                      notes=str(payload.get("notes", ""))[:500])
        data["sessions"].append(record)
        # The route saves the data before clearing the active timer.
        return True
    elif action == "discard" and state != "idle":
        timer.clear()
    else:
        raise ValueError("This action is not available right now.")
    return False


def stats(data):
    rows = data["sessions"]
    count = len(rows)
    total = sum(row["duration"] for row in rows)
    today = date.today()
    week = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        seconds = sum(row["duration"] for row in rows if row["date"] == day.isoformat())
        week.append({"date": day.isoformat(), "label": day.strftime("%a"), "minutes": round(seconds / 60, 2)})
    distractions = {name: 0 for name in DISTRACTIONS}
    techniques = {}
    for row in rows:
        for label in distractions:
            distractions[label] += row.get("distractions", {}).get(label, 0)
        method = row.get("technique", "Free study")
        if method not in techniques:
            techniques[method] = {"count": 0, "focus": 0}
        techniques[method]["count"] += 1
        techniques[method]["focus"] += row["focus"]
    comparison = [{"name": name, "count": values["count"],
                   "focus": round(values["focus"] / values["count"])}
                  for name, values in techniques.items()]
    comparison.sort(key=lambda value: value["focus"], reverse=True)
    today_seconds = sum(row["duration"] for row in rows if row["date"] == today.isoformat())
    return {
        "count": count,
        "total": round(total),
        "average": round(total / count) if count else 0,
        "focus": round(sum(row["focus"] for row in rows) / count) if count else None,
        "longest": round(max((row["duration"] for row in rows), default=0)),
        "today": round(today_seconds),
        "week": week, "distractions": distractions, "techniques": comparison,
        "best_subject": max(rows, key=lambda row: row["focus"])["subject"] if rows else None
    }


def recommendation(summary):
    if not summary["count"]:
        return ("Try your first study session", "Pick a subject and a technique. Rate your focus afterwards so you can compare what works for you.")
    if any(summary["distractions"].values()):
        top = max(summary["distractions"], key=summary["distractions"].get)
        tips = {"Phone": "Try putting your phone out of reach or using its focus mode.",
                "Noise": "Try a quieter space or reduce distracting background sound.",
                "Thoughts": "Keep a small notepad beside you to write down unrelated thoughts.",
                "Other": "Notice when distractions happen and change one thing at a time."}
        return (f"Your most logged distraction: {top}", tips[top])
    if summary["focus"] < 70:
        return ("Try Active Recall", "Read a small section, close your notes, and answer a few questions from memory. Take breaks when you need them.")
    if summary["techniques"]:
        best = summary["techniques"][0]
        return ("Keep experimenting", f'{best["name"]} has your highest average focus rating so far ({best["focus"]}%). Compare it with another technique over more sessions.')
    return ("Keep exploring", "Try a different study technique during your next study session.")
