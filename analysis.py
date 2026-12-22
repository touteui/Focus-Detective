"""Study-session analytics and learning-technique comparison."""

from collections import defaultdict
from statistics import mean
from .techniques import normalize_technique

def _number(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default

def compare_techniques(sessions):
    """
    Group sessions by learning technique.

    Expected session fields:
      duration (minutes), technique (string), distractions (list),
      focus_rating (1-5).
    Returns a list of dictionaries suitable for tables and charts.
    """
    groups = defaultdict(list)
    for session in sessions or []:
        technique = normalize_technique(session.get("technique"))
        groups[technique].append(session)

    results = []
    for technique, rows in groups.items():
        durations = [_number(row.get("duration")) for row in rows]
        focus_scores = [
            _number(row.get("focus_rating"))
            for row in rows
            if row.get("focus_rating") not in (None, "")
        ]
        distraction_counts = []
        for row in rows:
            raw = row.get("distractions", [])
            if raw is None:
                raw = []
            elif isinstance(raw, str):
                raw = [raw]
            distraction_counts.append(len(raw) if isinstance(raw, (list, tuple, set)) else 0)

        results.append({
            "technique": technique,
            "sessions": len(rows),
            "avg_duration": round(mean(durations), 2) if durations else 0,
            "avg_focus": round(mean(focus_scores), 2) if focus_scores else None,
            "avg_distractions": round(mean(distraction_counts), 2) if distraction_counts else 0,
            "total_distractions": sum(distraction_counts),
        })

    return sorted(results, key=lambda item: item["technique"].lower())

def calculate_overall_stats(sessions):
    """Calculate overall study time, session count, focus average and distractions."""
    rows = sessions or []
    durations = [_number(row.get("duration")) for row in rows]
    focus_scores = [
        _number(row.get("focus_rating"))
        for row in rows
        if row.get("focus_rating") not in (None, "")
    ]
    total_distractions = 0
    for row in rows:
        raw = row.get("distractions", [])
        if raw is None:
            raw = []
        elif isinstance(raw, str):
            raw = [raw]
        if isinstance(raw, (list, tuple, set)):
            total_distractions += len(raw)

    return {
        "total_study_minutes": round(sum(durations), 2),
        "total_study_hours": round(sum(durations) / 60, 2),
        "total_sessions": len(rows),
        "average_focus": round(mean(focus_scores), 2) if focus_scores else None,
        "total_distractions": total_distractions,
    }

def get_best_technique(technique_results, min_sessions=2):
    """
    Select the technique with the highest average focus.
    Require at least min_sessions so a single session is not treated as strong evidence.
    Ties are resolved by fewer average distractions, then longer average duration.
    """
    eligible = [
        row for row in (technique_results or [])
        if row.get("avg_focus") is not None
        and row.get("sessions", 0) >= min_sessions
    ]
    if not eligible:
        return None
    return sorted(
        eligible,
        key=lambda row: (
            -row["avg_focus"],
            row.get("avg_distractions", 0),
            -row.get("avg_duration", 0),
        ),
    )[0]
