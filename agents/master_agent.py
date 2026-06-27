from typing import TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from monitoring.beacon import Beacon
from guardrails.guardrails import Guardrails
from evals.evaluator import Evaluator
from mcp_servers.wiki_mcp_server import WikiMCPServer
from mcp_servers.finance_mcp_server import FinanceMCPServer
from mcp_servers.news_mcp_server import NewsMCPServer

import uuid

# ── Shared State ─────────────────────────────────────
class AgentState(TypedDict):
    session_id      : str
    query           : str
    ticker          : str
    company_name    : str
    wiki_data       : dict
    finance_data    : dict
    news_data       : dict
    final_answer    : str
    confidence      : dict
    guardrail_check : dict
    sources         : list
    error           : str

# ── LLM (Free Local Ollama) ──────────────────────────
llm = ChatOllama(model="llama3.2", temperature=0)

# ── Services ─────────────────────────────────────────
guardrails   = Guardrails()
evaluator    = Evaluator()
wiki_mcp     = WikiMCPServer()
finance_mcp  = FinanceMCPServer()
news_mcp     = NewsMCPServer()

# ════════════════════════════════════════════════════
# NODES
# ════════════════════════════════════════════════════

# Node 1 — Guardrails Input Check
def guardrail_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("MASTER", "GUARDRAIL_CHECK", f"Checking query: {state['query']}")

    result = guardrails.check_input(state["query"])
    state["guardrail_check"] = result

    if not result["allowed"]:
        beacon.log("MASTER", "GUARDRAIL_BLOCKED", result["reason"], "FAILED")
        state["final_answer"] = f"Query blocked: {result['reason']}"
        state["error"] = "BLOCKED"

    return state


# Node 2 — Extract ticker and company name from query
# Node 2 — Extract ticker and company name from query
def extract_ticker_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("MASTER", "EXTRACT_TICKER", f"Extracting ticker from: {state['query']}")

    # Common stock lookup dictionary
    STOCK_LOOKUP = {
        "reliance"   : ("RELIANCE.NS", "Reliance Industries"),
        "tcs"        : ("TCS.NS",      "Tata Consultancy Services"),
        "infosys"    : ("INFY",        "Infosys"),
        "infy"       : ("INFY",        "Infosys"),
        "hdfc"       : ("HDFCBANK.NS", "HDFC Bank"),
        "wipro"      : ("WIPRO.NS",    "Wipro"),
        "apple"      : ("AAPL",        "Apple Inc"),
        "microsoft"  : ("MSFT",        "Microsoft"),
        "google"     : ("GOOGL",       "Alphabet Google"),
        "amazon"     : ("AMZN",        "Amazon"),
        "tesla"      : ("TSLA",        "Tesla"),
        "nvidia"     : ("NVDA",        "NVIDIA"),
        "tatamotors" : ("TATAMOTORS.NS","Tata Motors"),
        "tata motors": ("TATAMOTORS.NS","Tata Motors"),
        "bajaj"      : ("BAJFINANCE.NS","Bajaj Finance"),
        "adani"      : ("ADANIENT.NS", "Adani Enterprises"),
        "sbi"        : ("SBIN.NS",     "State Bank of India"),
        "icici"      : ("ICICIBANK.NS","ICICI Bank"),
        "zomato"     : ("ZOMATO.NS",   "Zomato"),
        "paytm"      : ("PAYTM.NS",    "Paytm"),
    }

    query_lower = state["query"].lower()
    ticker      = "RELIANCE.NS"
    company     = "Reliance Industries"

    for keyword, (t, c) in STOCK_LOOKUP.items():
        if keyword in query_lower:
            ticker  = t
            company = c
            break

    state["ticker"]       = ticker
    state["company_name"] = company
    beacon.log("MASTER", "TICKER_EXTRACTED", f"Ticker: {ticker} | Company: {company}")

    return state

# Node 3 — Wikipedia Agent
def wiki_agent_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("WIKI_AGENT", "FETCH_START", f"Fetching Wikipedia data for {state['company_name']}")

    data = wiki_mcp.get_summary(state["company_name"].replace(" ", "_"))

    if data["status"] == "failed":
        data = wiki_mcp.search(state["company_name"])

    state["wiki_data"] = data
    beacon.log("WIKI_AGENT", "FETCH_DONE", f"Status: {data['status']}")

    return state


# Node 4 — Finance Agent
def finance_agent_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("FINANCE_AGENT", "FETCH_START", f"Fetching Yahoo Finance data for {state['ticker']}")

    info = finance_mcp.get_stock_info(state["ticker"])
    news = finance_mcp.get_recent_news(state["ticker"])

    state["finance_data"] = {
        "info" : info,
        "news" : news
    }
    beacon.log("FINANCE_AGENT", "FETCH_DONE", f"Price: {info.get('current_price', 'N/A')}")

    return state


# Node 5 — News Agent
def news_agent_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("NEWS_AGENT", "FETCH_START", f"Fetching news for {state['company_name']}")

    data = news_mcp.search_news(state["company_name"])
    state["news_data"] = data
    beacon.log("NEWS_AGENT", "FETCH_DONE", f"Articles fetched: {len(data.get('articles', []))}")

    return state


