from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_agent
from typing import Optional
import json

app = FastAPI()

logs = []

class QueryRequest(BaseModel):
    question: str
    search_query: Optional[str] = None

@app.post("/ask")
def ask(req: QueryRequest):
    result = run_agent(req.question, req.search_query)
    logs.append(result)

    return {
        "answer": result["final_answer"],
        "score": result["score"]
    }

@app.get("/examples")
def run_examples():
    with open("questions.json") as f:
        questions = json.load(f)

    results = []

    for q in questions:
        result = run_agent(q["question"])
        results.append(result)

    return results

@app.get("/logs")
def get_logs():
    return logs