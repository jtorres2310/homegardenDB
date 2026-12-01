import streamlit as st
import psycopg2
import pandas as pd

st.set_page_config(
    page_title="Home Garden Chemical & Remedy Explorer",
    page_icon="🪴",
    layout="wide"  #full browser width so columns aren't cramped
)

#to connect to database you can use psycopg2 library, which is a PostgreSQL adapter for Python.
@st.cache_resource(ttl=1800) # Cache the connection for 30 minutes to avoid reconnecting on every rerun
def init_connection():
    connection = psycopg2.connect(**st.secrets["postgres"])
    return connection

conn = init_connection()

# Helper function to run SELECT queries and return a clean table (DataFrame)
def run_query(query, params=None):
    with conn.cursor() as cur:
        cur.execute(query, params)
        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description]
        return pd.DataFrame(rows, columns=columns)

# Helper for INSERT / UPDATE / DELETE queries
def execute_write(query, params=None):
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e

@st.fragment
def user_activity_section():
    st.header("User Activity")
    with st.expander("🕒 View & Manage Recent User Searches", expanded=False):
        history_df = run_query("""
            SELECT s.search_id AS "Search ID",
                   u.name AS "User",
                   STRING_AGG(c.name, ', ' ORDER BY c.name) AS "Searched Chemicals"
            FROM search s
            JOIN app_user u ON s.user_id = u.user_id
            JOIN search_chemical sc ON s.search_id = sc.search_id
            JOIN chemical c ON sc.chemical_id = c.chemical_id
            GROUP BY s.search_id, u.name
            ORDER BY s.search_id DESC
            LIMIT 15;
        """)
        st.dataframe(history_df, use_container_width=True, hide_index=True)

        # Clear Search History for the currently selected sidebar user
        st.divider()
        if selected_user_id is not None:
            # Extract just the user's name from "Name (ID: X)"
            clean_user_name = selected_user_label.split(" (ID:")
            if st.button(f"🗑️ Clear Search History for {clean_user_name}", use_container_width=True):
                execute_write("DELETE FROM search WHERE user_id = %s;", (selected_user_id,))
                st.toast(f"Cleared search history for {clean_user_name}!", icon="🗑️")
                st.rerun(scope="fragment")
        else:
            st.caption("💡 Select a specific user in the sidebar to manage or clear their search history.")

st.title("🪴 Home Garden Chemical & Remedy Explorer 🪲 ")

# --- SIDEBAR CONTROLS ---
st.sidebar.title("User & Search Controls")

# 1. User selection dropdown for logging searches (INSERT)
users_df = run_query("SELECT user_id, name FROM app_user ORDER BY name;")
user_options = {"Guest (Do not log search)": None}
for _, u_row in users_df.iterrows():
    user_options[f"{u_row['name']} (ID: {u_row['user_id']})"] = int(u_row["user_id"])

selected_user_label = st.sidebar.selectbox("Active User:", list(user_options.keys()))
selected_user_id = user_options[selected_user_label]

st.sidebar.divider()

st.sidebar.title("Chemical Categories")
st.sidebar.header("Select a category to explore:")

#chemical type multiselector
chemical_types = st.sidebar.multiselect(
    "Chemical Types",
    ("Herbicide", "Fungicide", "Pesticide"),
    default=("Herbicide", "Fungicide", "Pesticide")
)

#text search box
user_input = st.sidebar.text_input("Enter your search query:", placeholder="e.g., Glyphosate, Neem Oil, etc.")

#environmental issue multiselector
env_options_df = run_query("SELECT environmental_issue_id, name FROM environmental_issue ORDER BY name;")
env_filter_map = {"All Environmental Issues": None}
for _, e_row in env_options_df.iterrows():
    env_filter_map[e_row["name"]] = int(e_row["environmental_issue_id"])

selected_env_name = st.sidebar.selectbox(
    "Filter by Environmental Issue:",
    list(env_filter_map.keys())
)
selected_env_id = env_filter_map[selected_env_name]

#search button pressing stuff
if "searched" not in st.session_state:
    st.session_state.searched = False

if st.sidebar.button("Search"):
    st.session_state.searched = True
    st.session_state.log_this_search = True

