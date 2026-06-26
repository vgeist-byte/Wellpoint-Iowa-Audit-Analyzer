import json
import os

import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Shareable Excel Analysis", layout="wide")
st.title("Shareable Excel Analysis with Claude")
st.write(
    "Upload an Excel workbook or CSV and receive an AI-assisted analysis that can be shared through a hosted web app."
)


def get_api_key() -> str:
    try:
        return st.secrets["ANTHROPIC_API_KEY"]
    except Exception:
        return os.getenv("ANTHROPIC_API_KEY", "")


with st.sidebar:
    st.header("Configuration")
    api_key = get_api_key()
    if api_key:
        st.success("Claude API key detected from deployment secrets.")
    else:
        api_key = st.text_input(
            "Anthropic API key",
            type="password",
            help="Optional. For public deployment, store this in your hosting platform's secrets instead of typing it here.",
        )
    st.caption("For a public deployment, keep the key in secrets and do not hardcode it into the app.")

uploaded_file = st.file_uploader(
    "Choose an Excel or CSV file",
    type=["xlsx", "xlsm", "csv", "xls"],
)


def build_local_summary(df: pd.DataFrame, filename: str) -> str:
    cols = list(df.columns)
    numeric_cols = [c for c in cols if pd.api.types.is_numeric_dtype(df[c])]
    text_cols = [c for c in cols if pd.api.types.is_object_dtype(df[c])]

    summary = [
        f"File: {filename}",
        f"Rows: {len(df):,}",
        f"Columns: {len(df.columns)}",
        f"Column names: {', '.join(cols)}",
        f"Numeric columns: {', '.join(numeric_cols) if numeric_cols else 'None'}",
        f"Text columns: {', '.join(text_cols) if text_cols else 'None'}",
    ]

    if numeric_cols:
        stats_lines = []
        for col in numeric_cols[:5]:
            s = df[col].dropna()
            if not s.empty:
                stats_lines.append(
                    f"- {col}: min={s.min():,.2f}, max={s.max():,.2f}, mean={s.mean():,.2f}"
                )
        if stats_lines:
            summary.append("Numeric highlights:")
            summary.extend(stats_lines)

    if not df.empty:
        sample = df.head(5).to_string(index=False)
        summary.append("Sample rows:")
        summary.append(sample)

    return "\n".join(summary)


def analyze_with_claude(df: pd.DataFrame, filename: str, api_key_value: str) -> str:
    summary = build_local_summary(df, filename)
    if not api_key_value:
        return summary

    prompt = f"""
You are a careful analyst reviewing a spreadsheet named {filename}. Please provide:
1. A short description of the workbook's purpose.
2. Key findings, trends, or anomalies.
3. A concise list of recommended next steps.

Spreadsheet summary:
{summary}
"""

    payload = {
        "model": "claude-3-5-sonnet-latest",
        "max_tokens": 700,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key_value,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            data=json.dumps(payload),
            timeout=90,
        )
        response.raise_for_status()
        data = response.json()
        return data["content"][0]["text"]
    except Exception as exc:
        return f"Claude request failed: {exc}\n\nFallback local analysis:\n{summary}"


if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
    except Exception as exc:
        st.error(f"Unable to read the file: {exc}")
    else:
        st.subheader("Preview")
        st.dataframe(df.head(50), use_container_width=True)
        st.caption(f"{len(df):,} rows × {len(df.columns)} columns")

        if st.button("Analyze"):
            with st.spinner("Analyzing your spreadsheet..."):
                analysis_text = analyze_with_claude(df, uploaded_file.name, api_key)
            st.subheader("Analysis")
            st.text_area("Result", analysis_text, height=320)
else:
    st.info("Upload a file to begin.")
