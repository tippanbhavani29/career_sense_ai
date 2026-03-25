import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models.orm_models import User, Score, Domain
from backend.models.schemas import AssessmentSubmit, AssessmentResult
from backend.utils.auth import get_current_user
from backend.services.question_bank import get_questions_for_domain, QUESTION_BANK

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/assessment", tags=["Assessment"])


@router.get("/{domain_name}")
async def get_assessment(
    domain_name: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        questions = get_questions_for_domain(domain_name, limit=10)
        if not questions:
            raise HTTPException(status_code=404, detail=f"No questions found for domain: {domain_name}")

        # Return questions without correct answers
        safe_questions = [
            {
                "id": q["id"],
                "question_text": q["question_text"],
                "options": q["options"],
                "difficulty": q["difficulty"],
                "points": q["points"],
                "skill": q.get("skill", ""),
            }
            for q in questions
        ]
        return {"domain": domain_name, "questions": safe_questions, "total": len(safe_questions)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Assessment fetch error: {e}")
        raise HTTPException(status_code=500, detail="Failed to load assessment")


@router.post("/submit", response_model=AssessmentResult)
async def submit_assessment(
    payload: AssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        domain_result = await db.execute(select(Domain).where(Domain.id == payload.domain_id))
        domain = domain_result.scalar_one_or_none()
        if not domain:
            raise HTTPException(status_code=404, detail="Domain not found")

        questions = get_questions_for_domain(domain.name)
        if not questions:
            raise HTTPException(status_code=404, detail="No questions for this domain")

        # Grade answers
        q_map = {q["id"]: q for q in questions}
        correct = 0
        total_points = 0
        earned_points = 0

        for q in questions:
            total_points += q["points"]
            submitted_ans = payload.answers.get(q["id"])
            if submitted_ans and submitted_ans.strip().lower() == q["correct_answer"].strip().lower():
                correct += 1
                earned_points += q["points"]

        total_q = len(questions)
        score_pct = (earned_points / total_points * 100) if total_points > 0 else 0

        if score_pct >= 80:
            feedback = "Excellent! You have strong domain knowledge."
        elif score_pct >= 60:
            feedback = "Good performance! Some areas need improvement."
        elif score_pct >= 40:
            feedback = "Average. Focus on building core skills in this domain."
        else:
            feedback = "Needs improvement. Start with foundational concepts."

        # Save score
        score_record = Score(
            user_id=current_user.id,
            domain_id=payload.domain_id,
            score=score_pct,
            total_questions=total_q,
            correct_answers=correct,
            answers=dict(payload.answers),
        )
        db.add(score_record)
        await db.commit()

        return AssessmentResult(
            score=score_pct,
            total_questions=total_q,
            correct_answers=correct,
            percentage=score_pct,
            feedback=feedback,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Assessment submit error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Assessment submission failed")