# --- MAIN PAGE RESULTS ---
    col1, col2= st.columns([1.6, 1.5])

    with col1:
        st.header("Search Results")
        if st.session_state.searched:
            st.write(f"Showing matches for: **{user_input or 'All Chemicals'}** | Environmental Filter: **{selected_env_name}**")

        # Build SQL query dynamically based on search text, environmental issue, and categories
        query = """
            SELECT DISTINCT c.chemical_id, c.name, c.type
            FROM chemical c
        """
        params = []

        #JOIN chemical -> chemical_environmental_issue -> environmental_issue
        if selected_env_id is not None:
            query += """
                JOIN chemical_environmental_issue cei ON c.chemical_id = cei.chemical_id
                JOIN environmental_issue ei ON cei.environmental_issue_id = ei.environmental_issue_id
            """

        query += " WHERE c.name ILIKE %s"
        params.append(f"%{user_input.strip()}%")

        if selected_env_id is not None:
            query += " AND ei.environmental_issue_id = %s"
            params.append(selected_env_id)

        if chemical_types:
            lowercase_types = [t.lower() for t in chemical_types]
            query += " AND c.type = ANY(%s)"
            params.append(lowercase_types)

        query += " ORDER BY c.name;"
        results_df = run_query(query, tuple(params))
        st.metric("Chemicals Found", len(results_df))

        # INSERT into search & search_chemical if a registered user clicked Search and found matches
        if st.session_state.get("log_this_search") and selected_user_id is not None and not results_df.empty:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT COALESCE(MAX(search_id), 0) + 1 FROM search;")
                    new_search_id = cur.fetchone()[0]
                    cur.execute(
                        "INSERT INTO search (search_id, user_id) VALUES (%s, %s);",
                        (new_search_id, selected_user_id)
                    )
                    for c_id in results_df["chemical_id"]:
                        cur.execute(
                            "INSERT INTO search_chemical (search_id, chemical_id) VALUES (%s, %s);",
                            (new_search_id, int(c_id))
                        )
                conn.commit()
                st.toast(f"Logged search #{new_search_id} ({len(results_df)} chemical(s))!", icon="✅")
            except Exception as e:
                conn.rollback()
                st.error(f"Could not log search: {e}")
            finally:
                st.session_state.log_this_search = False

        if results_df.empty:
            st.warning("No matching chemicals found. Try clearing the search box or selecting more categories.")
        else:
            # Display each matching chemical inside a clean, collapsible expander
            for _, row in results_df.iterrows():
                chem_id = int(row["chemical_id"])
                with st.expander(f"🧪 {row['name']} ({row['type']})"):
                    
                    # 1. Health Issues
                    health_df = run_query("""
                        SELECT h.name AS "Health Issue", h.description AS "Description"
                        FROM health_issue h
                        JOIN chemical_health_issue ch ON h.health_issue_id = ch.health_issue_id
                        WHERE ch.chemical_id = %s;
                    """, (chem_id,))
                    if not health_df.empty:
                        st.markdown("**🩺 Associated Health Issues**")
                        st.dataframe(health_df, use_container_width=True, hide_index=True)

                    # 2. Environmental Issues
                    env_df = run_query("""
                        SELECT e.name AS "Environmental Issue", e.description AS "Description"
                        FROM environmental_issue e
                        JOIN chemical_environmental_issue ce ON e.environmental_issue_id = ce.environmental_issue_id
                        WHERE ce.chemical_id = %s;
                    """, (chem_id,))
                    if not env_df.empty:
                        st.markdown("**🌍 Environmental Issues**")
                        st.dataframe(env_df, use_container_width=True, hide_index=True)

                    # 3. Remedies & Benefits
                    remedy_df = run_query("""
                        SELECT r.name AS "Safer Remedy",
                               r.description AS "How it Works",
                               rb.description AS "Benefit"
                        FROM remedy r
                        JOIN chemical_remedy cr ON r.remedy_id = cr.remedy_id
                        LEFT JOIN remedy_benefit rb ON r.remedy_id = rb.remedy_id
                        WHERE cr.chemical_id = %s;
                    """, (chem_id,))
                    if not remedy_df.empty:
                        st.markdown("**🌿 Alternative Remedies & Benefits**")
                        st.dataframe(remedy_df, use_container_width=True, hide_index=True)

# Show recent user searches from app_user -> search -> search_chemical -> chemical
    with col2:
        user_activity_section()
    

#terminal commands to start and stop the PostgreSQL service on macOS using Homebrew
#brew services start postgresql
#brew services stop postgresql
#psql postgres to login
#\q or exit to quit

#to activate the streamlit app, first activate the .venv:
# source /Users/jrt/Documents/streamlit/streamlit_demo.py/.venv/bin/activate

#and then run the following commands in your terminal:
# streamlit run project.py
