import logging
import pickle
import os
import numpy as np
from typing import Dict, List, Tuple, Optional
from functools import lru_cache
from backend.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Domain -> Roles mapping
DOMAIN_ROLES = {
    "AI/ML": ["ML Engineer", "AI Researcher", "Data Scientist", "NLP Engineer", "CV Engineer"],
    "Web Development": ["Frontend Developer", "Backend Developer", "Full Stack Developer", "DevOps Engineer"],
    "Data Science": ["Data Analyst", "Data Scientist", "BI Developer", "Statistical Analyst"],
    "Cybersecurity": ["Security Analyst", "Penetration Tester", "Security Engineer", "SOC Analyst"],
    "Cloud Computing": ["Cloud Architect", "DevOps Engineer", "SRE", "Cloud Developer"],
    "Mobile Development": ["iOS Developer", "Android Developer", "Flutter Developer", "React Native Dev"],
    "Blockchain": ["Blockchain Developer", "Smart Contract Developer", "Web3 Engineer"],
    "Game Development": ["Game Developer", "Unity Developer", "Unreal Developer", "Game Designer"],
}

ROLE_SKILL_REQUIREMENTS = {
    "ML Engineer": ["Python", "TensorFlow", "PyTorch", "Mathematics", "Statistics"],
    "AI Researcher": ["Python", "Deep Learning", "Mathematics", "Research", "Papers"],
    "Data Scientist": ["Python", "Statistics", "ML", "SQL", "Visualization"],
    "NLP Engineer": ["Python", "NLP", "Transformers", "Linguistics", "PyTorch"],
    "CV Engineer": ["Python", "OpenCV", "PyTorch", "Image Processing", "CNNs"],
    "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "UX/UI"],
    "Backend Developer": ["Python/Node.js", "REST APIs", "SQL", "Docker", "System Design"],
    "Full Stack Developer": ["HTML", "JavaScript", "React", "Node.js", "Databases", "Docker"],
    "Data Analyst": ["SQL", "Excel", "Tableau", "Python", "Statistics"],
    "Security Analyst": ["Networking", "SIEM", "Threat Analysis", "Linux", "Security Protocols"],
    "Cloud Architect": ["AWS/GCP/Azure", "Infrastructure", "Networking", "IaC", "Docker"],
    "iOS Developer": ["Swift", "SwiftUI", "Xcode", "Objective-C", "iOS SDK"],
    "Android Developer": ["Kotlin", "Java", "Android SDK", "Jetpack Compose", "Firebase"],
    "Blockchain Developer": ["Solidity", "Ethereum", "Web3.js", "Smart Contracts", "DeFi"],
    "Game Developer": ["C++/C#", "Unity/Unreal", "3D Math", "Physics", "Game Design"],
}


