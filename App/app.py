from __future__ import annotations

import base64
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------
# Paths and backend
# ---------------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
ASSET_DIR = APP_DIR / "asset"

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from main import load_records, screen_name  # noqa: E402
from candidateFiltering import filter_candidates  # noqa: E402


st.set_page_config(
    page_title="Sanctions Matching Check",
    page_icon=":material/search:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def image_as_data_uri(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    suffix = path.suffix.lower()
    mime = "image/jpeg" if suffix in {".jpg", ".jpeg"} else "image/png"
    return f"data:{mime};base64,{encoded}"


# Background.png is optional. UI.png is the visual reference and should
# not be used as the application's background.
background_path = ASSET_DIR / "Background.png"
background_css = "background-color: #f4f5fa;"
if background_path.is_file():
    background_css = (
        "background-image: "
        "linear-gradient(rgba(244, 245, 250, 0.72), rgba(244, 245, 250, 0.72)), "
        f"url('{image_as_data_uri(background_path)}');"
        "background-size: cover;"
        "background-position: center top;"
        "background-attachment: fixed;"
        "background-color: #f4f5fa;"
    )

RESULT_BOX_HEIGHT = 510
RESULT_TABLE_HEIGHT = 468

st.markdown(
    f"""
    <style>
    :root {{
        color-scheme: light;
        --navy: #29259B;
        --navy-hover: #211D83;
        --red: #F21B0B;
        --red-hover: #D71608;
        --ink: #111111;
        --muted: #667085;
        --border: #E2E3E8;
        --surface: #FFFFFF;
    }}

    html, body, [class*="css"] {{
        font-family: Arial, "DM Sans", "Helvetica Neue", sans-serif;
        color: var(--ink);
    }}

    .stApp {{
        color-scheme: light;
        {background_css}
    }}

    /* Remove Streamlit's default top header gap while keeping toolbar unobstructed. */
    [data-testid="stHeader"] {{
        height: 0;
        min-height: 0;
        background: transparent;
    }}
    [data-testid="stToolbar"] {{
        right: 1rem;
    }}
    [data-testid="stMainBlockContainer"] {{
        max-width: 100%;
        padding: 0 2rem 1.5rem 2rem;
    }}

    /* Top white header matching asset/UI.png (70-75 px height). */
    .topbar {{
        background: var(--surface);
        height: 72px;
        min-height: 72px;
        margin: 0 -2rem 1.5rem -2rem;
        padding: 0 2rem;
        display: flex;
        align-items: center;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.14);
        position: relative;
        z-index: 1;
    }}
    .topbar-title {{
        font-size: clamp(24px, 1.9vw, 31px);
        line-height: 1.2;
        font-weight: 400;
        letter-spacing: -0.4px;
        color: #111111;
        margin: 0;
    }}
    .topbar-title span {{
        color: var(--navy);
        font-weight: 700;
    }}

    /* Input section: single unified Input Data + Text Input bar + Search + Clear. */
    .st-key-search_form {{
        border: 0 !important;
        padding: 0 !important;
        margin: 0 !important;
    }}
    .st-key-search_form [data-testid="stVerticalBlock"],
    .st-key-search_form [data-testid="stHorizontalBlock"],
    .st-key-search_form [data-testid="stElementContainer"],
    .st-key-search_form [data-testid="stFormSubmitButton"] {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    .st-key-search_form [data-testid="stVerticalBlock"] {{
        gap: 0 !important;
    }}
    div[data-testid="stTextInput"] {{
        margin: 0 !important;
        padding: 0 !important;
        width: 100%;
        height: 52px !important;
        min-height: 52px !important;
        max-height: 52px !important;
        color-scheme: light;
    }}
    div[data-testid="stTextInput"] label,
    div[data-testid="stTextInput"] [data-testid="stWidgetLabel"],
    div[data-testid="stTextInput"] [data-testid="InputInstructions"] {{
        display: none !important;
    }}
    div[data-testid="stTextInput"] > div {{
        height: 52px !important;
        min-height: 52px !important;
        max-height: 52px !important;
        margin: 0 !important;
        padding: 0 !important;
        border: 0 !important;
        background: transparent !important;
        box-shadow: none !important;
    }}
    div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
    div[data-testid="stTextInput"] [data-baseweb="input"],
    div[data-testid="stTextInput"] [data-baseweb="base-input"] {{
        position: relative;
        display: flex !important;
        align-items: center !important;
        height: 52px !important;
        min-height: 52px !important;
        max-height: 52px !important;
        box-sizing: border-box !important;
        background: #FFFFFF !important;
        background-color: #FFFFFF !important;
        color: #111111 !important;
        border: 0 !important;
        border-radius: 12px !important;
        padding: 0 !important;
        margin: 0 !important;
        overflow: hidden !important;
        box-shadow: inset 0 0 0 1px var(--border) !important;
    }}
    div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"]::before {{
        content: "Input Data";
        flex: 0 0 24.64%;
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
        box-sizing: border-box;
        background: var(--navy);
        color: #FFFFFF;
        font-size: clamp(15px, 1.15vw, 19px);
        font-weight: 700;
        line-height: 1;
        white-space: nowrap;
        padding: 0 12px;
        position: relative;
        z-index: 2;
    }}
    div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"]:focus-within,
    div[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {{
        box-shadow: inset 0 0 0 1.5px #9e9ce6 !important;
        background: #FFFFFF !important;
        background-color: #FFFFFF !important;
    }}
    div[data-testid="stTextInput"] [data-testid="stTextInputField"],
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextInput"] input:hover,
    div[data-testid="stTextInput"] input:focus {{
        flex: 1 1 75.36% !important;
        min-width: 0 !important;
        height: 50px !important;
        min-height: 50px !important;
        max-height: 50px !important;
        box-sizing: border-box !important;
        border: 0 !important;
        border-radius: 0 12px 12px 0 !important;
        background: #FFFFFF !important;
        background-color: #FFFFFF !important;
        color: #111111 !important;
        -webkit-text-fill-color: #111111 !important;
        caret-color: #111111 !important;
        font-size: 17px !important;
        line-height: 50px !important;
        padding: 0 16px !important;
        margin: 0 !important;
        box-shadow: none !important;
    }}
    div[data-testid="stTextInput"] input:-webkit-autofill,
    div[data-testid="stTextInput"] input:-webkit-autofill:hover,
    div[data-testid="stTextInput"] input:-webkit-autofill:focus {{
        -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
        box-shadow: 0 0 0 1000px #FFFFFF inset !important;
        -webkit-text-fill-color: #111111 !important;
    }}
    div[data-testid="stTextInput"] input::placeholder {{
        color: #98A2B3 !important;
        opacity: 1 !important;
    }}

    /* Scoped button styles so Search, Clear, and Download CSV never collide. */
    .st-key-search_button button,
    .st-key-clear_button button {{
        height: 52px !important;
        min-height: 52px !important;
        max-height: 52px !important;
        box-sizing: border-box !important;
        width: 100%;
        margin: 0 !important;
        border-radius: 12px;
        font-size: clamp(30px, 1.15vw, 35px);
        font-weight: 700;
        line-height: 1;
        border: 0;
        color: #FFFFFF;
        padding: 0 12px;
        box-shadow: none;
        transition: background-color 0.15s ease;
    }}
    .st-key-search_button button {{
        background-color: var(--navy);
        color: #FFFFFF;
    }}
    .st-key-search_button button:hover,
    .st-key-search_button button:focus-visible {{
        background-color: var(--navy-hover);
        color: #FFFFFF;
        border: 0;
    }}
    .st-key-clear_button button {{
        background-color: var(--red);
        color: #FFFFFF;
    }}
    .st-key-clear_button button:hover,
    .st-key-clear_button button:focus-visible {{
        background-color: var(--red-hover);
        color: #FFFFFF;
        border: 0;
    }}

    /* Result section heading & container box. */
    .result-heading {{
        font-size: 24px;
        font-weight: 700;
        line-height: 1.2;
        margin: 1rem 0 0.5rem;
        color: var(--ink);
    }}
    .result-meta {{
        color: var(--muted);
        font-size: 13.5px;
        line-height: 1.3;
        margin: 0;
        text-align: right;
    }}
    .result-meta b {{
        color: var(--ink);
    }}
    .st-key-download_csv_button button {{
        height: 36px;
        min-height: 36px;
        border-radius: 10px;
        border: 1px solid var(--border);
        background-color: var(--surface);
        color: var(--ink);
        font-size: 13px;
        font-weight: 600;
        padding: 0 12px;
    }}
    .st-key-download_csv_button button:hover {{
        border-color: var(--navy);
        color: var(--navy);
        background-color: #F8F9FC;
    }}

    .st-key-result_panel {{
        background-color: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(17, 24, 39, 0.05);
        overflow: hidden;
    }}
    .empty-state {{
        height: {RESULT_TABLE_HEIGHT}px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        color: var(--muted);
        font-size: 15px;
        gap: 6px;
    }}
    .empty-state-title {{
        color: #344054;
        font-weight: 600;
        font-size: 16px;
    }}
    div[data-testid="stDataFrame"] {{
        background-color: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
        overflow: hidden;
    }}
    .footer {{
        text-align: center;
        color: var(--muted);
        font-size: 12px;
        margin: 14px 0 4px;
    }}

    @media (max-width: 760px) {{
        [data-testid="stMainBlockContainer"] {{
            padding: 0 1rem 1rem 1rem;
        }}
        .topbar {{
            margin: 0 -1rem 1.15rem -1rem;
            height: 64px;
            min-height: 64px;
            padding: 0 1rem;
        }}
        div[data-testid="stTextInput"] {{
            height: 48px !important;
            min-height: 48px !important;
            max-height: 48px !important;
        }}
        div[data-testid="stTextInput"] > div,
        div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"],
        div[data-testid="stTextInput"] [data-baseweb="input"],
        div[data-testid="stTextInput"] [data-baseweb="base-input"] {{
            height: 48px !important;
            min-height: 48px !important;
            max-height: 48px !important;
            border-radius: 10px !important;
        }}
        div[data-testid="stTextInput"] [data-testid="stTextInputRootElement"]::before {{
            flex: 0 0 auto;
            min-width: 104px;
            font-size: 15px;
            padding: 0 14px;
        }}
        div[data-testid="stTextInput"] [data-testid="stTextInputField"],
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextInput"] input:hover,
        div[data-testid="stTextInput"] input:focus {{
            height: 46px !important;
            min-height: 46px !important;
            max-height: 46px !important;
            line-height: 46px !important;
            font-size: 15px !important;
            border-radius: 0 10px 10px 0 !important;
        }}
        .st-key-search_button button,
        .st-key-clear_button button {{
            min-height: 48px !important;
            height: 48px !important;
            max-height: 48px !important;
            font-size: 15px;
            border-radius: 10px;
        }}
        .result-meta {{
            text-align: left;
        }}
        .st-key-result_panel {{
            padding: 12px;
        }}
        .empty-state {{
            height: 360px;
        }}
    }}
    </style>

    <div class="topbar">
        <h1 class="topbar-title"><span>Sanctions</span> Matching Check</h1>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading local sanctions list...")
def get_records() -> list[dict]:
    return load_records()


try:
    records = get_records()
except Exception as exc:
    st.error(f"Unable to load sanctions list: {exc}")
    st.stop()


# Default search settings are intentionally kept out of the main UI so
# the page follows the clean reference layout. Adjust these constants
# when tuning the matching engine.
MIN_EDIT_SIMILARITY = 50
MATCH_THRESHOLD = 80
PHONETIC_WEIGHT = 0.5
REQUIRE_FIRST_LETTER = False
MAX_RESULTS = 500


if "search_results" not in st.session_state:
    st.session_state.search_results = None
if "searched_name" not in st.session_state:
    st.session_state.searched_name = ""
if "query" not in st.session_state:
    st.session_state.query = ""
if "empty_query_warning" not in st.session_state:
    st.session_state.empty_query_warning = False
if "candidate_filter_count" not in st.session_state:
    st.session_state.candidate_filter_count = 0


def clear_search() -> None:
    st.session_state.query = ""
    st.session_state.search_results = None
    st.session_state.searched_name = ""
    st.session_state.empty_query_warning = False
    st.session_state.candidate_filter_count = 0


def build_result_table(matches: list[dict]) -> pd.DataFrame:
    display_matches = matches[:MAX_RESULTS]
    return pd.DataFrame(
        [
            {
                "Rank": rank,
                "Sanctions Name": item.get("candidate_name", ""),
                "Entity ID": item.get("entity_id", ""),
                "Entity Type": item.get("entity_type", ""),
                "Sanctions List": item.get("sanctions_list", ""),
                "Jaro-Winkler": round(
                    item.get("scores", {}).get("full_name_jaro_winkler", 0), 2
                ),
                "Name-Part": round(
                    item.get("scores", {}).get("name_part_composite", 0), 2
                ),
                "Final Score": round(
                    item.get("scores", {}).get("final_score", 0), 2
                ),
                "Status": (
                    ["Potential Match"]
                    if item.get("is_match")
                    else ["Below Threshold"]
                ),
            }
            for rank, item in enumerate(display_matches, start=1)
        ]
    )


def build_export_table(matches: list[dict], searched_name: str) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Rank": rank,
                "Transaction_Name": searched_name,
                "Candidate_Name": item.get("candidate_name"),
                "Entity_ID": item.get("entity_id"),
                "Entity_Type": item.get("entity_type"),
                "Sanctions_List": item.get("sanctions_list"),
                "Final_Score": item.get("scores", {}).get("final_score"),
                "Full_Name_Jaro_Winkler": item.get("scores", {}).get(
                    "full_name_jaro_winkler"
                ),
                "Name_Part_Composite": item.get("scores", {}).get(
                    "name_part_composite"
                ),
                "Potential_Match": item.get("is_match"),
            }
            for rank, item in enumerate(matches, start=1)
        ]
    )


with st.form("search_form", border=False):
    # Column proportions: Input Data Label (17%) + Text Input (52%) = 69%,
    # Search (15%), Clear (15%).
    input_col, search_col, clear_col = st.columns(
        [0.69, 0.15, 0.15],
        gap="small",
        vertical_alignment="center",
    )

    with input_col:
        query = st.text_input(
            "Input Data",
            key="query",
            placeholder="Enter individual or entity name...",
            label_visibility="collapsed",
        )

    with search_col:
        search_clicked = st.form_submit_button(
            "Search",
            type="primary",
            width="stretch",
            key="search_button",
        )

    with clear_col:
        clear_clicked = st.form_submit_button(
            "Clear",
            width="stretch",
            key="clear_button",
            on_click=clear_search,
        )


if search_clicked and not clear_clicked:
    cleaned_query = query.strip()
    if not cleaned_query:
        st.session_state.empty_query_warning = True
    else:
        st.session_state.empty_query_warning = False
        try:
            with st.spinner("Scoring all records in the local sanctions list..."):
                # Keep the 50% candidate filter as a diagnostic count, but do not
                # exclude lower-filter-score records from the scored result table.
                filter_candidates_found = filter_candidates(
                    cleaned_query,
                    records,
                    min_similarity=MIN_EDIT_SIMILARITY,
                    require_first_letter=REQUIRE_FIRST_LETTER,
                )
                matches = screen_name(
                    cleaned_query,
                    records,
                    min_edit_similarity=0,
                    require_first_letter=REQUIRE_FIRST_LETTER,
                    phonetic_weight=PHONETIC_WEIGHT,
                    match_threshold=MATCH_THRESHOLD,
                )
            st.session_state.candidate_filter_count = len(filter_candidates_found)
            st.session_state.search_results = matches
            st.session_state.searched_name = cleaned_query
        except Exception as exc:
            st.error(f"Search failed: {exc}")

if st.session_state.empty_query_warning:
    st.warning("Please enter a name to search.", icon=":material/warning:")


matches = st.session_state.search_results
heading_col, actions_col = st.columns([1.2, 4.2], vertical_alignment="bottom")
with heading_col:
    st.markdown('<div class="result-heading">Result.</div>', unsafe_allow_html=True)
with actions_col:
    if matches:
        export_df = build_export_table(
            matches, st.session_state.searched_name
        )
        with st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
        ):
            st.download_button(
                "Download CSV",
                data=export_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="sanctions_matching_results.csv",
                mime="text/csv",
                icon=":material/download:",
                key="download_csv_button",
            )


# Result panel keeps a consistent white card box matching asset/UI.png.
# Search results are rendered strictly as a clean table inside this box.
with st.container(key="result_panel", height=RESULT_BOX_HEIGHT, border=False):
    if matches is None:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">Search results will appear here.</div>'
            "<div>Enter a name above and click Search to view matching candidates.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    elif not matches:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">No records available to score.</div>'
            "<div>The local sanctions list did not return any records.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        result_df = build_result_table(matches)
        st.dataframe(
            result_df,
            width="stretch",
            height=RESULT_TABLE_HEIGHT,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn(
                    "Rank", format="%d", width=65, alignment="center"
                ),
                "Sanctions Name": st.column_config.TextColumn(
                    "Sanctions Name", width="medium"
                ),
                "Entity ID": st.column_config.TextColumn("Entity ID", width=145),
                "Entity Type": st.column_config.TextColumn(
                    "Entity Type", width=105
                ),
                "Sanctions List": st.column_config.TextColumn(
                    "Sanctions List", width=145
                ),
                "Jaro-Winkler": st.column_config.NumberColumn(
                    "Jaro-Winkler", format="%.2f%%", width=110
                ),
                "Name-Part": st.column_config.NumberColumn(
                    "Name-Part", format="%.2f%%", width=100
                ),
                "Final Score": st.column_config.NumberColumn(
                    "Final Score", format="%.2f%%", width=105
                ),
                "Status": st.column_config.MultiselectColumn(
                    "Status",
                    options=["Potential Match", "Below Threshold"],
                    color=["#D9534F", "#98A2B3"],
                    width=155,
                ),
            },
            alt="Sanctions matching search results table",
        )

st.markdown(
    '<div class="footer">Sanctions Matching Check &middot; Automated similarity scores are '
    "indicators for analyst review and are not a final sanctions determination.</div>",
    unsafe_allow_html=True,
)
