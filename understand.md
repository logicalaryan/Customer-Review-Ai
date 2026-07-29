# 🧠 How This Project Works — A Beginner's Guide

> You're new here. That's completely fine. This file explains everything from scratch —  
> no jargon, no shortcuts. Read it top to bottom and you'll understand the whole project.

---

## 🎯 The Big Picture (What Are We Building?)

Imagine you run an app and you get **10,000 customer reviews** every day. You can't read them all. 
So you build a **robot assistant** that:

1. Reads each review
2. Decides: Is the customer **happy, angry, or neutral**?
3. Figures out: **What is the problem about?** (payment, login, crash, etc.)
4. Decides: **How urgent is it?** (fix now or fix later?)
5. Writes a **summary** for your team in plain English

That robot assistant is this project. 🤖

---

## 🏗️ What Does "Executing the Project" Mean?

When we say "execute the project spec", we mean:  
> **Write all the code files described in the spec, so the system actually runs.**

Think of the `project_spec.md` as a **blueprint for a house**.  
"Executing" it means **actually building the house** — brick by brick.

Here are the bricks (steps):

```
Step 1: Setup          ✅ Already done  (folders + libraries installed)
Step 2: Get Data       🔲 Load customer reviews from a file
Step 3: Build Agents   🔲 Write the AI brains (4 agents)
Step 4: Build the API  🔲 Create the web server (the "door" to reach the AI)
Step 5: Test           🔲 Make sure nothing is broken
Step 6: Deploy         🔲 Put it on the internet (Docker)
Step 7: Monitor        🔲 Add logging so we can debug later
```

---

## 🧩 Understanding the Pieces (The Lego Blocks)

### 🐍 Python
The **programming language** we use. Think of it as the spoken language of our project.  
All our code files end in `.py` and are written in Python.

---

### 📦 Libraries (Pre-built Tools)
Instead of building everything from scratch, we borrow tools:

| Library | What it does | Real-world analogy |
|---------|-------------|---------------------|
| `fastapi` | Creates our web server (the API) | A restaurant counter that takes orders |
| `uvicorn` | Runs the web server | The engine that powers the restaurant |
| `openai` | Talks to the OpenAI AI brain | A phone line to call a genius |
| `python-dotenv` | Reads our secret API key safely | A locked safe for passwords |

These were installed when we ran `pip install -r requirements.txt`.

---

### 🤖 The 4 AI Agents (The Brain Workers)

