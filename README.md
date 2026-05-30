# Multi-Agent Interview Panel Simulator

A lightweight web app that simulates specialized interview agents for interview preparation. Built with Python, Streamlit, and LLMs.

## Overview

This app demonstrates **multi-agent orchestration** with bounded-context agent design. Two interview agents — **Hiring Manager** and **Company Values** — each generate role-specific behavioral questions and evaluate candidate answers based on their unique focus areas.

**Works with:** Ollama (local, free), OpenAI, Groq (free tier) — no API key required for local use.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Streamlit UI (app.py)                        │
│  ┌──────────────┐  ┌─────────────────┐  ┌────────────────────────┐ │
│  │ Sidebar      │  │ Step 1: Question │  │ Step 2: Answer &       │ │
│  │ - Context    │  │ - Generate btn   │  │   Evaluate             │ │
│  │ - Selector   │  │ - Display Q      │  │ - Text area            │ │
│  │ - LLM Config │  └─────────────────┘  │ - Evaluate btn         │ │
│  └──────────────┘                       │ - Results display      │ │
│                                          └────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
         ┌──────────────────┐          ┌────────────────────┐
         │ Hiring Manager   │          │ Company Values     │
         │ Agent            │          │ Agent              │
         ├──────────────────┤          ├────────────────────┤
         │ System Prompt:   │          │ System Prompt:     │
         │ hiring_manager_  │          │ company_values_    │
         │ prompt.txt       │          │ prompt.txt         │
         │                  │          │                    │
         │ Focus:           │          │ Focus:             │
         │ - Ownership      │          │ - Company values   │
         │ - Execution      │          │ - Communication    │
         │ - Prioritization │          │ - Teamwork         │
         │ - Ambiguity      │          │ - Conflict res.    │
         │ - Collaboration  │          │ - Leadership       │
         │ - Delivery       │          │ - Culture          │
         └──────────────────┘          └────────────────────┘
                    │                           │
                    └───────────┬───────────────┘
                                ▼
                    ┌──────────────────────────┐
                    │  LLM Provider of choice  │
                    │  (Ollama / OpenAI / Groq)│
                    │  JSON mode + Pydantic    │
                    └──────────────────────────┘
```

## Why Multi-Agent?

This is a **multi-agent system** because:

1. **Role specialization** — Each agent has a unique system prompt, focus areas, question style, and evaluation criteria
2. **Bounded context** — Agents operate independently within their domain; no agent-to-agent communication
3. **Separation of concerns** — Prompts are isolated per agent, making them easy to edit without affecting others
4. **Structured outputs** — Both agents produce identical JSON schemas (`QuestionOutput`, `EvaluationOutput`), making the UI interchangeable

This is intentionally **not** an autonomous agent system — no memory, no tool use, no agent-to-agent handoffs.

## Quick Start (Ollama — free, fully local)

### 1. Install Ollama

Download from [ollama.com](https://ollama.com/).

### 2. Pull a model

```bash
ollama pull llama3.2:3b
```

### 3. Install dependencies

```bash
cd multi-agent-interview-simulator
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

No API key needed. The app defaults to `http://localhost:11434/v1` with `llama3.2:3b`.

## Alternative Providers

### OpenAI

Set these environment variables or configure in the app sidebar:

```bash
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o-mini"
```

### Groq (free tier, no credit card)

Get a free API key at [console.groq.com](https://console.groq.com/keys).

```bash
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"
export OPENAI_API_KEY="gsk_..."
export OPENAI_MODEL="llama-3.1-8b-instant"
```

## Usage

### Step 1 — Fill Context
Enter the job description, resume, company values, and any interviewer guidance in the sidebar.

### Step 2 — Select Interviewer
Choose **Hiring Manager** or **Company Values** from the dropdown.

### Step 3 — Generate Question
Click **Generate Interview Question**. The agent will produce one behavioral question and explain what it evaluates.

### Step 4 — Answer
Type your response in the **Your Answer** text area.

### Step 5 — Evaluate
Click **Evaluate My Answer** to receive structured feedback: score, strengths, weaknesses, suggestions, and a follow-up question.

## Project Structure

```
├── app.py                      # Streamlit UI
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Abstract base class
│   ├── hiring_manager.py       # Hiring Manager agent
│   └── company_values.py       # Company Values agent
├── prompts/
│   ├── hiring_manager_prompt.txt
│   └── company_values_prompt.txt
├── models/
│   ├── __init__.py
│   └── schemas.py              # Pydantic models
├── utils/
│   ├── __init__.py
│   └── llm.py                  # Provider-agnostic LLM wrapper
├── requirements.txt
└── README.md
```

## Evaluation Scores

| Score        | Meaning                                  |
|-------------|------------------------------------------|
| Strong Pass | Excellent answer, exceeds expectations   |
| Pass        | Good answer, meets the bar               |
| Borderline  | Acceptable but has gaps                  |
| Weak        | Below expectations in several areas      |
| Not Passed  | Does not demonstrate required capability |

## Example Workflow

1. Select **Hiring Manager**
2. Paste a real job description and your resume
3. Click **Generate Interview Question** → *"Tell me about a time you had to deliver a project under tight deadlines."*
4. Type your STAR answer
5. Click **Evaluate My Answer**
6. Review score, strengths, weaknesses, suggestions, and a follow-up question

## Requirements

- Python 3.10+
- `pip install -r requirements.txt`
- One of: Ollama (local), OpenAI API key, or Groq API key
