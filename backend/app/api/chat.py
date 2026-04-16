"""Chat API endpoint for the LangGraph agent."""

import uuid
import json
from typing import Dict, List

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from app.schemas.schemas import ChatRequest, ChatResponse
from app.agent.graph import get_agent, SYSTEM_PROMPT

router = APIRouter(prefix="/api/agent", tags=["AI Agent"])

# In-memory session storage (Cleared on server reload)
chat_sessions: Dict[str, List[dict]] = {}

print("Chat sessions initialized (Empty)")


@router.post("/chat", response_model=ChatResponse)
def chat_with_agent(request: ChatRequest):
    """
    Send a message to the LangGraph AI agent and get a response.

    The agent can:
    - Log new interactions (extracting entities from natural language)
    - Edit existing interactions
    - Search for HCPs
    - Retrieve interaction history
    - Suggest follow-up actions
    """
    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []

    # Build message history
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for msg in chat_sessions[session_id]:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))

    # Add current message
    messages.append(HumanMessage(content=request.message))

    # Invoke the LangGraph agent
    agent = get_agent()
    try:
        result = agent.invoke({"messages": messages})
    except Exception as e:
        print(f"ERROR INVOKING AGENT: {str(e)}")
        # Return a graceful error response instead of crashing
        return ChatResponse(
            response=f"I'm sorry, I encountered an issue while processing your request with the AI model. [Error: {str(e)[:50]}...]",
            session_id=session_id,
            tool_calls=None,
            interaction_data=None,
        )

    # Extract the final AI response
    ai_messages = result["messages"]
    final_response = ""
    tool_calls_made = []
    interaction_data = None

    for msg in ai_messages:
        if isinstance(msg, AIMessage):
            if msg.content:
                final_response = msg.content
            # Track tool calls
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls:
                    tool_calls_made.append({
                        "tool": tc["name"],
                        "args": tc["args"],
                    })

    # Check for tool results that contain interaction data
    for msg in ai_messages:
        # Check tool outputs (which are ToolMessages in LangGraph)
        try:
            # Check for messages with data-like contents
            content = getattr(msg, "content", "")
            if isinstance(content, str) and content.strip().startswith("{"):
                data = json.loads(content)
                if isinstance(data, dict) and data.get("status") == "success" and data.get("interaction_id"):
                    interaction_data = data
        except (json.JSONDecodeError, AttributeError):
            pass

    # Store in session history (Only if not a critical error response)
    if "issue while processing your request" not in final_response:
        chat_sessions[session_id].append({"role": "user", "content": request.message})
        chat_sessions[session_id].append({"role": "assistant", "content": final_response})

    return ChatResponse(
        response=final_response or "I executed your request successfully.",
        session_id=session_id,
        tool_calls=tool_calls_made if tool_calls_made else None,
        interaction_data=interaction_data,
    )


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get the chat history for a given session."""
    if session_id not in chat_sessions:
        return {"session_id": session_id, "messages": []}
    return {"session_id": session_id, "messages": chat_sessions[session_id]}


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear the chat history for a session."""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    return {"status": "cleared", "session_id": session_id}
