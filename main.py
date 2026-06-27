from fastapi import FastAPI
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from agents.master_agent import run_agent

app = FastAPI(
    title       = "Stock Market Intelligence Agent",
    description = "Multi-Agent AI system for stock research",
    version     = "1.0"
)

class QueryRequest(BaseModel):
    query: str

@app.get("/")
def root():
    return {"message": "Stock Agent API is running"}

@app.post("/research")
def research(request: QueryRequest):
    result = run_agent(request.query)
    return {
        "query"      : request.query,
        "answer"     : result["final_answer"],
        "confidence" : result["confidence"],
        "ticker"     : result["ticker"],
        "company"    : result["company_name"]
    }

@app.get("/health")
def health():
    return {"status": "healthy"}