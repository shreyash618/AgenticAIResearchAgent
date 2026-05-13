import requests
import json
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")

genai.configure(api_key=api_key)
model = genai.GenerativeModel("models/gemini-2.5-flash")

def llm(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("LLM error:", e)
        return ""

def search_duckduckgo(query):
    url = f"https://api.duckduckgo.com/?q={query}&format=json"
    try:
        data = requests.get(url).json()
    except Exception as e:
        print("DuckDuckGo search error:", e)
        return []

    results = []
    for item in data.get("RelatedTopics", [])[:5]:
        if isinstance(item, dict) and "Text" in item:
            results.append(item["Text"])

    return results


def search_tavily(query):
    if not tavily_api_key:
        return []

    payload = {
        "api_key": tavily_api_key,
        "query": query,
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": False
    }

    try:
        response = requests.post(
            "https://api.tavily.com/search",
            json=payload,
            timeout=20
        )
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print("Tavily search error:", e)
        return []

    results = []
    for item in data.get("results", []):
        content = (item.get("content") or "").strip()
        title = (item.get("title") or "").strip()
        url = (item.get("url") or "").strip()
        if content:
            if title and url:
                results.append(f"{title}: {content} (Source: {url})")
            elif title:
                results.append(f"{title}: {content}")
            else:
                results.append(content)

    return results


def search(query):
    tavily_results = search_tavily(query)
    if tavily_results:
        return tavily_results

    return search_duckduckgo(query)


def generate_answer(question, sources):
    sources_text = "\n".join(sources[:3]) if sources else "No relevant information found."

    prompt = f"""
    You are a helpful assistant.

    Answer the question using only the information provided below.
    If the information is insufficient, clearly say what is missing.

    Question:
    {question}

    Information:
    {sources_text}

    Requirements:
    - Be concise and clear
    - Do not make up facts
    - Use only the provided information
    """

    return llm(prompt)


def evaluate(answer):
    prompt = f"""
    Evaluate the answer based on:

    1. Correctness
    2. Completeness
    3. Clarity

    Return JSON ONLY:
    {{
    "score": number (1-10),
    "missing": "what important info is missing (if any)"
    }}

    Answer:
    {answer}
    """

    result = llm(prompt)

    try:
        parsed = json.loads(result)
        return parsed.get("score", 5), parsed.get("missing", "")
    except:
        return 5, "Failed to parse evaluation"


def refine(question, answer, sources, missing):
    sources_text = "\n".join(sources[:3])
    
    prompt = f"""
    Improve the answer by making it:
    - more complete
    - more accurate
    - better structured

    Question:
    {question}

    Previous Answer:
    {answer}

    Missing Information:
    {missing}

    Information:
    {sources_text}
    """
    return llm(prompt)


def run_agent(question, search_query=None):
    query = search_query or question

    sources = search(query)

    if not sources:
        return {
            "question": question,
            "query_used": query,
            "sources": [],
            "error": "No search results found"
        }

    initial_answer = generate_answer(question, sources)

    score, missing = evaluate(initial_answer)

    final_answer = initial_answer
    iteration = 1

    if score < 7:
        improved = refine(question, initial_answer, sources, missing)
        new_score, new_missing = evaluate(improved)

        if new_score >= score:
            final_answer = improved
            score = new_score
            missing = new_missing
            iteration = 2

    log = {
        "question": question,
        "query_used": query,
        "sources": sources,
        "initial_answer": initial_answer,
        "final_answer": final_answer,
        "score": score,
        "evaluation_reason": missing,
        "iterations": iteration
    }

    print("\n--- AGENT LOG ---")
    print(json.dumps(log, indent=2))

    return log