\# Stock Market Intelligence Agent



A Multi-Agent AI system for real-time stock market research.



\## Architecture

\- \*\*LangGraph\*\* — Multi-step agentic workflow

\- \*\*MCP Servers\*\* — Wikipedia, Yahoo Finance, News

\- \*\*Guardrails\*\* — Input/output safety checks

\- \*\*Evals\*\* — Confidence scoring

\- \*\*Beacon\*\* — Full observability \& audit trail

\- \*\*FastAPI\*\* — REST API backend

\- \*\*Streamlit\*\* — Interactive UI



\## Agents

\- Master Agent (orchestrator)

\- Wikipedia Agent (MCP)

\- Finance Agent (MCP)

\- News Agent (MCP)



\## Setup

1\. Install Ollama from ollama.com

2\. Run: `ollama pull llama3.2`

3\. Install dependencies:

pip install langchain langgraph langchain-ollama fastapi uvicorn streamlit yfinance feedparser beautifulsoup4 requests pandas



4\. Run UI:

streamlit run ui/app.py



\## Sample Queries

\- What is the outlook for Reliance Industries stock?

\- Analyze TCS stock performance

\- What is the current position of Apple stock?

