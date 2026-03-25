import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.orm_models import User, ChatMessage
from backend.models.schemas import ChatMessage as ChatMsgSchema, ChatResponse
from backend.utils.auth import get_current_user
from backend.nlp.nlp_service import NLPService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["AI Chat"])


# ✅ MAIN CHAT ENDPOINT (ONLY ONE)
@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatMsgSchema,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # 🔹 Fetch history
        history_result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.user_id == current_user.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(10)
        )

        history = [
            {"role": m.role, "content": m.content}
            for m in reversed(history_result.scalars().all())
        ]

        # 🔥 USE NLP SERVICE (your intelligence layer)
        nlp_result = NLPService.process_message(payload.message, history)

        reply_text = nlp_result.get("reply", "I'm not sure, can you rephrase?")
        skills = nlp_result.get("extracted_skills", [])
        domain = nlp_result.get("extracted_domain", None)
        intent = nlp_result.get("intent", "default")

        # 🔹 Save user message
        user_msg = ChatMessage(
            user_id=current_user.id,
            role="user",
            content=payload.message,
            extracted_data={
                "skills": skills,
                "domain": domain,
                "intent": intent,
            },
        )
        db.add(user_msg)

        # 🔹 Save AI reply
        ai_msg = ChatMessage(
            user_id=current_user.id,
            role="assistant",
            content=reply_text,
            extracted_data={},
        )
        db.add(ai_msg)

        await db.commit()

        # ✅ STANDARDIZED RESPONSE (VERY IMPORTANT)
        return {
            "response": reply_text,        # frontend
            "reply": reply_text,           # compatibility
            "skills": skills,
            "extracted_skills": skills,
            "domain": domain,
            "extracted_domain": domain,
            "intent": intent,
        }

    except Exception as e:
        logger.error(f"Chat error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Chat processing failed")


# ✅ CHAT HISTORY
@router.get("/history")
async def get_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.user_id == current_user.id)
            .order_by(ChatMessage.created_at.asc())
            .limit(50)
        )

        messages = result.scalars().all()

        return [
            {
                "role": m.role,
                "content": m.content,
                "time": m.created_at.isoformat()
            }
            for m in messages
        ]

    except Exception as e:
        logger.error(f"Chat history error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch history")