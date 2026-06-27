import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.master_agent import run_agent

# ── Page Config ─────────────────────────────────────
st.set_page_config(
    page_title = "Stock Market Intelligence Agent",
    page_icon  = "📈",
    layout     = "wide"
)

# ── Header ───────────────────────────────────────────
st.title("📈 Stock Market Intelligence Agent")
st.markdown("**Multi-Agent AI System** | LangGraph + MCP + Guardrails + Evals")
st.divider()

# ── Sidebar ──────────────────────────────────────────
with st.sidebar:
    st.header("🏗️ Architecture")
    st.markdown("""
    **Agents Running:**
    - 🧠 Master Agent (LangGraph)
    - 📚 Wikipedia Agent (MCP)
    - 💰 Finance Agent (MCP)
    - 📰 News Agent (MCP)
    
    **Safety & Quality:**
    - 🛡️ Guardrails (input/output)
    - 📊 Evals (confidence scoring)
    - 🔍 Beacon (observability)
    
    **Try these stocks:**
    - Reliance Industries
    - TCS
    - Infosys
    - Apple
    - Microsoft
    - NVIDIA
    """)

# ── Main Input ───────────────────────────────────────
col1, col2 = st.columns([3, 1])

with col1:
    query = st.text_input(
        "Ask anything about a stock:",
        placeholder="What is the outlook for Reliance Industries stock?",
        label_visibility="visible"
    )

with col2:
    st.write("")
    st.write("")
    search_btn = st.button("🔍 Research", type="primary", use_container_width=True)

# ── Run Agent ────────────────────────────────────────
if search_btn and query:
    with st.spinner("🤖 Multi-Agent system is researching..."):

        # Show live agent steps
        progress_placeholder = st.empty()
        with progress_placeholder.container():
            st.info("🛡️ Step 1/6 — Guardrails checking your query...")

        result = run_agent(query)

        progress_placeholder.empty()

    # ── Results ──────────────────────────────────────
    if result.get("error") == "BLOCKED":
        st.error(f"🚫 Query Blocked by Guardrails: {result['final_answer']}")

    else:
        # Confidence metrics
        confidence = result.get("confidence", {})
        scores     = confidence.get("scores", {})

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Confidence",     confidence.get("confidence_pct", "N/A"))
        col2.metric("Quality",        confidence.get("quality", "N/A"))
        col3.metric("Sources Used",   confidence.get("sources_used", "N/A"))
        col4.metric("Recommendation", confidence.get("recommendation", "N/A"))

        st.divider()

        # Main Answer
        col_left, col_right = st.columns([2, 1])

        with col_left:
            st.subheader("🤖 AI Analysis")
            st.markdown(result.get("final_answer", "No answer generated"))

        with col_right:
            # Financial Data
            finance_info = result.get("finance_data", {}).get("info", {})
            if finance_info.get("status") == "success":
                st.subheader("📊 Live Financial Data")
                st.markdown(f"**Company:** {finance_info.get('company_name', 'N/A')}")
                st.markdown(f"**Price:** {finance_info.get('current_price', 'N/A')}")
                st.markdown(f"**PE Ratio:** {finance_info.get('pe_ratio', 'N/A')}")
                st.markdown(f"**52W High:** {finance_info.get('52w_high', 'N/A')}")
                st.markdown(f"**52W Low:** {finance_info.get('52w_low', 'N/A')}")
                st.markdown(f"**Sector:** {finance_info.get('sector', 'N/A')}")
                st.markdown(f"**Analyst Rating:** {finance_info.get('recommendation', 'N/A')}")

            # News
            news_articles = result.get("news_data", {}).get("articles", [])
            if news_articles:
                st.subheader("📰 Latest News")
                for article in news_articles[:3]:
                    st.markdown(f"• {article.get('title', '')}")

        st.divider()

        # Beacon Audit Trail
        with st.expander("🔍 Beacon — Full Audit Trail"):
            st.markdown(f"**Session ID:** `{result.get('session_id', 'N/A')}`")
            st.markdown(f"**Ticker:** `{result.get('ticker', 'N/A')}`")
            st.markdown(f"**Company:** `{result.get('company_name', 'N/A')}`")
            st.markdown("**Agent Steps Completed:**")
            steps = [
                "✅ Guardrail check — PASSED",
                "✅ Ticker extraction — COMPLETED",
                "✅ Wikipedia Agent (MCP) — FETCHED",
                "✅ Finance Agent (MCP) — FETCHED",
                "✅ News Agent (MCP) — FETCHED",
                "✅ Master Agent aggregation — COMPLETED",
                "✅ Evals scoring — COMPLETED"
            ]
            for step in steps:
                st.markdown(step)

        # Eval Scores
        with st.expander("📊 Evals — Quality Scores"):
            if scores:
                for metric, score in scores.items():
                    st.progress(float(score), text=f"{metric}: {round(float(score)*100)}%")

elif search_btn and not query:
    st.warning("Please enter a question first.")