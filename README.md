# MeetMind 🚀

MeetMind is an intelligent multi-agent meeting assistant that automatically processes meeting transcripts, extracts key tasks, ranks them by priority, and presents them in a beautiful mobile interface.

## 🌟 Architecture Overview

This repository is a monorepo containing two main components:

1. **`backend/` - Python Multi-Agent Pipeline (LangGraph + Groq)**
   A robust backend that transforms raw meeting transcripts into structured action reports. It uses a 4-Agent Sequential Pipeline to prevent hallucinations and strictly adhere to task extraction rules.
   
2. **`meetmind-mobile/` - React Native Mobile Application (Expo)**
   A cross-platform mobile frontend that interfaces with the parsed action reports, providing users with a summary of the meeting and prioritized action items.

```mermaid
graph TD
    START((Raw Transcript)) --> Summarizer[Summarizer Agent]
    Summarizer --> Extractor[Task Extractor Agent]
    Extractor --> Ranker[Priority Ranker Agent]
    Ranker --> Writer[Report Writer Agent]
    Writer --> MobileApp((Mobile App UI))
```

## 🛠️ Tech Stack

- **Backend:** Python, LangChain, LangGraph, Groq (LLaMA 3.3 70B)
- **Frontend:** React Native, Expo, StyleSheet
- **Version Control:** Git

---

## 🚀 Getting Started

### 1. Backend Setup

The backend serves as the brain for processing transcripts.

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Add your free Groq API key:
   ```
   GROQ_API_KEY=gsk_your_api_key_here
   ```

**Running the Backend Engine:**
```bash
python main.py
# Or to test the agent pipeline specifically:
python multi_agent_system.py --transcript startup
```

### 2. Mobile App Setup

The mobile app displays the processed action reports.

1. Navigate to the mobile app directory:
   ```bash
   cd meetmind-mobile
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Expo development server:
   ```bash
   npx expo start
   ```

---

## 💻 Features
- **Multi-Agent Orchestration:** Specialized AI agents handle summarization, task extraction, ranking, and report generation in a sequence.
- **Accurate Outputs:** Explicit instructions prevent the AI from generating redundant or hallucinated data.
- **Beautiful UI:** Polished mobile application crafted to present complex meeting discussions in clear, actionable tasks.

## 🔑 License
MIT License
