"""
CareerSense AI – ML Model Training Script
Trains a RandomForestClassifier on synthetic career data.
Run this once to generate ml_training/model.pkl
"""

import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ── Ensure output directory ───────────────────────────────────────────────────
os.makedirs("ml_training", exist_ok=True)

ROLES = [
    "ML Engineer", "AI Researcher", "Data Scientist", "NLP Engineer",
    "Frontend Developer", "Backend Developer", "Full Stack Developer",
    "Data Analyst", "Security Analyst", "Penetration Tester",
    "Cloud Architect", "DevOps Engineer", "iOS Developer",
    "Android Developer", "Blockchain Developer", "Game Developer",
]

DOMAIN_MAP = {
    "AI/ML": 0, "Web Development": 1, "Data Science": 2,
    "Cybersecurity": 3, "Cloud Computing": 4, "Mobile Development": 5,
    "Blockchain": 6, "Game Development": 7,
}

ROLE_DOMAIN = {
    "ML Engineer": 0, "AI Researcher": 0, "NLP Engineer": 0,
    "Data Scientist": 2, "Data Analyst": 2,
    "Frontend Developer": 1, "Backend Developer": 1, "Full Stack Developer": 1,
    "Security Analyst": 3, "Penetration Tester": 3,
    "Cloud Architect": 4, "DevOps Engineer": 4,
    "iOS Developer": 5, "Android Developer": 5,
    "Blockchain Developer": 6,
    "Game Developer": 7,
}


def generate_synthetic_data(n_samples: int = 5000) -> pd.DataFrame:
    """Generate realistic synthetic career guidance training data."""
    np.random.seed(42)
    records = []

    for _ in range(n_samples):
        role = np.random.choice(ROLES)
        domain_id = ROLE_DOMAIN[role]

        # Features correlated with role fitness
        base_score = np.random.normal(70, 15)
        base_score = np.clip(base_score, 20, 100)
        confidence = np.random.randint(1, 11)
        skill_count = np.random.randint(1, 15)
        proficiency_avg = np.random.normal(60, 20)
        proficiency_avg = np.clip(proficiency_avg, 0, 100)

        # Add noise for realism
        noise = np.random.normal(0, 5)
        effective_score = np.clip(base_score + noise, 0, 100)

        records.append({
            "domain_id": domain_id,
            "assessment_score": effective_score,
            "confidence_rating": confidence,
            "skill_count": skill_count,
            "proficiency_avg": proficiency_avg,
            "confidence_gap": abs(confidence * 10 - effective_score),
            "role": role,
        })

    return pd.DataFrame(records)


def train_model():
    print("🔄 Generating training data...")
    df = generate_synthetic_data(5000)
    print(f"   Dataset: {len(df)} samples, {len(ROLES)} target roles")

    # Features and labels
    feature_cols = ["domain_id", "assessment_score", "confidence_rating",
                    "skill_count", "proficiency_avg", "confidence_gap"]
    X = df[feature_cols]
    y = df["role"]

    # Encode labels
    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
    )

    print("🤖 Training RandomForestClassifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        n_jobs=-1,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    acc = (y_pred == y_test).mean()
    print(f"✅ Accuracy: {acc:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Feature importance
    print("\nFeature Importance:")
    for feat, imp in sorted(zip(feature_cols, model.feature_importances_), key=lambda x: -x[1]):
        print(f"  {feat:25s}: {imp:.4f}")

    # Save
    model_path = "ml_training/model.pkl"
    encoder_path = "ml_training/encoder.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    with open(encoder_path, "wb") as f:
        pickle.dump(le, f)

    print(f"\n💾 Model saved → {model_path}")
    print(f"💾 Encoder saved → {encoder_path}")
    return model, le


if __name__ == "__main__":
    train_model()
