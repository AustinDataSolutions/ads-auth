"""Links to the other ADS tools for Streamlit app sidebars."""

from __future__ import annotations

from ads_auth.ui import with_icon

# Kept separate from authentication and app settings so every Streamlit app can
# place this shared section after its own sidebar content.
ADS_TOOLS = (
    (":material/fact_check:", "Automatic Audit", "https://aarp-automatic-audit.onrender.com/"),
    (":material/manage_search:", "Rules Finder", "https://model-rules-finder.onrender.com/"),
    (":material/summarize:", "Report Summarizer", "https://periodic-report-summarizer.onrender.com/"),
    (":material/scatter_plot:", "Themes Explorer", "https://aarp-themes-explorer.onrender.com/"),
    (":material/edit_note:", "Topic Builder", "https://topic-builder.onrender.com/"),
)


def render_other_ads_tools(st_module) -> None:
    """Add the shared ADS-tools section below an application's existing sidebar items."""
    with st_module.sidebar:
        st_module.divider()
        st_module.markdown("**Other tools from ADS:**")
        for icon, name, url in ADS_TOOLS:
            st_module.markdown(
                with_icon(icon, f'<a href="{url}" target="_blank" rel="noopener noreferrer" '
                                f'style="text-decoration: none;"><strong>{name}</strong></a>'),
                unsafe_allow_html=True,
            )
