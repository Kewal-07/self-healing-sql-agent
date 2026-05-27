import json
import os

import pandas as pd
import requests
import streamlit as st


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

EXAMPLE_QUESTIONS = [
    "Show top 5 customers by spending",
    "What is the revenue by category?",
    "Show monthly sales trend",
    "What is the most used payment method?",
    "Which cities have the most orders?",
    "Show low stock products",
    "What is the average order value?",
]


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 3.25rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }

        [data-testid="stSidebar"] {
            background: #151816;
            border-right: 1px solid #30362f;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label {
            color: #f4f1e9;
        }

        .app-header {
            border-bottom: 1px solid #363c43;
            padding-bottom: 1rem;
            margin-bottom: 1.25rem;
        }

        .app-title {
            font-size: 2.2rem;
            font-weight: 750;
            line-height: 1.1;
            margin: 0;
            color: #f8f5ee;
        }

        .app-subtitle {
            color: #b8c0b8;
            font-size: 1rem;
            margin-top: 0.4rem;
        }

        .section-label {
            color: #aeb8b0;
            font-size: 0.8rem;
            font-weight: 700;
            letter-spacing: 0;
            text-transform: uppercase;
            margin: 1.2rem 0 0.4rem 0;
        }

        div[data-testid="stMetric"] {
            background: #181d22;
            border: 1px solid #343c44;
            border-radius: 8px;
            padding: 0.85rem 1rem;
        }

        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #f4f1e9;
        }

        div[data-testid="stCodeBlock"] {
            border: 1px solid #343c44;
            border-radius: 8px;
        }

        .stButton > button {
            border-radius: 8px;
            font-weight: 650;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def ask_backend(question: str, max_retries: int) -> dict:
    response = requests.post(
        f"{API_URL}/ask",
        json={
            "question": question,
            "max_retries": max_retries,
        },
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def show_backend_status() -> None:
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()
        st.sidebar.success("Backend connected")
    except requests.RequestException:
        st.sidebar.error("Backend unavailable")


def show_result_table(columns: list[str], rows: list[list]) -> None:
    if not rows:
        st.info("No rows returned.")
        return

    dataframe = pd.DataFrame(rows, columns=columns)
    st.dataframe(dataframe, use_container_width=True, hide_index=True)


def show_json_like_answer(answer: str) -> None:
    try:
        parsed_answer = json.loads(answer)
    except (TypeError, json.JSONDecodeError):
        st.write(answer)
        return

    if isinstance(parsed_answer, list) and parsed_answer:
        st.dataframe(pd.DataFrame(parsed_answer), use_container_width=True, hide_index=True)
    else:
        st.write(answer)


def show_final_answer(answer: str, columns: list[str], rows: list[list]) -> None:
    if answer:
        show_json_like_answer(answer)
        return

    if rows and columns:
        st.write(f"Returned {len(rows)} row(s).")
        return

    st.write("No matching data was found.")


def show_trace(trace: list[dict]) -> None:
    if not trace:
        st.info("No trace available.")
        return

    for item in trace:
        status = item.get("status", "unknown")
        attempt = item.get("attempt", "?")

        with st.expander(f"Attempt {attempt}: {status}", expanded=False):
            st.code(item.get("generated_sql") or "", language="sql")

            if item.get("explanation"):
                st.markdown("**Explanation**")
                st.write(item["explanation"])

            if item.get("correction_note"):
                st.markdown("**Correction note**")
                st.write(item["correction_note"])

            if item.get("error_message"):
                st.markdown("**Error**")
                st.error(item["error_message"])


def main() -> None:
    st.set_page_config(
        page_title="Self-Healing SQL Agent",
        page_icon=":material/database:",
        layout="wide",
    )
    apply_theme()

    st.markdown(
        """
        <div class="app-header">
          <h1 class="app-title">Self-Healing SQL Agent</h1>
          <p class="app-subtitle">Ask the e-commerce database a question, inspect the generated SQL, and review every retry attempt.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.title("Controls")
    show_backend_status()
    st.sidebar.markdown("### Examples")

    if "question" not in st.session_state:
        st.session_state.question = EXAMPLE_QUESTIONS[0]
    if "last_result" not in st.session_state:
        st.session_state.last_result = None

    for example in EXAMPLE_QUESTIONS:
        if st.sidebar.button(example, use_container_width=True):
            st.session_state.question = example

    input_column, settings_column = st.columns([4, 1])
    with input_column:
        question = st.text_area(
            "Question",
            key="question",
            height=112,
            placeholder="Ask a question about the e-commerce database",
        )

    with settings_column:
        max_retries = st.number_input("Max retries", min_value=1, max_value=5, value=3)
        st.caption("The agent retries only when SQL execution fails.")

    if st.button("Ask Database", type="primary"):
        if not question.strip():
            st.warning("Enter a question first.")
            return

        with st.spinner("Generating SQL, executing query, and checking the trace..."):
            try:
                result = ask_backend(question, max_retries)
            except requests.RequestException as error:
                st.error(f"Request failed: {error}")
                return
        st.session_state.last_result = result

    result = st.session_state.last_result
    if not result:
        st.info("Choose an example or write a question, then ask the database.")
        return

    metric_columns = st.columns(4)
    metric_columns[0].metric("Status", "Success" if result.get("success") else "Failed")
    metric_columns[1].metric("Attempts", result.get("attempts_used", 0))
    metric_columns[2].metric("Rows", len(result.get("rows", [])))
    metric_columns[3].metric("Columns", len(result.get("columns", [])))

    answer_tab, sql_tab, result_tab, trace_tab = st.tabs(
        ["Final Answer", "Final SQL", "Query Result", "Agent Trace"]
    )

    with answer_tab:
        st.markdown('<div class="section-label">Answer</div>', unsafe_allow_html=True)
        if result.get("success"):
            st.success("Query completed successfully.")
            show_final_answer(
                result.get("final_answer", ""),
                result.get("columns", []),
                result.get("rows", []),
            )
        else:
            st.error(result.get("final_answer", "The agent could not answer the question."))

    with sql_tab:
        st.markdown('<div class="section-label">Executed SQL</div>', unsafe_allow_html=True)
        final_sql = result.get("final_sql")
        if final_sql:
            st.code(final_sql, language="sql")
        else:
            st.info("No final SQL was produced.")

    with result_tab:
        st.markdown('<div class="section-label">Rows</div>', unsafe_allow_html=True)
        show_result_table(result.get("columns", []), result.get("rows", []))

    with trace_tab:
        st.markdown('<div class="section-label">Trace</div>', unsafe_allow_html=True)
        show_trace(result.get("trace", []))

        with st.expander("Raw API response"):
            st.json(result)


if __name__ == "__main__":
    main()
