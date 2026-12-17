from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents import graph

app = FastAPI(title="Multi-Agent AI Research Assistant")


class ResearchRequest(BaseModel):
    thread_id: str
    topic: str


class ReviewRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str = ""


@app.post("/start-research")
def start_research(req: ResearchRequest):
    try:
        config = {"configurable": {"thread_id": req.thread_id}}
        initial_state = {
            "topic": req.topic,
            "research_notes": "",
            "draft": "",
            "human_feedback": "",
            "status": "started",
        }

        result = graph.invoke(initial_state, config=config)
        return {
            "message": "Draft ready! Review via /review (approved=true or false with feedback).",
            "draft": result.get("draft"),
            "status": "paused_for_human_review",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"/start-research error: {str(e)}")


@app.post("/review")
def review_draft(req: ReviewRequest):
    try:
        config = {"configurable": {"thread_id": req.thread_id}}
        state = graph.get_state(config)

        if not state.values:
            raise HTTPException(status_code=404, detail="Ya thread_id sathi research suru kelela nahiye.")

        if req.approved:
            final_result = graph.invoke(None, config=config)
            return {
                "message": "Research Approved & Finalized!",
                "final_report": final_result.get("draft"),
                "status": "completed",
            }
        else:
            graph.update_state(
                config,
                {"human_feedback": req.feedback},
                as_node="researcher",
            )
            updated_result = graph.invoke(None, config=config)
            return {
                "message": "Draft updated with your feedback! Review again.",
                "new_draft": updated_result.get("draft"),
                "status": "paused_for_human_review",
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"/review error: {str(e)}")