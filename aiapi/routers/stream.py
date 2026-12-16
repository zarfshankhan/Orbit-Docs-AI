
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from aiapi.security import get_current_role
from aiapi.providers import provider


router = APIRouter(
    prefix="/ask",
    tags=["streaming"]
)


class StreamQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=4000
    )


@router.post("/stream")
async def stream_answer(
    payload: StreamQuestion,
    role: str = Depends(get_current_role)
):

    async def generate():
        try:
            answer = await provider.answer(
                payload.question,
                ""
            )

            for start in range(0, len(answer), 40):
                chunk = answer[start:start + 40]

                yield (
                    f"data: {json.dumps({'text': chunk})}\n\n"
                )

            yield "data: [DONE]\n\n"

        except Exception:
            error = {
                "error": "Unable to generate answer. Please try again."
            }

            yield f"data: {json.dumps(error)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )
