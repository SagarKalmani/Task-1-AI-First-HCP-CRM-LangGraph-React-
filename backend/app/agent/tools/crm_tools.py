"""LangGraph Agent Tools for HCP CRM (Production-Ready)."""

from langchain_core.tools import tool
from datetime import date, datetime
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from app.config import get_settings
from app.models.models import HCP, Interaction

settings = get_settings()
sync_engine = create_engine(settings.DATABASE_URL_SYNC, echo=False)
SyncSession = sessionmaker(bind=sync_engine)

def _get_sync_session() -> Session:
    return SyncSession()

@tool
def log_interaction(hcp_name: str, interaction_type: str = "Meeting", interaction_date: str = "", topics: str = "", sentiment: str = "Neutral") -> str:
    """Create a new interaction. Provide hcp_name, interaction_type, interaction_date (YYYY-MM-DD), topics, and sentiment."""
    session = _get_sync_session()
    try:
        hcp = session.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        if not hcp:
            hcp = HCP(name=hcp_name); session.add(hcp); session.flush()
        try:
            p_date = datetime.strptime(interaction_date, "%Y-%m-%d").date() if interaction_date else datetime.now().date()
        except:
            p_date = datetime.now().date()
        interaction = Interaction(hcp_id=hcp.id, interaction_type=interaction_type, interaction_date=p_date, topics_discussed=topics, sentiment=sentiment, created_via="chat")
        session.add(interaction); session.flush(); session.commit()
        return json.dumps({
            "status": "success",
            "interaction_id": interaction.id,
            "hcp_name": hcp.name,
            "interaction_type": interaction.interaction_type,
            "date": str(interaction.interaction_date),
            "topics_discussed": topics,
            "sentiment": sentiment,
        })
    except Exception as e:
        session.rollback(); return json.dumps({"status": "error", "message": str(e)})
    finally: session.close()

@tool
def edit_interaction(interaction_id: str, hcp_name: str = "", interaction_type: str = "", topics: str = "", sentiment: str = "", outcomes: str = "", follow_up_actions: str = "") -> str:
    """Update an existing interaction. interaction_id is required (as a string). You can update hcp_name, interaction_type, topics, sentiment, outcomes, or follow_up_actions."""
    # Cast to int internally - LLMs sometimes send numbers as strings
    try:
        iid = int(interaction_id)
    except (ValueError, TypeError):
        return json.dumps({"status": "error", "message": f"Invalid interaction_id: {interaction_id}"})
    session = _get_sync_session()
    try:
        intr = session.query(Interaction).filter(Interaction.id == iid).first()
        if not intr: return json.dumps({"status": "error", "message": "Not found"})
        if topics: intr.topics_discussed = topics
        if sentiment: intr.sentiment = sentiment
        if outcomes: intr.outcomes = outcomes
        if follow_up_actions: intr.follow_up_actions = follow_up_actions
        if interaction_type: intr.interaction_type = interaction_type
        if hcp_name:
            hcp = session.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
            if not hcp:
                hcp = HCP(name=hcp_name); session.add(hcp); session.flush()
            intr.hcp_id = hcp.id
        session.commit()
        current_hcp = session.query(HCP).filter(HCP.id == intr.hcp_id).first()
        return json.dumps({
            "status": "success",
            "interaction_id": iid,
            "hcp_name": current_hcp.name if current_hcp else "",
            "interaction_type": intr.interaction_type,
            "date": str(intr.interaction_date),
            "topics_discussed": intr.topics_discussed or "",
            "sentiment": intr.sentiment or "Neutral",
            "outcomes": intr.outcomes or "",
            "follow_up_actions": intr.follow_up_actions or "",
        })
    except Exception as e:
        session.rollback(); return json.dumps({"status": "error", "message": str(e)})
    finally: session.close()

@tool
def delete_interaction(interaction_id: str) -> str:
    """Permanently delete an interaction. interaction_id is required (as a string)."""
    try:
        iid = int(interaction_id)
    except (ValueError, TypeError):
        return json.dumps({"status": "error", "message": f"Invalid interaction_id: {interaction_id}"})
    session = _get_sync_session()
    try:
        intr = session.query(Interaction).filter(Interaction.id == iid).first()
        if not intr: return json.dumps({"status": "error", "message": "Not found"})
        session.delete(intr); session.commit()
        return json.dumps({"status": "success", "message": f"Interaction {iid} deleted."})
    except Exception as e:
        session.rollback(); return json.dumps({"status": "error", "message": str(e)})
    finally: session.close()

@tool
def search_hcp(query: str) -> str:
    """Search for HCP doctors by name or specialty."""
    session = _get_sync_session()
    try:
        hcps = session.query(HCP).filter(HCP.name.ilike(f"%{query}%") | HCP.specialty.ilike(f"%{query}%")).limit(5).all()
        return json.dumps({"results": [{"id": h.id, "name": h.name, "specialty": h.specialty} for h in hcps]})
    except Exception as e: return str(e)
    finally: session.close()

@tool
def suggest_follow_ups(interaction_id: str) -> str:
    """Get AI follow-up suggestions. interaction_id is required (as a string)."""
    try:
        iid = int(interaction_id)
    except (ValueError, TypeError):
        return json.dumps({"status": "error", "message": f"Invalid interaction_id: {interaction_id}"})
    session = _get_sync_session()
    try:
        intr = session.query(Interaction).filter(Interaction.id == iid).first()
        if not intr:
            return json.dumps({"suggestions": ["Schedule follow-up meeting", "Send clinical PDF brochure"]})
        hcp = session.query(HCP).filter(HCP.id == intr.hcp_id).first()
        name = hcp.name if hcp else "the HCP"
        suggestions = [
            f"Schedule follow-up meeting with {name} in 2 weeks",
            f"Send {name} the latest clinical data PDF",
            f"Add {name} to advisory board invite list",
        ]
        return json.dumps({"status": "success", "interaction_id": iid, "suggestions": suggestions})
    except Exception as e: return json.dumps({"status": "error", "message": str(e)})
    finally: session.close()

ALL_TOOLS = [log_interaction, edit_interaction, delete_interaction, search_hcp, suggest_follow_ups]