Each agent is a **Python function** that sends your review to OpenAI (ChatGPT's engine) with a specific question:

```
                    ┌─────────────────────────────┐
                    │   "The app crashed!"         │  ← Customer Review
                    └──────────────┬──────────────┘
                                   │
               ┌───────────────────┼───────────────────┐
               ▼                   ▼                   ▼
    ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
    │ Sentiment Agent  │ │   Topic Agent    │ │  Urgency Agent   │
    │                  │ │                  │ │                  │
    │ "How does the    │ │ "What is this    │ │ "How fast must   │
    │  customer feel?" │ │  problem about?" │ │  we fix this?"   │
    │                  │ │                  │ │                  │
    │  → NEGATIVE      │ │  → PAYMENT/      │ │  → HIGH          │
    │                  │ │    CHECKOUT      │ │                  │
    └────────┬─────────┘ └────────┬─────────┘ └────────┬─────────┘
             │                    │                     │
             └────────────────────┼─────────────────────┘
                                  ▼
                     ┌────────────────────────┐
                     │    Insight Generator   │
                     │    (The Boss Agent)    │
                     │                        │
                     │  Takes all 3 results   │
                     │  and writes a summary: │
                     │                        │
                     │ "Critical: User crash  │
                     │  during checkout.      │
                     │  Fix immediately!"     │
                     └────────────────────────┘
```

Each agent lives in its own file inside the `agents/` folder:
- `agents/sentiment_agent.py` → reads mood
- `agents/topic_agent.py`    → finds the problem topic
- `agents/urgency_agent.py`  → rates the urgency
- `agents/insight_agent.py`  → writes the final summary

---

### 🌐 FastAPI — The Web Server (The "Door")

The AI agents are just Python functions sitting on your computer.  
**FastAPI** turns them into a web service — meaning anyone can send a review over the internet and get back an analysis.

It creates two **endpoints** (like two different doors you can knock on):

```
📬 Door 1:  POST /analyze-feedback
            → You send:  { "review": "The app crashed!" }
            → You get:   { "sentiment": "Negative",
                           "topic": "Payment/Checkout",
                           "urgency": "High",
                           "insight": "Critical: app crash during checkout..." }

📋 Door 2:  GET /top-issues
            → You send:  nothing (just knock)
            → You get:   A list of the most critical issues found so far
```

This API lives in:
- `api/endpoints.py` → the two route functions
- `main.py`          → the master file that starts everything

---

### 🗂️ The Folder Structure (The Map of the House)

```
customer-feedback/
│
├── agents/                  ← The AI workers
│   ├── sentiment_agent.py   ← Reads mood (Positive/Negative/Neutral)
│   ├── topic_agent.py       ← Finds the problem topic
│   ├── urgency_agent.py     ← Rates urgency (Low/Medium/High)
│   └── insight_agent.py     ← Writes the final summary
│
├── api/                     ← The web server routes
│   └── endpoints.py         ← /analyze-feedback and /top-issues
│
├── data/                    ← Where reviews are stored
│   ├── sample_reviews.csv   ← Fake reviews for testing
│   └── loader.py            ← Code that reads/cleans the CSV file
│
├── tests/                   ← Automated tests
│   ├── test_agents.py       ← Tests each AI agent
│   └── test_api.py          ← Tests the web server endpoints
│
├── main.py                  ← 🚀 The main file — runs everything
├── requirements.txt         ← List of libraries to install
├── Dockerfile               ← Recipe to package the app for the internet
├── .env                     ← 🔐 Your secret API key (never share this)
└── .env.example             ← A safe template showing what .env needs
```

---

## 🔄 How a Review Flows Through the System (Step by Step)

Let's trace **one review** from start to finish:

```
1. A customer writes:
   "I cannot log in! Your app is broken and I lost my data!"

2. They (or you) send it to our API:
   POST http://localhost:8000/analyze-feedback
   Body: { "review": "I cannot log in!..." }

3. FastAPI receives it in main.py → routes it to api/endpoints.py

4. endpoints.py sends the review to ALL THREE agents at the same time:
   ┌─────────────────────────────────────────────────────┐
   │  sentiment_agent.py  →  asks OpenAI → gets "Negative"│
   │  topic_agent.py      →  asks OpenAI → gets "Login/Auth"│
   │  urgency_agent.py    →  asks OpenAI → gets "High"    │
   └─────────────────────────────────────────────────────┘

5. insight_agent.py gets all 3 results and asks OpenAI to write:
   "High-urgency login failure. User reports data loss. Immediate fix required."

6. The API sends back the full result as JSON:
   {
     "sentiment": "Negative",
     "topic":     "Login/Auth",
     "urgency":   "High",
     "insight":   "High-urgency login failure. User reports data loss..."
   }

7. This result is also saved in memory so /top-issues can show it later.
```

---

## 🔐 The Secret Key (.env file)

OpenAI is a paid service. To use it, you need an **API Key** — like a password that proves you have an account.

We store it in a file called `.env`:
```
OPENAI_API_KEY=sk-abc123yourkeyhere
```

The `python-dotenv` library reads this file and makes the key available to our code **without us hard-coding it** (which would be a security risk if we push to GitHub).

> ⚠️ The `.env` file must NEVER be uploaded to GitHub. That's why we add it to `.gitignore`.

---

## 🧪 How We Know It Works (Testing)

Before trusting this system with real users, we write **automated tests** — small programs that:
- Feed a fake "angry" review → check that the agent says "Negative"
- Send a blank review to the API → check that it returns an error (not a crash)
- Ask for top-issues → check that we get a valid list back

Run all tests with one command:
```powershell
.\venv\Scripts\python.exe -m pytest tests/ -v
```

---

## 🚀 How to Run the Project Locally

Once all files are written, here's how you run it:

```powershell
# Step 1: Activate the virtual environment
.\venv\Scripts\activate

# Step 2: Create your .env file and add your OpenAI key
# (copy .env.example → rename to .env → paste your key)

# Step 3: Start the web server
uvicorn main:app --reload

# Step 4: Open your browser and go to:
# http://127.0.0.1:8000/docs
# You'll see a beautiful interactive page to test the API!
```

---

## 🐳 What is Docker? (Bonus: Going Live)

Right now the project only runs on **your computer**.  
**Docker** packages the entire project — code, Python, all libraries — into a neat box called a **container**.  
You can then upload this box to the internet (AWS, Render, etc.) so anyone in the world can use the API.

Think of Docker as a **shipping container** for software. Same app, runs anywhere.

---

## 📝 Summary — What You Now Know

| Concept | What it is |
|---------|-----------|
| Python | The language all code is written in |
| FastAPI | Creates the web server (the API) |
| OpenAI | The AI brain that the agents talk to |
| Agents | 4 specialized functions that analyze reviews |
| `.env` | Where your secret API key lives |
| `venv` | An isolated room for this project's libraries |
| Tests | Automated checks to make sure the code works |
| Docker | A box to package and deploy the app online |
| Endpoint | A "door" in the API you send requests to |
| JSON | The format data is sent/received in (like a labeled box) |

---

> ✅ You now understand how this project is structured, how data flows through it,  
> and what each piece of code does. You're ready to start building!
