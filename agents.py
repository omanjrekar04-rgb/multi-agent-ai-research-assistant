import os
from typing import TypedDict, Optional
from dotenv import load_dotenv
import chromadb
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key or groq_api_key == "tuzi_groq_api_key_ithe_tak":
    raise ValueError("GROQ_API_KEY .env file madhe set kelela nahiye!")

# Groq LLM Setup
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    api_key=groq_api_key,
    temperature=0.3,
)
# ChromaDB setup
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="research_docs")


class ResearchState(TypedDict):
    topic: str
    research_notes: str
    draft: str
    human_feedback: Optional[str]
    status: str


def researcher_node(state: ResearchState):
    topic = state["topic"]
    results = collection.query(query_texts=[topic], n_results=2)
    docs_list = results.get("documents") or []
    if docs_list and docs_list[0]:
        notes = "\n".join(docs_list[0])
    else:
        notes = "No matching notes found in ChromaDB. Use general technical knowledge."
    return {"research_notes": notes, "status": "researched"}


def writer_node(state: ResearchState):
    topic = state["topic"]
    notes = state["research_notes"]
    feedback = state.get("human_feedback") or ""

    prompt = f"""
Topic: {topic}
Research Notes: {notes}
Human Feedback (if any): {feedback}

Write a clear, concise research summary based on the notes.
If human feedback is provided, apply the requested changes carefully.
"""
    response = llm.invoke(prompt)
    return {"draft": response.content, "status": "awaiting_approval"}


def finalizer_node(state: ResearchState):
    return {"status": "approved"}


workflow = StateGraph(ResearchState)
workflow.add_node("researcher", researcher_node)
workflow.add_node("writer", writer_node)
workflow.add_node("finalizer", finalizer_node)

workflow.set_entry_point("researcher")
workflow.add_edge("researcher", "writer")
workflow.add_edge("writer", "finalizer")
workflow.add_edge("finalizer", END)

memory = MemorySaver()
graph = workflow.compile(checkpointer=memory, interrupt_before=["finalizer"])