# Node 6 — Aggregation + Final Answer
def aggregation_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("MASTER", "AGGREGATION_START", "Aggregating all sources")

    # Build context from all 3 sources
    wiki_summary    = state["wiki_data"].get("summary", "No Wikipedia data")[:500]
    finance_info    = state["finance_data"].get("info", {})
    news_articles   = state["news_data"].get("articles", [])
    news_headlines  = "\n".join([f"- {a['title']}" for a in news_articles[:3]])

    context = f"""
    COMPANY     : {state['company_name']}
    TICKER      : {state['ticker']}

    --- WIKIPEDIA ---
    {wiki_summary}

    --- FINANCIAL DATA (Yahoo Finance) ---
    Current Price   : {finance_info.get('current_price', 'N/A')}
    Market Cap      : {finance_info.get('market_cap', 'N/A')}
    PE Ratio        : {finance_info.get('pe_ratio', 'N/A')}
    52W High        : {finance_info.get('52w_high', 'N/A')}
    52W Low         : {finance_info.get('52w_low', 'N/A')}
    Recommendation  : {finance_info.get('recommendation', 'N/A')}
    Sector          : {finance_info.get('sector', 'N/A')}

    --- LATEST NEWS ---
    {news_headlines}
    """

    # Ask LLM to synthesize final answer
    response = llm.invoke([
        SystemMessage(content="""
            You are a senior stock market analyst.
            Using the provided data from Wikipedia, Yahoo Finance, and News,
            answer the user's question clearly and professionally.
            Structure your answer as:
            1. Company Overview
            2. Current Financial Position
            3. Recent News & Sentiment
            4. Outlook & Recommendation
            Be concise but complete.
        """),
        HumanMessage(content=f"""
            User Question: {state['query']}

            Data Available:
            {context}

            Provide a comprehensive answer.
        """)
    ])

    state["final_answer"] = response.content

    # Track sources
    state["sources"] = [
        state["wiki_data"],
        state["finance_data"].get("info", {}),
        state["news_data"]
    ]

    beacon.log("MASTER", "AGGREGATION_DONE", "Final answer generated")
    return state


# Node 7 — Evals
def eval_node(state: AgentState) -> AgentState:
    beacon = Beacon(state["session_id"])
    beacon.log("MASTER", "EVAL_START", "Scoring answer quality")

    scores = evaluator.evaluate(
        query    = state["query"],
        response = state["final_answer"],
        sources  = state["sources"]
    )

    state["confidence"] = scores
    beacon.log("MASTER", "EVAL_DONE", f"Confidence: {scores['confidence_pct']} | Quality: {scores['quality']}")

    return state


# ════════════════════════════════════════════════════
# CONDITIONAL EDGE — Skip if blocked
# ════════════════════════════════════════════════════

def should_continue(state: AgentState) -> str:
    if state.get("error") == "BLOCKED":
        return "blocked"
    return "continue"


# ════════════════════════════════════════════════════
# BUILD THE GRAPH
# ════════════════════════════════════════════════════

def build_agent():
    graph = StateGraph(AgentState)

    # Add all nodes
    graph.add_node("guardrail",    guardrail_node)
    graph.add_node("extract",      extract_ticker_node)
    graph.add_node("wiki_agent",   wiki_agent_node)
    graph.add_node("finance_agent",finance_agent_node)
    graph.add_node("news_agent",   news_agent_node)
    graph.add_node("aggregate",    aggregation_node)
    graph.add_node("evaluate",     eval_node)

    # Entry point
    graph.set_entry_point("guardrail")

    # Conditional edge after guardrail
    graph.add_conditional_edges(
        "guardrail",
        should_continue,
        {
            "continue" : "extract",
            "blocked"  : END
        }
    )

    # Main flow
    graph.add_edge("extract",       "wiki_agent")
    graph.add_edge("wiki_agent",    "finance_agent")
    graph.add_edge("finance_agent", "news_agent")
    graph.add_edge("news_agent",    "aggregate")
    graph.add_edge("aggregate",     "evaluate")
    graph.add_edge("evaluate",      END)

    return graph.compile()


# ════════════════════════════════════════════════════
# RUN THE AGENT
# ════════════════════════════════════════════════════

def run_agent(query: str) -> dict:
    agent      = build_agent()
    session_id = str(uuid.uuid4())[:8]

    initial_state = {
        "session_id"      : session_id,
        "query"           : query,
        "ticker"          : "",
        "company_name"    : "",
        "wiki_data"       : {},
        "finance_data"    : {},
        "news_data"       : {},
        "final_answer"    : "",
        "confidence"      : {},
        "guardrail_check" : {},
        "sources"         : [],
        "error"           : ""
    }

    print(f"\n{'='*50}")
    print(f"SESSION: {session_id}")
    print(f"QUERY  : {query}")
    print(f"{'='*50}\n")

    result = agent.invoke(initial_state)

    print(f"\n{'='*50}")
    print(f"ANSWER :\n{result['final_answer'].encode('ascii', 'ignore').decode('ascii')}")
    print(f"\nCONFIDENCE : {result['confidence'].get('confidence_pct', 'N/A')}")
    print(f"QUALITY    : {result['confidence'].get('quality', 'N/A')}")
    print(f"{'='*50}\n")

    return result