"""Distraction counting and session-by-session comparison."""

from collections import Counter

def _session_distractions(session):
    """Safely read distractions as a list of non-empty labels."""
    raw = session.get("distractions", [])
    if raw is None:
        return []
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, (list, tuple, set)):
        return []
    return [str(item).strip() for item in raw if str(item).strip()]

def count_distractions(sessions):
    """Return a Counter mapping each distraction to its total occurrences."""
    counts = Counter()
    for session in sessions or []:
        counts.update(_session_distractions(session))
    return counts

def get_top_distractions(sessions, limit=5):
    """Return the most frequent distractions as a list of (name, count) pairs."""
    if limit < 1:
        return []
    return count_distractions(sessions).most_common(limit)

def compare_distractions_by_session(sessions):
    """Return one summary row per session, preserving the input order."""
    results = []
    for index, session in enumerate(sessions or [], start=1):
        distractions = _session_distractions(session)
        results.append({
            "session_number": index,
            "date": session.get("date", "Not specified"),
            "technique": session.get("technique", "Not specified"),
            "distraction_count": len(distractions),
            "distractions": distractions,
        })
    return results
