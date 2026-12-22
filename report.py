"""Focus Intelligence Report: data summary and optional Streamlit display."""

from .analysis import calculate_overall_stats, compare_techniques, get_best_technique
from .distraction_detective import count_distractions, get_top_distractions
from .recommendations import generate_recommendations

def build_focus_report(sessions):
    """Build a Python dictionary containing all report sections."""
    stats = calculate_overall_stats(sessions)
    distraction_counts = count_distractions(sessions)
    technique_results = compare_techniques(sessions)
    best = get_best_technique(technique_results)
    recommendations = generate_recommendations(sessions)

    return {
        "overview": stats,
        "distractions": dict(distraction_counts),
        "top_distractions": get_top_distractions(sessions),
        "technique_comparison": technique_results,
        "best_technique": best,
        "recommendations": recommendations,
    }

def show_report(sessions):
    """Render the report in Streamlit. Import Streamlit only when this is called."""
    import streamlit as st
    import pandas as pd

    report = build_focus_report(sessions)

    st.title("Focus Intelligence Report")
    st.caption("Insights are calculated from the study sessions recorded in your account.")

    stats = report["overview"]
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Study Time", f"{stats['total_study_hours']} hours")
    col2.metric("Study Sessions", stats["total_sessions"])
    focus = stats["average_focus"]
    col3.metric("Average Focus", f"{focus}/5" if focus is not None else "Not enough data")

    st.subheader("Top Distractions")
    if report["top_distractions"]:
        distraction_df = pd.DataFrame(
            report["top_distractions"],
            columns=["Distraction", "Occurrences"]
        )
        st.bar_chart(distraction_df.set_index("Distraction"))
        st.dataframe(distraction_df, use_container_width=True, hide_index=True)
    else:
        st.info("No distractions have been recorded yet.")

    st.subheader("Learning Technique Comparison")
    if report["technique_comparison"]:
        technique_df = pd.DataFrame(report["technique_comparison"])
        st.dataframe(technique_df, use_container_width=True, hide_index=True)
        chart_df = technique_df.dropna(subset=["avg_focus"])
        if not chart_df.empty:
            st.bar_chart(chart_df.set_index("technique")[["avg_focus"]])
    else:
        st.info("Record study sessions with learning techniques to compare results.")

    st.subheader("Best Recorded Technique")
    best = report["best_technique"]
    if best:
        st.success(
            f"{best['technique']} has the highest average focus "
            f"({best['avg_focus']}/5) across {best['sessions']} sessions."
        )
        st.caption("This is the best result in the recorded data, not a guarantee it will work best every time.")
    else:
        st.info("At least two sessions using the same technique are needed for a comparison.")

    st.subheader("Personal Recommendations")
    for item in report["recommendations"]:
        with st.container(border=True):
            st.markdown(f"**{item['title']}**")
            st.write(item["message"])
            st.caption(item["evidence"])

    return report
