import re
import logging
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Known skills corpus
SKILLS_CORPUS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "kotlin", "swift",
    "react", "angular", "vue", "node.js", "django", "flask", "fastapi", "spring", "express",
    "machine learning", "deep learning", "tensorflow", "pytorch", "keras", "scikit-learn",
    "nlp", "computer vision", "data science", "statistics", "mathematics",
    "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible",
    "html", "css", "bootstrap", "tailwind", "git", "linux", "bash",
    "cybersecurity", "networking", "penetration testing", "ethical hacking",
    "unity", "unreal", "opengl", "blender", "solidity", "web3", "blockchain",
    "swift", "swiftui", "android", "flutter", "react native",
]

DOMAIN_KEYWORDS = {
    "AI/ML": ["ai", "ml", "machine learning", "deep learning", "neural", "nlp", "computer vision", "data", "model", "artificial intelligence"],
    "Web Development": ["web", "frontend", "backend", "fullstack", "react", "angular", "node", "html", "css", "javascript", "website", "webapp"],
    "Data Science": ["data science", "data analysis", "analytics", "statistics", "visualization", "tableau", "power bi", "pandas"],
    "Cybersecurity": ["security", "cybersecurity", "hacking", "penetration", "ethical", "infosec", "firewall", "siem"],
    "Cloud Computing": ["cloud", "aws", "azure", "gcp", "devops", "kubernetes", "docker", "infrastructure", "deployment"],
    "Mobile Development": ["mobile", "ios", "android", "app", "flutter", "react native", "swift", "kotlin"],
    "Blockchain": ["blockchain", "crypto", "solidity", "ethereum", "smart contract", "defi", "nft", "web3"],
    "Game Development": ["game", "unity", "unreal", "gaming", "3d", "graphics", "game design"],
}

CAREER_INTENTS = {
    "explore": ["want to", "interested in", "looking for", "exploring", "thinking about", "curious"],
    "learn": ["how to learn", "resources", "roadmap", "study", "course", "tutorial"],
    "assess": ["test", "assess", "evaluate", "quiz", "check my", "how good"],
    "recommend": ["recommend", "suggest", "what should", "what role", "career path", "job"],
    "skill_gap": ["missing", "what skills", "gap", "need to learn", "lacking"],
}

CAREER_RESPONSES = {
    "greeting": "Hi! I'm your CareerSense AI buddy. I'm here to help you discover the best tech career path based on your skills and interests. What domain are you interested in — AI/ML, Web Development, Data Science, Cybersecurity, Cloud, Mobile, Blockchain, or Game Development?",
    "explore": "That sounds like a great direction! Tell me more about your current skills. For example, do you know Python, JavaScript, SQL, or any other tech?",
    "learn": "I can build you a personalized roadmap! First, let me understand your current skill level. Have you worked with any programming languages or tools before?",
    "assess": "Great idea! Taking an assessment will give you a real picture of your strengths. Once you select a domain, I'll generate skill-based questions tailored to your background.",
    "recommend": "I'll recommend the best-fit roles for you! To do that, I need to analyze your skills and assessment score. Have you completed an assessment yet?",
    "skill_gap": "Understanding your skill gap is the first step! Once I know your domain and assessment results, I can show you exactly what skills you need to develop.",
    "default": "Interesting! Tell me more about your career goals. What kind of work do you enjoy — building products, analyzing data, securing systems, or something else?",
}


class NLPService:
    @staticmethod
    def extract_skills(text: str) -> List[str]:
        text_lower = text.lower()
        found = []
        for skill in SKILLS_CORPUS:
            # Word boundary match
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill.title())
        return list(set(found))

    @staticmethod
    def extract_domain(text: str) -> Optional[str]:
        text_lower = text.lower()
        scores = {}
        for domain, keywords in DOMAIN_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[domain] = score
        if scores:
            return max(scores, key=scores.get)
        return None

    @staticmethod
    def detect_intent(text: str) -> str:
        text_lower = text.lower()
        for intent, keywords in CAREER_INTENTS.items():
            if any(kw in text_lower for kw in keywords):
                return intent
        return "default"

    @staticmethod
    def generate_response(message: str, extracted_skills: List[str], domain: Optional[str], intent: str, chat_history: List[Dict]) -> str:
        # Check for greeting
        if any(w in message.lower() for w in ["hi", "hello", "hey", "start", "begin"]):
            return CAREER_RESPONSES["greeting"]

        # Contextual response
        base = CAREER_RESPONSES.get(intent, CAREER_RESPONSES["default"])

        if extracted_skills:
            skill_list = ", ".join(extracted_skills[:3])
            base += f" I noticed you have skills in {skill_list} — that's a great foundation!"

        if domain:
            base += f" Based on what you shared, {domain} looks like a strong match for you."
            base += " Would you like to take a skill assessment or explore role recommendations?"

        return base

    @staticmethod
    def process_message(message: str, chat_history: List[Dict] = None) -> Dict:
        if chat_history is None:
            chat_history = []
        skills = NLPService.extract_skills(message)
        domain = NLPService.extract_domain(message)
        intent = NLPService.detect_intent(message)
        reply = NLPService.generate_response(message, skills, domain, intent, chat_history)
        return {
            "reply": reply,
            "extracted_skills": skills,
            "extracted_domain": domain,
            "intent": intent,
        }
