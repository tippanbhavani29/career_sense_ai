import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from backend.database import get_db
from backend.models.orm_models import (
    User, Domain, UserDomain, Confidence, Score, Recommendation,
    SkillGap, UserSkill, Skill, Roadmap, Progress, PostTest
)
from backend.models.schemas import (
    DomainOut, DomainSelect, ConfidenceInput, ConfidenceResult,
    RecommendationOut, SkillGapOut, RoadmapOut, ProgressUpdate, PostTestSubmit
)
from backend.utils.auth import get_current_user
from backend.ml.ml_service import MLService
from backend.services.question_bank import ROADMAPS, get_questions_for_domain

logger = logging.getLogger(__name__)


# Domain Router
domain_router = APIRouter(prefix="/domain", tags=["Domain"])

@domain_router.get("", response_model=List[DomainOut])
async def list_domains(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Domain))
        return result.scalars().all()
    except Exception as e:
        logger.error(f"List domains error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch domains")

@domain_router.post("")
async def select_domain(
    payload: DomainSelect,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        domain_result = await db.execute(select(Domain).where(Domain.id == payload.domain_id))
        domain = domain_result.scalar_one_or_none()
        if not domain:
            raise HTTPException(status_code=404, detail="Domain not found")

        existing = await db.execute(
            select(UserDomain).where(
                UserDomain.user_id == current_user.id,
                UserDomain.domain_id == payload.domain_id
            )
        )
        if not existing.scalar_one_or_none():
            ud = UserDomain(user_id=current_user.id, domain_id=payload.domain_id)
            db.add(ud)
            await db.commit()

        return {"message": f"Domain '{domain.name}' selected", "domain": domain.name}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Domain select error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to select domain")


# Confidence Router
confidence_router = APIRouter(prefix="/confidence", tags=["Confidence"])

@confidence_router.post("", response_model=ConfidenceResult)
async def submit_confidence(
    payload: ConfidenceInput,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Get actual score
        score_result = await db.execute(
            select(Score).where(
                Score.user_id == current_user.id,
                Score.domain_id == payload.domain_id
            ).order_by(Score.created_at.desc()).limit(1)
        )
        score_record = score_result.scalar_one_or_none()
        actual_score = score_record.score if score_record else 0

        # Scale confidence to 0-100
        confidence_scaled = payload.self_rating * 10
        gap = confidence_scaled - actual_score

        if gap > 20:
            analysis = "⚠️ Overconfident: Your self-rating is significantly higher than your assessment score. Focus on bridging the knowledge gap."
            is_overconfident = True
        elif gap < -20:
            analysis = "📉 Underconfident: You performed better than you think! Build on your strengths."
            is_overconfident = False
        else:
            analysis = "✅ Well-calibrated: Your self-assessment aligns well with your actual performance."
            is_overconfident = False

        conf = Confidence(
            user_id=current_user.id,
            domain_id=payload.domain_id,
            self_rating=payload.self_rating,
        )
        db.add(conf)
        await db.commit()

        return ConfidenceResult(
            self_rating=payload.self_rating,
            actual_score=actual_score,
            gap=gap,
            analysis=analysis,
            is_overconfident=is_overconfident,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Confidence error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to process confidence")


# Recommendation Router
recommend_router = APIRouter(prefix="/recommend", tags=["Recommendations"])

@recommend_router.get("/{user_id}")
async def get_recommendations(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Latest score
        score_result = await db.execute(
            select(Score).where(Score.user_id == user_id).order_by(Score.created_at.desc()).limit(1)
        )
        score_record = score_result.scalar_one_or_none()

        # Latest confidence
        conf_result = await db.execute(
            select(Confidence).where(Confidence.user_id == user_id).order_by(Confidence.created_at.desc()).limit(1)
        )
        conf_record = conf_result.scalar_one_or_none()

        # User skills
        skills_result = await db.execute(
            select(UserSkill, Skill).join(Skill, UserSkill.skill_id == Skill.id)
            .where(UserSkill.user_id == user_id)
        )
        user_skills = skills_result.all()

        # Domain
        domain_result = await db.execute(
            select(UserDomain, Domain).join(Domain, UserDomain.domain_id == Domain.id)
            .where(UserDomain.user_id == user_id)
            .order_by(UserDomain.selected_at.desc()).limit(1)
        )
        domain_row = domain_result.first()
        domain_name = domain_row[1].name if domain_row else "Web Development"

        score = score_record.score if score_record else 50.0
        confidence = conf_record.self_rating if conf_record else 5
        skill_count = len(user_skills)
        proficiency_avg = sum(us.proficiency for us, _ in user_skills) / max(skill_count, 1)

        # Run ML
        recs = MLService.recommend(domain_name, score, confidence, skill_count, proficiency_avg)

        # Save recommendations
        for rec in recs[:3]:
            r = Recommendation(
                user_id=user_id,
                role=rec["role"],
                probability=rec["probability"],
                reasoning=rec["reasoning"],
            )
            db.add(r)
        await db.commit()

        return {"user_id": user_id, "domain": domain_name, "recommendations": recs}
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to generate recommendations")


# Skill Gap Router
skill_gap_router = APIRouter(prefix="/skill-gap", tags=["Skill Gap"])

@skill_gap_router.get("/{user_id}", response_model=SkillGapOut)
async def get_skill_gap(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Get domain
        domain_result = await db.execute(
            select(UserDomain, Domain).join(Domain, UserDomain.domain_id == Domain.id)
            .where(UserDomain.user_id == user_id)
            .order_by(UserDomain.selected_at.desc()).limit(1)
        )
        domain_row = domain_result.first()
        domain_name = domain_row[1].name if domain_row else "Web Development"

        # Get user skills
        skills_result = await db.execute(
            select(UserSkill, Skill).join(Skill, UserSkill.skill_id == Skill.id)
            .where(UserSkill.user_id == user_id)
        )
        user_skill_names = [s.name for _, s in skills_result.all()]

        # Latest score
        score_result = await db.execute(
            select(Score).where(Score.user_id == user_id).order_by(Score.created_at.desc()).limit(1)
        )
        score_record = score_result.scalar_one_or_none()
        score = score_record.score if score_record else 50.0

        gap_data = MLService.compute_skill_gap(domain_name, user_skill_names, score)

        # Save
        sg = SkillGap(
            user_id=user_id,
            domain_id=domain_row[1].id if domain_row else None,
            missing_skills=gap_data["missing_skills"],
            weak_skills=gap_data["weak_skills"],
        )
        db.add(sg)
        await db.commit()

        return SkillGapOut(**gap_data)
    except Exception as e:
        logger.error(f"Skill gap error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to compute skill gap")


# Roadmap Router
roadmap_router = APIRouter(prefix="/roadmap", tags=["Roadmap"])

@roadmap_router.get("/{role}", response_model=RoadmapOut)
async def get_roadmap(role: str, current_user: User = Depends(get_current_user)):
    try:
        data = ROADMAPS.get(role)
        if not data:
            # Find closest match
            for r_key in ROADMAPS:
                if role.lower() in r_key.lower() or r_key.lower() in role.lower():
                    data = ROADMAPS[r_key]
                    role = r_key
                    break
            if not data:
                data = ROADMAPS["Full Stack Developer"]
                role = "Full Stack Developer"

        return RoadmapOut(
            role=role,
            duration_weeks=data["duration_weeks"],
            steps=data["steps"],
            resources=data["resources"],
        )
    except Exception as e:
        logger.error(f"Roadmap error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch roadmap")


# Progress Router
progress_router = APIRouter(prefix="/progress", tags=["Progress"])

@progress_router.post("")
async def update_progress(
    payload: ProgressUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        existing = await db.execute(
            select(Progress).where(
                Progress.user_id == current_user.id,
                Progress.roadmap_id == payload.roadmap_id
            )
        )
        prog = existing.scalar_one_or_none()

        total_steps = 7  # Default
        completion = len(payload.completed_step_ids) / total_steps * 100

        if prog:
            prog.completed_steps = payload.completed_step_ids
            prog.completion_pct = completion
        else:
            prog = Progress(
                user_id=current_user.id,
                roadmap_id=payload.roadmap_id,
                completed_steps=payload.completed_step_ids,
                completion_pct=completion,
            )
            db.add(prog)
        await db.commit()
        return {"message": "Progress updated", "completion_pct": completion}
    except Exception as e:
        logger.error(f"Progress update error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to update progress")


@progress_router.get("/{user_id}")
async def get_progress(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await db.execute(
            select(Progress).where(Progress.user_id == user_id)
        )
        prog = result.scalar_one_or_none()
        if not prog:
            return {"completion_pct": 0, "completed_steps": [], "roadmap_id": None}
        return {"completion_pct": prog.completion_pct, "completed_steps": prog.completed_steps, "roadmap_id": prog.roadmap_id}
    except Exception as e:
        logger.error(f"Get progress error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch progress")


# Post Test Router
post_test_router = APIRouter(prefix="/post-test", tags=["Post Learning Test"])

@post_test_router.post("")
async def submit_post_test(
    payload: PostTestSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Grade
        domain_result = await db.execute(select(Domain).where(Domain.id == payload.domain_id))
        domain = domain_result.scalar_one_or_none()
        questions = get_questions_for_domain(domain.name if domain else "Web Development")

        q_map = {q["id"]: q for q in questions}
        correct = sum(1 for qid, ans in payload.answers.items() if q_map.get(int(qid), {}).get("correct_answer", "").strip().lower() == ans.strip().lower())
        score = correct / max(len(questions), 1) * 100

        # Get prior score for improvement
        prior_result = await db.execute(
            select(Score).where(
                Score.user_id == current_user.id,
                Score.domain_id == payload.domain_id
            ).order_by(Score.created_at.asc()).limit(1)
        )
        prior = prior_result.scalar_one_or_none()
        improvement = score - (prior.score if prior else 0)

        pt = PostTest(
            user_id=current_user.id,
            domain_id=payload.domain_id,
            score=score,
            improvement=improvement,
            answers=dict(payload.answers),
        )
        db.add(pt)
        await db.commit()

        return {
            "score": score,
            "improvement": improvement,
            "message": f"You improved by {improvement:.1f}%" if improvement > 0 else "Keep practicing!",
        }
    except Exception as e:
        logger.error(f"Post test error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Post test submission failed")


# Explain Router
explain_router = APIRouter(prefix="/explain", tags=["Explainable AI"])

@explain_router.get("/{user_id}")
async def explain_recommendation(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        rec_result = await db.execute(
            select(Recommendation).where(Recommendation.user_id == user_id)
            .order_by(Recommendation.created_at.desc()).limit(1)
        )
        rec = rec_result.scalar_one_or_none()

        score_result = await db.execute(
            select(Score).where(Score.user_id == user_id).order_by(Score.created_at.desc()).limit(1)
        )
        score_r = score_result.scalar_one_or_none()

        conf_result = await db.execute(
            select(Confidence).where(Confidence.user_id == user_id).order_by(Confidence.created_at.desc()).limit(1)
        )
        conf_r = conf_result.scalar_one_or_none()

        skill_count_r = await db.execute(select(func.count(UserSkill.id)).where(UserSkill.user_id == user_id))
        skill_count = skill_count_r.scalar_one() or 0

        score = score_r.score if score_r else 50.0
        confidence = conf_r.self_rating if conf_r else 5

        domain_r = await db.execute(
            select(UserDomain, Domain).join(Domain, UserDomain.domain_id == Domain.id)
            .where(UserDomain.user_id == user_id)
            .order_by(UserDomain.selected_at.desc()).limit(1)
        )
        domain_row = domain_r.first()
        domain_name = domain_row[1].name if domain_row else "General"

        feature_importance = MLService.get_feature_importance(domain_name, score, confidence, skill_count)

        return {
            "user_id": user_id,
            "top_role": rec.role if rec else "Not yet generated",
            "probability": rec.probability if rec else 0,
            "reasoning": rec.reasoning if rec else {},
            "feature_importance": feature_importance,
            "factors": {
                "assessment_score": score,
                "confidence_rating": confidence,
                "skills_count": skill_count,
                "domain": domain_name,
            },
            "explanation": f"Your recommendation is based on your {score:.0f}% assessment score, {skill_count} skills, and interest in {domain_name}.",
        }
    except Exception as e:
        logger.error(f"Explain error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate explanation")
