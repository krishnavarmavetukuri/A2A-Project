# Multi-Agent Badminton Coordinator (2026)

This project demonstrates a **multi-agent system** where multiple AI agents collaborate to organize a badminton game.

The system includes:

- **Elon Agent (Host Agent)** – Coordinates the game
- **Mark Agent** – Provides Mark's availability
- **Jeff Agent** – Provides Jeff's availability
- **Court Booking Tools** – Checks badminton court availability and books courts

The agents communicate using the **A2A (Agent-to-Agent) protocol** and run locally.

---

# Architecture Overview

```
User
 ↓
Elon Agent (Host Coordinator)
 ↓
Mark Agent        Jeff Agent
 ↓                     ↓
Check availability  Check availability
        ↓
Court Availability Tool
        ↓
Court Booking Tool
        ↓
Badminton Game Scheduled
```

---

# Project Setup

## 1 Initialize Project

```bash
uv init .
```

---

## 2 Create Agent Folders

```bash
mkdir mark_agent
mkdir elon_agent
mkdir jeff_agent
```

---

## 3 Install Main Dependencies

```bash
uv add langgraph langchain-google-genai langchain_core python_dotenv a2a-sdk uvicorn
```

---

## 4 Install Server Dependencies

```bash
uv add starlette sse-starlette
```

---

## 5 Install LangChain

```bash
uv add langchain
```

---

## 6 Install CrewAI (Gemini Support)

```bash
uv add "crewai[google-genai]"
```

---

## 7 Install Google ADK

```bash
uv add google-adk python-dotenv
```

---

## 8 Install Async Utilities

```bash
uv add nest_asyncio
```

---

# Environment Setup

Create a `.env` file in the project root.

```
GOOGLE_API_KEY=your_google_api_key_here
```

---

# 🚀 Running the Agents

The system uses **three terminals**.

---

# 🧑 Jeff Agent

### Run Jeff Agent

Run in **Terminal 1**

```bash
uv run jeff_agent/__main__.py
```

### Test Jeff Agent

Run in **Terminal 2**

```bash
curl http://localhost:10004/.well-known/agent-card.json
```

---

# Mark Agent

### Run Mark Agent

Run in **Terminal 2**

```bash
uv run mark_agent/__main__.py
```

### Test Mark Agent

Run in **Terminal 3**

```bash
curl http://localhost:10005/.well-known/agent-card.json
```

---

# Run Elon Host Agent (ADK Web Interface)

Run in **Terminal 3**

```bash
uv run adk web
```

This launches the **Google ADK Web Interface** where you can interact with the host agent.

---

# Example Prompts to Test the System

You can ask the following questions in the ADK interface.

---

## Basic Agent Checks

```
Hi
```

```
Are you connected to any Remote Agents?
```

---

## Availability Queries

```
Is Mark available on 2026-11-11?
```

```
Is Jeff available on 2026-11-11?
```

---

## Court Availability

```
List badminton court availability for 2026-11-11.
```

---

## Court Booking

```
Book a badminton court on "2026-11-11" at 09:00 for Mark and Jeff.
```

---

## Full Multi-Agent Coordination

```
Ask Mark and Jeff if they are available on "2026-11-11" and book a badminton court if both are free.
```

---

## Natural Language Query

```
Book a Badminton Game with Mark and Jeff in the Next Days. 
Are both of them available on 11th November 2026?
```

---

# Key Technologies Used

- **Google ADK**
- **CrewAI**
- **LangChain**
- **LangGraph**
- **A2A SDK**
- **Gemini 2.5 Flash**
- **uv (Python package manager)**

---

# Features

- Multi-agent coordination
- Agent-to-agent communication
- Court booking simulation
- Natural language task planning
- Remote agent discovery

---

# Author
Krishna Varma Vetukuri
