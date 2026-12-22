"""Focus Detective - Section 2: Data Analysis & Learning Techniques."""

from .distraction_detective import (
    count_distractions,
    get_top_distractions,
    compare_distractions_by_session,
)
from .analysis import (
    compare_techniques,
    calculate_overall_stats,
    get_best_technique,
)
from .techniques import LEARNING_TECHNIQUES, get_technique
from .recommendations import generate_recommendations
from .report import build_focus_report, show_report

__all__ = [
    "count_distractions",
    "get_top_distractions",
    "compare_distractions_by_session",
    "compare_techniques",
    "calculate_overall_stats",
    "get_best_technique",
    "LEARNING_TECHNIQUES",
    "get_technique",
    "generate_recommendations",
    "build_focus_report",
    "show_report",
]
