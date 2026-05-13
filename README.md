# 🧠 Agentic Research Assistant

A simple LLM-based agent that can search for information, generate answers, and iteratively refine them using evaluation.

---

## 📌 Overview

This project is a lightweight “agentic” AI system built in Python.

Instead of generating answers in a single step, it follows a loop:

1. Takes a user question  
2. Retrieves relevant information from the web  
3. Generates an answer using that information  
4. Evaluates the quality of the answer  
5. Refines it if needed  

The goal was to build something simple but structured, focusing on reliability rather than complexity.

---

## ⚙️ How it works

The agent follows this pipeline:

User Question  
   ↓  
Search (Tavily API with DuckDuckGo fallback)  
   ↓  
Answer Generation (Gemini)  
   ↓  
Evaluation (LLM scoring)  
   ↓  
Refinement (if score is low)  

---

## 🛠 Tech Stack

- Python  
- Google Gemini API  
- requests (HTTP calls)  
- Tavily API (primary search)  
- DuckDuckGo API (fallback search)  
- FastAPI (optional API layer)  

---

## 🚀 Features

- Grounded answers using external search results  
- Evaluation step with scoring  
- Iterative refinement  
- Logging of intermediate steps  

---

## 📂 Example Output

{
  "question": "What is RAG in AI?",
  "query_used": "What is RAG in AI?",
  "sources": ["..."],
  "initial_answer": "...",
  "final_answer": "...",
  "score": 8,
  "iterations": 2
}

---

## ▶️ Running the Project

1. Install dependencies:

pip3 install requests google-generativeai fastapi uvicorn python-dotenv


2. Create a .env and add your API keys (recommended)

- In the project root create a file named `.env` and add:

```
GEMINI_API_KEY=your_real_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

- Make sure `.env` is listed in your `.gitignore` so you don't accidentally commit it.

Search behavior:

- If `TAVILY_API_KEY` is present, Tavily is used as the primary retriever.
- If Tavily is unavailable or returns no results, the app automatically falls back to DuckDuckGo.

Notes on obtaining a (free-trial) Gemini API key:

- Google often provides free trial credits for new Cloud accounts. To get an API key:
   1. Sign in to the Google Cloud Console and create/select a project.
 2. Enable the "Generative AI API" (or "Generative Language API").
 3. Go to "APIs & Services" → "Credentials" → "Create credentials" → "API key" and copy the key.

Security tips:

- Restrict your API key in the Cloud Console to the specific APIs and (if possible) to specific IP addresses or referrers.
- Never commit `.env` or API keys to source control. Rotate keys if you suspect a leak.

Loading the key in code (recommended):

- Install `python-dotenv` (included above) and then in `agent.py` load the env and configure the Gemini client:

```python
from dotenv import load_dotenv
import os

load_dotenv()  # reads .env file into environment

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
```

Alternative: export the variable in your shell instead of using `.env`:

```bash
export GEMINI_API_KEY=your_real_api_key_here
```

3. Run the server:

python3 -m uvicorn main:app --reload

Open: http://localhost:8000/docs

---

## 🤝 Why I built this

I wanted to understand how agentic AI systems work beyond simple prompting.  
This project explores how adding retrieval, evaluation, and iteration can make LLM outputs more reliable.
