
import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, StringConstraints

from auth import get_current_user
from graph.build import initial_state

logger = logging.getLogger(__name__)

router = APIRouter()


# Validate incoming chat messages
Message = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=4000,
    ),
]


class ChatRequest(BaseModel):
    message: Message


class ChatResponse(BaseModel):
    reply: str


async def run_graph_async(state: dict) -> dict:
    """Run the compiled LangGraph asynchronously."""
    from graph.build import app, RECURSION_LIMIT

    return await app.ainvoke(
        state,
        config={"recursion_limit": RECURSION_LIMIT},
    )


def extract_assistant_reply(messages: list) -> str:
    """Extract the latest assistant response from LangGraph messages."""

    for item in reversed(messages):
        if isinstance(item, dict):
            role = item.get("role") or item.get("type")
            content = item.get("content", "")
        else:
            role = getattr(item, "type", None)
            content = getattr(item, "content", "")

        if role not in ("assistant", "ai"):
            continue

        if isinstance(content, str):
            return content.strip()

        # Handle structured text content
        if isinstance(content, list):
            parts = []
            for block in content:
                if isinstance(block, str):
                    parts.append(block)
                elif isinstance(block, dict) and block.get("type") == "text":
                    parts.append(block.get("text", ""))

            return "".join(parts).strip()

    return ""


@router.post("/api/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user),
) -> ChatResponse:
    """Process a chat message using the LangGraph workflow."""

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

        reply = extract_assistant_reply(messages)

        if not reply:
            logger.error(
                "No assistant response found. LangGraph result: %r",
                result,
            )
            raise RuntimeError(
                "The workflow returned no final answer."
            )

        return ChatResponse(reply=reply)

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception("IntelliDesk chat workflow failed")

        raise HTTPException(
            status_code=500,
            detail="The chat workflow failed. Please try again.",
        ) from exc
