import re


class ResumeScorer:
    """
    Advanced Resume Scoring Engine
    Scores resume based on:
    - Skills match
    - Projects presence
    - Experience keywords
    - Education detection
    - Resume length & structure
    """

    def __init__(self):
        # High-value technical skills list 
        self.high_value_skills = {
            "python", "java", "c++", "sql", "machine learning",
            "deep learning", "data analysis", "flask", "django",
            "react", "node", "nlp", "tensorflow", "pytorch",
            "html", "css", "javascript", "mysql", "mongodb",
            "aws", "docker", "kubernetes", "api", "git"
        }

        self.project_keywords = [
            "project", "projects", "developed", "built",
            "implemented", "designed", "created"
        ]

        self.experience_keywords = [
            "experience", "internship", "intern", "work experience",
            "employment", "role", "company"
        ]

        self.education_keywords = [
            "bachelor", "master", "b.e", "b.tech", "m.tech",
            "degree", "university", "college", "education"
        ]

    def calculate_score(self, cleaned_text: str, extracted_skills: list) -> dict:
        """
        Calculates final resume score out of 100
        Returns detailed scoring breakdown
        """
        if not cleaned_text:
            return self._empty_score_response()

        text_lower = cleaned_text.lower()

        # Individual scoring components
        skills_score = self._score_skills(extracted_skills)
        project_score = self._score_projects(text_lower)
        experience_score = self._score_experience(text_lower)
        education_score = self._score_education(text_lower)
        structure_score = self._score_structure(cleaned_text)

        # Weighted scoring
        final_score = (
            (skills_score * 0.40) +
            (project_score * 0.20) +
            (experience_score * 0.20) +
            (education_score * 0.10) +
            (structure_score * 0.10)
        )

        final_score = round(min(final_score, 100), 2)

        return {
            "final_score": final_score,
            "breakdown": {
                "skills": skills_score,
                "projects": project_score,
                "experience": experience_score,
                "education": education_score,
                "structure": structure_score
            }
        }

    def _score_skills(self, extracted_skills: list) -> float:
        """
        Scores based on number and quality of skills detected
        Max: 100
        """
        if not extracted_skills:
            return 20.0  # minimal baseline

        skills_lower = {skill.lower() for skill in extracted_skills}
        matched_high_value = skills_lower.intersection(self.high_value_skills)

        # Base score from skill count
        skill_count_score = min(len(skills_lower) * 5, 60)

        # Bonus for high-value technical skills
        high_value_bonus = len(matched_high_value) * 5

        total_skill_score = skill_count_score + high_value_bonus
        return min(total_skill_score, 100)

    def _score_projects(self, text: str) -> float:
        """
        Detects presence of projects section or project keywords
        """
        project_matches = sum(
            1 for keyword in self.project_keywords if keyword in text
        )

        if project_matches == 0:
            return 30.0
        elif project_matches == 1:
            return 60.0
        elif project_matches >= 2:
            return 90.0
        return 50.0

    def _score_experience(self, text: str) -> float:
        """
        Detects internships, work experience, or job roles
        """
        experience_matches = sum(
            1 for keyword in self.experience_keywords if keyword in text
        )

        if experience_matches == 0:
            return 25.0
        elif experience_matches == 1:
            return 55.0
        elif experience_matches >= 2:
            return 85.0
        return 40.0

    def _score_education(self, text: str) -> float:
        """
        Detects education qualifications in resume
        """
        education_matches = sum(
            1 for keyword in self.education_keywords if keyword in text
        )

        if education_matches == 0:
            return 30.0
        elif education_matches == 1:
            return 70.0
        elif education_matches >= 2:
            return 95.0
        return 50.0

    def _score_structure(self, text: str) -> float:
        """
        Scores resume structure based on:
        - Length
        - Section richness
        - Formatting density
        """
        word_count = len(text.split())

        if word_count < 100:
            return 40.0
        elif 100 <= word_count < 300:
            return 70.0
        elif 300 <= word_count < 800:
            return 90.0
        else:
            return 80.0  # overly long resumes slightly penalized

    def _empty_score_response(self) -> dict:
        """
        Default score response if resume text is empty
        """
        return {
            "final_score": 0.0,
            "breakdown": {
                "skills": 0.0,
                "projects": 0.0,
                "experience": 0.0,
                "education": 0.0,
                "structure": 0.0
            }
        }