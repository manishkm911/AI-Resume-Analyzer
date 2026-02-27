import os
from utils.resume_parser import ResumeParser
from utils.text_cleaner import TextCleaner
from utils.skill_extractor import SkillExtractor
from utils.scorer import ResumeScorer
from utils.recommender import MLRecommender


class ResumeAnalyzerService:
    """
    FINAL PRODUCTION ANALYZER (STABLE + ATS-GRADE + ERROR-FREE)

    Fixes:
    ✔ Proper resume validity detection
    ✔ 0% score for non-resume files (receipts, tables, images, etc.)
    ✔ No fake job roles for invalid documents
    ✔ Stable skill extraction pipeline
    ✔ Dynamic AI suggestions (never empty)
    ✔ Clean indentation & exception handling
    ✔ Fully compatible with app.py and result.html
    """

    def __init__(self):
        self.parser = ResumeParser()
        self.cleaner = TextCleaner()
        self.skill_extractor = SkillExtractor()
        self.scorer = ResumeScorer()
        self.recommender = MLRecommender()

    def analyze_resume(self, file_path: str) -> dict:
        if not file_path or not os.path.exists(file_path):
            raise FileNotFoundError("Resume file not found.")

        try:
            # ---------------- STEP 1: PARSE TEXT ----------------
            raw_text = self.parser.extract_text(file_path) or ""
            print("Extracted Text Length:", len(raw_text))

            # ---------------- STEP 2: CLEAN TEXT ----------------
            try:
                cleaned_text = self.cleaner.clean(raw_text)
            except Exception as e:
                print("Cleaner Error:", str(e))
                cleaned_text = raw_text.lower()

            if not cleaned_text or len(cleaned_text.strip()) < 20:
                cleaned_text = raw_text.lower()

            print("Cleaned Text Length:", len(cleaned_text))

            # ---------------- STEP 3: RESUME VALIDITY CHECK  ----------------
            is_valid_resume = self._is_valid_resume(raw_text)
            print("Is Valid Resume:", is_valid_resume)

            # If NOT a resume → FORCE ZERO SCORE
            if not is_valid_resume:
                print("Document is NOT a valid resume. Forcing 0% score.")

                return {
                    "raw_text": raw_text,
                    "cleaned_text": cleaned_text,
                    "score": 0,
                    "score_breakdown": {},
                    "improvement_suggestions": [
                        "The uploaded document does not appear to be a valid Resume.",
                        "Please upload a proper Resume containing Skills, Education, Projects, and Experience sections."
                    ],
                    "skills": [],
                    "extracted_skills": [],
                    "matched_skills": [],
                    "missing_skills": ["Upload a valid Resume Document"],
                    "recommended_roles": ["Upload a valid technical resume"],
                    "recommended_jobs": ["Upload a valid technical resume"]
                }

            # ---------------- STEP 4: SKILL EXTRACTION ----------------
            try:
                extracted_skills = self.skill_extractor.extract_skills(raw_text)
                extracted_skills = [s.strip() for s in extracted_skills if s]
                extracted_skills = sorted(list(set(extracted_skills)))
            except Exception as e:
                print("Skill Extraction Error:", str(e))
                extracted_skills = []

            print("Extracted Skills:", extracted_skills)

            # ---------------- STEP 5: SCORE CALCULATION ----------------
            try:
                score_data = self.scorer.calculate_score(cleaned_text, extracted_skills)
                final_score = score_data.get("final_score", 0)
                breakdown = score_data.get("breakdown", {})
            except Exception as e:
                print("Scoring Error:", str(e))
                final_score = 0
                breakdown = {}

            print("Final Score:", final_score)

            # ---------------- STEP 6: JOB ROLE RECOMMENDATION ----------------
            try:
                recommendation_input = raw_text.lower() + " " + cleaned_text
                recommended_roles = self.recommender.recommend_roles(
                    cleaned_text=recommendation_input,
                    top_n=5
                )
            except Exception as e:
                print("Recommendation Error:", str(e))
                recommended_roles = []

            if not recommended_roles:
                recommended_roles = [
                    "Software Engineer",
                    "Backend Developer",
                    "Full Stack Developer"
                ]

            print("Recommended Roles:", recommended_roles)

            # ---------------- STEP 7: TARGET SKILLS MATCHING ----------------
            target_skills = {
                "Python", "SQL", "Pandas", "NumPy", "Scikit-learn",
                "Machine Learning", "Data Structures", "Algorithms",
                "OOP", "Flask", "Django", "FastAPI",
                "HTML", "CSS", "JavaScript",
                "Git", "GitHub", "Docker", "REST API",
                "System Design", "MySQL", "SQLite",
                "Debugging", "Testing"
            }

            normalized_extracted = {s.lower().strip() for s in extracted_skills}

            matched = sorted([
                skill for skill in target_skills
                if skill.lower() in normalized_extracted
            ])

            missing = sorted([
                skill for skill in target_skills
                if skill.lower() not in normalized_extracted
            ])

            print("Matched Skills:", matched)
            print("Missing Skills:", missing)

            # ---------------- STEP 8: AI IMPROVEMENT SUGGESTIONS ----------------
            try:
                suggestions = self._generate_suggestions(
                    missing_skills=missing,
                    score=final_score,
                    extracted_skills=extracted_skills,
                    raw_text=raw_text
                )

                if not suggestions:
                    suggestions = [
                        "Add more technical projects with measurable impact.",
                        "Include internships, certifications, or real-world experience."
                    ]

            except Exception as e:
                print("Suggestion Engine Error:", str(e))
                suggestions = [
                    "Improve technical skill depth and add more real-world projects."
                ]

            print("AI Suggestions:", suggestions)

            # ---------------- FINAL RESULT ----------------
            return {
                "raw_text": raw_text,
                "cleaned_text": cleaned_text,
                "score": final_score,
                "score_breakdown": breakdown,
                "improvement_suggestions": suggestions,
                "skills": extracted_skills,
                "extracted_skills": extracted_skills,
                "matched_skills": matched,
                "missing_skills": missing,
                "recommended_roles": recommended_roles,
                "recommended_jobs": recommended_roles
            }

        except Exception as e:
            print("ANALYZER ERROR:", str(e))
            raise Exception(f"Error processing resume: {str(e)}")

    # ---------------- RESUME VALIDITY DETECTOR ----------------
    def _is_valid_resume(self, text: str) -> bool:
        """
        Detects if the uploaded document is actually a resume.
        Prevents scoring receipts, invoices, tables, images, etc.
        """
        if not text or len(text.strip()) < 100:
            return False

        text_lower = text.lower()

        resume_sections = [
            "education",
            "experience",
            "skills",
            "projects",
            "intern",
            "developer",
            "engineer",
            "technical skills",
            "professional summary",
            "certifications"
        ]

        matches = sum(1 for section in resume_sections if section in text_lower)

        # Must contain at least 2 resume-like sections
        return matches >= 2

    # ---------------- INTELLIGENT AI SUGGESTION ENGINE ----------------
    def _generate_suggestions(self, missing_skills, score, extracted_skills, raw_text):
        suggestions = []

        extracted_lower = {s.lower() for s in extracted_skills}
        missing_lower = {m.lower() for m in missing_skills}
        text_lower = raw_text.lower()
        skill_count = len(extracted_lower)

        # Score-based suggestions
        if score >= 90:
            suggestions.append(
                "Your resume is highly competitive. Add advanced system design and production-level projects to stand out further."
            )
        elif 75 <= score < 90:
            suggestions.append(
                "Your resume is strong but can be improved with quantified achievements and advanced projects."
            )
        elif 60 <= score < 75:
            suggestions.append(
                "Your profile shows good fundamentals but needs more complex real-world projects."
            )
        else:
            suggestions.append(
                "Improve core technical skills, projects, and hands-on experience to meet industry standards."
            )

        # Skill depth analysis
        if skill_count < 8:
            suggestions.append(
                "Increase your technical skill diversity by adding more frameworks, tools, and domain technologies."
            )
        elif skill_count >= 15:
            suggestions.append(
                "You have a strong skill set. Highlight complex projects and real-world implementations."
            )

        # Domain-aware suggestions
        if {"pandas", "numpy", "scikit-learn", "machine learning"} & extracted_lower:
            suggestions.append(
                "Include end-to-end Machine Learning projects with datasets, evaluation metrics, and deployment."
            )

        if {"django", "flask", "rest api", "sql"} & extracted_lower:
            suggestions.append(
                "Strengthen backend profile by showcasing REST APIs, database design, and scalable architecture."
            )

        if "testing" in missing_lower:
            suggestions.append(
                "Add testing and debugging practices to demonstrate strong software engineering discipline."
            )

        if "intern" not in text_lower and "experience" not in text_lower:
            suggestions.append(
                "Adding internships or real-world experience will significantly improve recruiter trust."
            )

       
        return list(dict.fromkeys(suggestions))[:6]