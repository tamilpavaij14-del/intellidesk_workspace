import logging

from fastapi import APIRouter, HTTPException ,Depends
from routers.auth import get_current_user
from pydantic import BaseModel, Field

from graph.build import initial_state

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    reply: str


async def run_graph_async(state: dict) -> dict:
    """Run the compiled LangGraph asynchronously."""
    from graph.build import app, RECURSION_LIMIT

    return await app.ainvoke(
        state,
        config={"recursion_limit": RECURSION_LIMIT},
    )


@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest,current_user: dict = Depends(get_current_user),) -> ChatResponse:
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    state = initial_state(message)

    try:
        result = await run_graph_async(state)
        messages = result.get("messages") or []

        reply = next(
            (
                item.get("content", "")
                for item in reversed(messages)
                if item.get("role") == "assistant"
            ),
            "",
        )

        if not isinstance(reply, str) or not reply.strip():
            raise RuntimeError(
                "The workflow returned no final answer."
            )

        return ChatResponse(reply=reply.strip())

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception("IntelliDesk chat workflow failed")
        raise HTTPException(
            status_code=500,
            detail="The chat workflow failed. Please try again.",
        ) from exc
