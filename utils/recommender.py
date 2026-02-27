import os
import joblib
import numpy as np


class MLRecommender:
    """
    FINAL STABLE & INTELLIGENT RECOMMENDER
    Fixes:
    ✔ No recommendations available issue
    ✔ Same roles for every resume
    ✔ Uses ML model + skill-aware fallback
    ✔ Proper class structure (no grey code)
    ✔ Software + Data Science domain aware
    """

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.model_loaded = False
        self._load_model()

    def _load_model(self):
        """
        Load trained ML model and TF-IDF vectorizer
        """
        try:
            model_path = os.path.join("models", "job_role_model.pkl")
            vectorizer_path = os.path.join("models", "tfidf_vectorizer.pkl")

            if os.path.exists(model_path) and os.path.exists(vectorizer_path):
                self.model = joblib.load(model_path)
                self.vectorizer = joblib.load(vectorizer_path)
                self.model_loaded = True
                print("✅ Trained Job Role Model Loaded Successfully")
            else:
                print("⚠️ Model files not found. Using intelligent fallback.")
                self.model_loaded = False

        except Exception as e:
            print("❌ Model loading failed:", str(e))
            self.model_loaded = False

    def recommend_roles(self, cleaned_text: str, top_n: int = 5):
        """
        Main role recommendation method
        NEVER returns empty list (UI-safe)
        """
        try:
            if not cleaned_text or len(cleaned_text.strip()) < 20:
                return self._default_roles(top_n)

            text = cleaned_text.lower()

            # ---------------- ML MODEL ----------------
            ml_roles = []
            if self.model_loaded:
                try:
                    X = self.vectorizer.transform([text])
                    probabilities = self.model.predict_proba(X)[0]
                    class_labels = self.model.classes_

                    top_indices = np.argsort(probabilities)[::-1][:top_n]
                    ml_roles = [class_labels[i] for i in top_indices]

                except Exception as e:
                    print("ML Prediction Error:", str(e))
                    ml_roles = []

            # ---------------- INTELLIGENT SKILL-AWARE FALLBACK ----------------
            fallback_roles = self._skill_based_roles(text)

            # Combine ML + fallback
            final_roles = list(dict.fromkeys(ml_roles + fallback_roles))

            if not final_roles:
                final_roles = self._default_roles(top_n)

            print("🎯 Recommended Roles:", final_roles[:top_n])
            return final_roles[:top_n]

        except Exception as e:
            print("Recommendation Error:", str(e))
            return self._default_roles(top_n)

    def _skill_based_roles(self, text: str):
        """
        Smart domain detection based on extracted skills in resume
        """
        roles = []

        # 🔹 Data Science / AI Domain
        if any(skill in text for skill in [
            "pandas", "numpy", "machine learning", "deep learning",
            "nlp", "scikit", "tensorflow", "pytorch", "data science"
        ]):
            roles.extend([
                "Data Scientist",
                "Machine Learning Engineer",
                "AI Engineer",
                "Data Analyst"
            ])

        # 🔹 Backend / Core Software Domain
        if any(skill in text for skill in [
            "python", "java", "flask", "django", "api",
            "sql", "backend", "system design"
        ]):
            roles.extend([
                "Backend Developer",
                "Software Engineer",
                "API Developer",
                "Software Developer"
            ])

        # 🔹 Web Development Domain
        if any(skill in text for skill in [
            "html", "css", "javascript", "react", "angular",
            "node", "bootstrap"
        ]):
            roles.extend([
                "Full Stack Developer",
                "Frontend Developer",
                "Web Developer"
            ])

        # 🔹 Strong DSA / Core CS Profile
        if any(skill in text for skill in [
            "data structures", "algorithms", "dsa", "problem solving"
        ]):
            roles.extend([
                "Software Development Engineer (SDE)",
                "Product Engineer"
            ])

        # 🔹 DevOps / Tools Domain
        if any(skill in text for skill in [
            "docker", "kubernetes", "aws", "ci/cd", "git"
        ]):
            roles.extend([
                "DevOps Engineer",
                "Cloud Engineer"
            ])

        return roles

    def _default_roles(self, top_n: int):
        """
        Guaranteed fallback roles (never empty)
        """
        default = [
            "Software Engineer",
            "Software Developer",
            "Backend Developer",
            "Full Stack Developer",
            "Data Analyst"
        ]
        return default[:top_n]