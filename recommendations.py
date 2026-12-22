"""Transparent rule-based personalized recommendations."""

from .distraction_detective import count_distractions
from .analysis import compare_techniques, get_best_technique

DISTRACTION_ADVICE = {
    "Phone": "Try placing your phone out of reach during a study block.",
    "Notifications": "Try enabling Do Not Disturb or muting non-essential notifications.",
    "Noise": "Try a quieter study location or appropriate background noise control.",
    "Social Media": "Try signing out of social apps or scheduling a separate check-in break.",
    "People": "Try choosing a study time or place with fewer interruptions.",
    "Fatigue": "Consider a short break and a study schedule that allows enough rest.",
    "Overthinking": "Write down unrelated thoughts to revisit later, then return to one small task.",
}

def generate_recommendations(
    sessions,
    distraction_threshold=3,
    min_sessions_for_technique=2,
):
    """
    Generate recommendations from actual session records.
    Returns dictionaries with category, title, message and evidence.
    """
    recommendations = []
    counts = count_distractions(sessions)

    for distraction, count in counts.most_common():
        if count >= distraction_threshold:
            message = DISTRACTION_ADVICE.get(
                distraction,
                f"Review when '{distraction}' occurs and try one change to reduce interruptions."
            )
            recommendations.append({
                "category": "Distraction",
                "title": f"Frequent distraction: {distraction}",
                "message": message,
                "evidence": f"Recorded {count} times.",
            })

    comparison = compare_techniques(sessions)
    best = get_best_technique(comparison, min_sessions=min_sessions_for_technique)

    if best:
        recommendations.append({
            "category": "Learning Technique",
            "title": f"Continue testing {best['technique']}",
            "message": (
                f"This technique has the highest recorded average focus "
                f"({best['avg_focus']}/5) among techniques with at least "
                f"{min_sessions_for_technique} sessions. Try it again and keep tracking."
            ),
            "evidence": (
                f"{best['sessions']} sessions; average distractions "
                f"{best['avg_distractions']} per session."
            ),
        })
    elif sessions:
        recommendations.append({
            "category": "Learning Technique",
            "title": "Collect more comparison data",
            "message": (
                "Record at least two sessions for the same learning technique "
                "before identifying a best-performing technique."
            ),
            "evidence": "There is not enough repeated session data yet.",
        })

    if not recommendations:
        recommendations.append({
            "category": "Getting Started",
            "title": "Keep recording study sessions",
            "message": "Log your study duration, learning technique, focus rating and distractions to receive personal insights.",
            "evidence": "No recommendation rules were triggered by the current data.",
        })

    return recommendations
