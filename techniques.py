"""Descriptions and study guidance for the seven supported learning techniques."""

LEARNING_TECHNIQUES = {
    "Pomodoro": {
        "name": "Pomodoro Technique",
        "description": "Study in focused time blocks separated by short breaks.",
        "how_to_use": "Try 25 minutes of focused study followed by a 5-minute break. Adjust the timing to your needs.",
        "best_for": "Starting tasks and managing study time.",
    },
    "Active Recall": {
        "name": "Active Recall",
        "description": "Retrieve information from memory instead of only rereading it.",
        "how_to_use": "Close your notes and answer questions, use flashcards, or explain the topic from memory.",
        "best_for": "Checking understanding and remembering information.",
    },
    "Spaced Repetition": {
        "name": "Spaced Repetition",
        "description": "Review information at increasing intervals over time.",
        "how_to_use": "Schedule reviews after learning, then revisit the material over the following days.",
        "best_for": "Long-term retention.",
    },
    "Feynman": {
        "name": "Feynman Technique",
        "description": "Explain a concept in simple language, identify gaps, and clarify them.",
        "how_to_use": "Explain the idea as if teaching a beginner. Return to your notes when you find a gap.",
        "best_for": "Understanding difficult concepts.",
    },
    "Mind Mapping": {
        "name": "Mind Mapping",
        "description": "Organize a topic visually by connecting a central idea to related ideas.",
        "how_to_use": "Write the main topic in the center and connect branches for key ideas and examples.",
        "best_for": "Seeing relationships between ideas.",
    },
    "Practice-Based Learning": {
        "name": "Practice-Based Learning",
        "description": "Learn by applying ideas through exercises, problems, or practical tasks.",
        "how_to_use": "Solve practice questions or complete a task, then review mistakes.",
        "best_for": "Applying knowledge and building problem-solving skills.",
    },
    "Interleaved Learning": {
        "name": "Interleaved Learning",
        "description": "Mix related topics or problem types during a study period instead of practicing only one type.",
        "how_to_use": "Alternate between related topics or question types, and identify which method each question needs.",
        "best_for": "Choosing between methods and recognizing different problem types.",
    },
}

# Accept a few common spelling variants so data from other sections remains compatible.
TECHNIQUE_ALIASES = {
    "pomodoro technique": "Pomodoro",
    "active recall": "Active Recall",
    "spaced repetition": "Spaced Repetition",
    "feynman technique": "Feynman",
    "feynman": "Feynman",
    "mind mapping": "Mind Mapping",
    "practice based learning": "Practice-Based Learning",
    "practice-based learning": "Practice-Based Learning",
    "interleaved learning": "Interleaved Learning",
}

def normalize_technique(value):
    """Return the standard technique key, or the original value if unknown."""
    if value is None:
        return "Not specified"
    cleaned = " ".join(str(value).strip().split())
    return TECHNIQUE_ALIASES.get(cleaned.lower(), cleaned)

def get_technique(name):
    """Return information for a technique name, or None if it is not listed."""
    key = normalize_technique(name)
    return LEARNING_TECHNIQUES.get(key)
