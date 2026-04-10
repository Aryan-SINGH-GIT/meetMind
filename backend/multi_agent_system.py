import os
import json
import argparse
import time
from typing import TypedDict, List, Dict, Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END

# Import prompts and test data
from prompts import (
    SUMMARIZER_PROMPT,
    ACTION_EXTRACTOR_PROMPT,
    PRIORITY_RANKER_PROMPT,
    REPORT_WRITER_PROMPT,
)
from sample_transcripts import TRANSCRIPTS

# Load environment variables (e.g., GROQ_API_KEY)
load_dotenv()

# =====================================================================
# 1. Define the State Schema
# =====================================================================
class GraphState(TypedDict):
     transcript: str
     summary: str
     tasks: List[Dict[str, Any]]
     ranked_tasks: List[Dict[str, Any]]
     final_report: str

# =====================================================================
# 2. Setup Groq LLM
# =====================================================================
# Ensure GROQ_API_KEY is set in your environment or .env file
try:
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,      # Zero temperature for deterministic factual extraction
        max_tokens=2048,
        max_retries=2
    )
except Exception as e:
    print(f"Error initializing ChatGroq: {e}")
    print("Please ensure your GROQ_API_KEY is set correctly.")
    exit(1)

# Helper function to parse JSON output from models that might add markdown fences
def _parse_json_array(text: str) -> List[Dict[str, Any]]:
    cleaned = text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON. Raw output:\n{text}")
        raise e

# =====================================================================
# 3. Define the Agent Nodes
# =====================================================================

def summarizer_node(state: GraphState) -> GraphState:
    print("\n==================================")
    print("[Agent 1: Summarizer] Running...")
    transcript = state["transcript"]
    print(f"--> INPUT Transcript:\n{transcript}\n")
    
    messages = [
        SystemMessage(content=SUMMARIZER_PROMPT),
        HumanMessage(content=f"Transcript:\n\n{transcript}")
    ]
    
    response = llm.invoke(messages)
    print(f"<-- OUTPUT Summary:\n{response.content}\n==================================\n")
    return {"summary": response.content}

def action_extractor_node(state: GraphState) -> GraphState:
    print("\n==================================")
    print("[Agent 2: Action Extractor] Running...")
    summary = state["summary"]
    transcript = state["transcript"]
    print(f"--> INPUT Summary:\n{summary}\n")
    
    messages = [
        SystemMessage(content=ACTION_EXTRACTOR_PROMPT),
        HumanMessage(content=f"Meeting Summary:\n{summary}\n\nOriginal Transcript:\n{transcript}")
    ]
    
    response = llm.invoke(messages)
    print(f"<-- OUTPUT Extracted Tasks:\n{response.content}\n==================================\n")
    tasks = _parse_json_array(response.content)
    return {"tasks": tasks}

def priority_ranker_node(state: GraphState) -> GraphState:
    print("\n==================================")
    print("[Agent 3: Priority Ranker] Running...")
    tasks = state["tasks"]
    print(f"--> INPUT Extracted Tasks:\n{json.dumps(tasks, indent=2)}\n")
    
    # If no tasks were extracted, pass an empty list
    if not tasks:
        print("<-- OUTPUT Ranked Tasks: []\n==================================\n")
        return {"ranked_tasks": []}
    
    messages = [
        SystemMessage(content=PRIORITY_RANKER_PROMPT),
        HumanMessage(content=f"Extracted Tasks (JSON):\n{json.dumps(tasks, indent=2)}")
    ]
    
    response = llm.invoke(messages)
    print(f"<-- OUTPUT Ranked JSON:\n{response.content}\n==================================\n")
    ranked_tasks = _parse_json_array(response.content)
    return {"ranked_tasks": ranked_tasks}

def report_writer_node(state: GraphState) -> GraphState:
    print("\n==================================")
    print("[Agent 4: Report Writer] Running...")
    summary = state["summary"]
    ranked_tasks = state["ranked_tasks"]
    print(f"--> INPUT Ranked Tasks:\n{json.dumps(ranked_tasks, indent=2)}\n")
    
    messages = [
        SystemMessage(content=REPORT_WRITER_PROMPT),
        HumanMessage(content=f"Meeting Summary:\n{summary}\n\nPrioritized Task List (JSON):\n{json.dumps(ranked_tasks, indent=2)}")
    ]
    
    response = llm.invoke(messages)
    print(f"<-- OUTPUT Final Report:\n{response.content}\n==================================\n")
    return {"final_report": response.content}

# =====================================================================
# 4. Build and Compile the LangGraph
# =====================================================================
def build_meetmind_pipeline():
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("summarizer", summarizer_node)
    workflow.add_node("action_extractor", action_extractor_node)
    workflow.add_node("priority_ranker", priority_ranker_node)
    workflow.add_node("report_writer", report_writer_node)
    
    # Define sequential edges
    workflow.add_edge(START, "summarizer")
    workflow.add_edge("summarizer", "action_extractor")
    workflow.add_edge("action_extractor", "priority_ranker")
    workflow.add_edge("priority_ranker", "report_writer")
    workflow.add_edge("report_writer", END)
    
    return workflow.compile()

# =====================================================================
# 5. CLI Interface
# =====================================================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MeetMind Phase 0 Multi-Agent Pipeline")
    parser.add_argument(
        "--transcript", 
        type=str, 
        choices=["startup", "client", "student"], 
        default="startup",
        help="Which built-in sample transcript to run?"
    )
    parser.add_argument(
        "--custom-text",
        type=str,
        help="Pass raw text transcript directly (overrides --transcript)"
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a text file containing the transcript (overrides --transcript and --custom-text)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="action_report.md",
        help="Output markdown file name (default: action_report.md)"
    )
    
    args = parser.parse_args()
    
    # Determine input transcript
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                transcript_text = f.read()
        except Exception as e:
            print(f"Error reading file {args.file}: {e}")
            exit(1)
    elif args.custom_text:
        transcript_text = args.custom_text
    else:
        transcript_text = TRANSCRIPTS[args.transcript]

    print("==================================================")
    print("🚀 Starting MeetMind Multi-Agent Pipeline")
    print("==================================================")
    
    # Initialize pipeline
    app = build_meetmind_pipeline()
    
    start_time = time.time()
    
    # Run the graph
    try:
        # We start the pipeline by passing in the transcript to the initial state
        initial_state = {"transcript": transcript_text}
        result = app.invoke(initial_state)
        
        end_time = time.time()
        
        print("\n==================================================")
        print("✅ Pipeline Completed Successfully!")
        print(f"⏱️ Time taken: {end_time - start_time:.2f} seconds")
        print("==================================================\n")
        
        # Save output
        output_file = args.output
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(result["final_report"])
        
        print(f"💾 Report saved to: {output_file}")
        print("\n--- Final Report Preview ---\n")
        print(result["final_report"])
        
    except Exception as e:
        print(f"\n❌ Pipeline failed: {e}")
