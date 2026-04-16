"""
LangGraph Agent for HCP CRM.

Implements a ReAct (Reasoning + Acting) agent using LangGraph's StateGraph.
The agent uses Groq LLM and has access to 5 CRM tools for managing HCP interactions.
"""

from typing import Annotated, TypedDict, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.config import get_settings
from app.agent.tools.crm_tools import ALL_TOOLS

settings = get_settings()


# ───── Agent State ─────

class AgentState(TypedDict):
    """State for the LangGraph agent. Messages accumulate through the conversation."""
    messages: Annotated[Sequence[BaseMessage], add_messages]


# ───── System Prompt ─────

SYSTEM_PROMPT = """You are a pharmaceutical CRM assistant. Help reps manage HCP interactions.
Tools: 
- log_interaction: Record new meetings. Extract HCP, date, topics, sentiment.
- edit_interaction: Update existing records.
- search_hcp: Find doctors by name/specialty.
- delete_interaction: Permanently remove a record.
- suggest_follow_ups: Suggested action items.
Instructions: Extract details accurately, confirm actions, and stay professional. Accurate tool choice is critical."""


# ───── Build the LangGraph Agent ─────

def create_agent():
    """Create and compile the LangGraph agent with ReAct pattern."""

    # Initialize Groq LLM (gemma2-9b-it as required by task spec)
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.LLM_MODEL,
        temperature=0.3,
        max_tokens=4096,
    )

    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    # Define the agent node (the LLM decision maker)
    def agent_node(state: AgentState):
        """The agent node invokes the LLM with the current message history."""
        messages = state["messages"]

        # Ensure system prompt is first
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    # Build the StateGraph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    # Add edges (ReAct loop)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")

    # Compile the graph
    compiled = graph.compile()
    return compiled


# Singleton agent instance
_agent = None


def get_agent():
    """Get or create the singleton agent instance."""
    global _agent
    if _agent is None:
        _agent = create_agent()
    return _agent
