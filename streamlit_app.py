import streamlit as st
import pandas as pd

# -----------------------
# Page config
# -----------------------
st.set_page_config(
    page_title="3D In-Vitro Lead Qualification Dashboard",
    layout="wide"
)

# -----------------------
# Load data
# -----------------------
@st.cache_data
def load_data():
    return pd.read_csv("ranked_leads.csv")

df = load_data()

# -----------------------
# Sidebar filters
# -----------------------
st.sidebar.title("🔍 Filters")

search_query = st.sidebar.text_input(
    "Search (Name, Title, Company, Location)"
)

min_score = st.sidebar.slider(
    "Minimum Probability Score",
    min_value=0,
    max_value=100,
    value=0
)

# -----------------------
# Apply filters
# -----------------------
filtered_df = df[df["probability"] >= min_score]

if search_query:
    search_query = search_query.lower()
    filtered_df = filtered_df[
        filtered_df.apply(
            lambda row: search_query in " ".join(row.astype(str)).lower(),
            axis=1
        )
    ]

# -----------------------
# Main UI
# -----------------------
st.title("3D In-Vitro Lead Qualification Dashboard")

st.markdown(
    """
    This dashboard identifies, enriches, and ranks life-science professionals
    based on their probability of working with **3D in-vitro models**.
    """
)

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# -----------------------
# Download button
# -----------------------
st.download_button(
    label="📥 Download Qualified Leads (CSV)",
    data=filtered_df.to_csv(index=False),
    file_name="qualified_leads.csv",
    mime="text/csv"
)

# -----------------------
# Footer
# -----------------------
st.markdown(
    """
    ---
    **Demo Web Agent** · Identification → Enrichment → Ranking · Built with Streamlit
    """
)