class MLService:
    _model = None
    _encoder = None
    _is_loaded = False

    @classmethod
    def load_model(cls):
        if cls._is_loaded:
            return
        try:
            if os.path.exists(settings.MODEL_PATH):
                with open(settings.MODEL_PATH, "rb") as f:
                    cls._model = pickle.load(f)
                logger.info("ML model loaded from disk")
            else:
                logger.warning("Model file not found, using heuristic engine")
            cls._is_loaded = True
        except Exception as e:
            logger.error(f"Failed to load model: {e}, using heuristic engine")
            cls._is_loaded = True

    @classmethod
    def recommend(
        cls,
        domain: str,
        score: float,
        confidence: int,
        skill_count: int,
        proficiency_avg: float,
    ) -> List[Dict]:
        cls.load_model()
        roles = DOMAIN_ROLES.get(domain, ["Software Engineer", "Developer"])

        # Score-based probability with noise
        base_probs = cls._compute_probabilities(score, confidence, skill_count, proficiency_avg, len(roles))

        results = []
        for i, role in enumerate(roles):
            prob = base_probs[i] if i < len(base_probs) else 0.1
            reasoning = cls._build_reasoning(role, domain, score, confidence, skill_count)
            results.append({
                "role": role,
                "probability": round(float(prob), 3),
                "reasoning": reasoning,
            })

        results.sort(key=lambda x: x["probability"], reverse=True)
        return results[:5]

    @classmethod
    def _compute_probabilities(cls, score, confidence, skill_count, proficiency_avg, n_roles):
        # Heuristic probability distribution
        score_factor = score / 100
        skill_factor = min(skill_count / 10, 1.0)
        proficiency_factor = proficiency_avg / 100
        confidence_factor = min(confidence / 10, 1.0)

        # Composite score
        composite = (score_factor * 0.4 + skill_factor * 0.2 + proficiency_factor * 0.3 + confidence_factor * 0.1)

        # Generate decaying probabilities
        probs = []
        for i in range(n_roles):
            decay = 0.85 ** i
            noise = np.random.uniform(0.95, 1.05)
            p = composite * decay * noise
            probs.append(max(0.05, min(0.99, p)))

        # Normalize
        total = sum(probs)
        if total > 0:
            probs = [p / total * composite for p in probs]
        return probs

    @classmethod
    def _build_reasoning(cls, role, domain, score, confidence, skill_count) -> Dict:
        required_skills = ROLE_SKILL_REQUIREMENTS.get(role, [])
        return {
            "domain_match": domain,
            "score_contribution": f"{score:.1f}%",
            "skill_count": skill_count,
            "required_skills": required_skills[:3],
            "confidence_level": confidence,
            "fit_summary": cls._fit_summary(score, skill_count),
        }

    @classmethod
    def _fit_summary(cls, score, skill_count) -> str:
        if score >= 80 and skill_count >= 5:
            return "Excellent fit - strong technical foundation"
        elif score >= 60 and skill_count >= 3:
            return "Good fit - some skill development needed"
        elif score >= 40:
            return "Moderate fit - significant upskilling recommended"
        else:
            return "Early stage - build fundamentals first"

    @classmethod
    def compute_skill_gap(cls, domain: str, user_skills: List[str], score: float) -> Dict:
        required_map = {
            "AI/ML": ["Python", "Machine Learning", "Mathematics", "Statistics", "Deep Learning", "Data Processing"],
            "Web Development": ["HTML", "CSS", "JavaScript", "React", "Node.js", "SQL", "Git"],
            "Data Science": ["Python", "Statistics", "SQL", "Pandas", "Matplotlib", "Machine Learning"],
            "Cybersecurity": ["Networking", "Linux", "Python", "Security Protocols", "Cryptography"],
            "Cloud Computing": ["AWS", "Docker", "Kubernetes", "Terraform", "Linux", "Networking"],
            "Mobile Development": ["Programming", "UI/UX", "APIs", "Version Control", "Testing"],
            "Blockchain": ["Solidity", "JavaScript", "Cryptography", "Smart Contracts", "Web3"],
            "Game Development": ["C#/C++", "Mathematics", "Physics", "Design Patterns", "3D Concepts"],
        }
        required = required_map.get(domain, ["Programming", "Problem Solving", "Mathematics"])
        user_skills_lower = [s.lower() for s in user_skills]
        missing = [s for s in required if s.lower() not in user_skills_lower]
        weak = []
        if score < 60:
            weak = [{"skill": s, "score": score, "target": 70} for s in user_skills[:2]]
        return {
            "domain": domain,
            "missing_skills": missing,
            "weak_skills": weak,
            "recommendations": [f"Learn {s}" for s in missing[:3]],
        }

    @classmethod
    def get_feature_importance(cls, domain: str, score: float, confidence: int, skill_count: int) -> Dict:
        total = score + confidence * 10 + skill_count * 5 + 1
        return {
            "assessment_score": round(score / total * 100, 1),
            "skill_count": round(skill_count * 5 / total * 100, 1),
            "confidence_rating": round(confidence * 10 / total * 100, 1),
            "domain_match": round(10 / total * 100, 1),
        }
