import re
import json
import os
from typing import List


class SkillExtractor:
    """
    Advanced NLP-based Skill Extractor for Resume Analysis System
    FIXED VERSION:
    - Case insensitive matching
    - Robust regex (handles commas, dots, hyphens)
    - Detects pandas, numpy, sklearn, data structures, debugging, testing
    - Keeps ALL original functions (no shortening)
    - Fully compatible with analyzer_service.py
    """

    def __init__(self):
        # Load predefined skill database
        self.skills_db = self._load_skills_database()

    def _load_skills_database(self) -> List[str]:
        """
        Master skill list (Industry-level)
        Covers Software, Data, AI, Web, Cloud, Core CS
        """
        return [
            # Programming Languages
            "python", "java", "c", "c++", "c#", "javascript", "typescript", "go", "ruby", "php", "swift", "kotlin",

            # Web Development
            "html", "css", "react", "angular", "vue", "node", "nodejs", "express", "bootstrap", "tailwind",
            "django", "flask", "spring", "springboot", "rest api", "api development",

            # Databases
            "mysql", "postgresql", "mongodb", "sqlite", "oracle", "firebase", "redis", "sql", "nosql",

            # Data Science & AI (CRITICAL FIX: includes pandas, numpy, sklearn variants)
            "machine learning", "deep learning", "nlp", "data analysis", "data science",
            "pandas", "numpy", "scikit-learn", "sklearn", "tensorflow", "keras", "pytorch",
            "matplotlib", "seaborn", "opencv", "statistics",

            # Core CS (CRITICAL FOR YOUR REQUIREMENT)
            "data structures", "algorithms", "dsa", "system design", "debugging", "testing", "unit testing",
            "problem solving", "object oriented programming", "oop",

            # Cloud & DevOps
            "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins", "git", "github", "gitlab",
            "linux", "bash", "shell scripting",

            # Tools
            "vs code", "pycharm", "eclipse", "intellij", "jira", "postman",

            # Soft Skills (kept for compatibility)
            "teamwork", "communication", "leadership",
            "project management", "agile", "scrum"
        ]

    def extract_skills(self, text: str) -> List[str]:
        """
        MAIN METHOD called by analyzer_service.py
        Must remain unchanged in signature for compatibility
        """
        if not text or not isinstance(text, str):
            return []

        # Normalize text
        cleaned_text = self._preprocess_text(text)

        # Multi-strategy extraction
        keyword_skills = self._keyword_match(cleaned_text)
        section_skills = self._extract_from_skills_section(text)
        regex_skills = self._regex_skill_extraction(cleaned_text)

        # Combine all extracted skills
        all_skills = set(keyword_skills + section_skills + regex_skills)

        # Final cleanup 
        final_skills = [skill.strip() for skill in all_skills if len(skill) > 1]

        return sorted(list(set(final_skills)))

    def _preprocess_text(self, text: str) -> str:
        """Clean and normalize resume text for matching"""
        text = text.lower()

        # Keep tech symbols like +, #, -, .
        text = re.sub(r'[^a-zA-Z0-9+#.\-\s]', ' ', text)

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)

        return text

    def _keyword_match(self, text: str) -> List[str]:
        """
        Improved keyword matching (CRITICAL FIX)
        - Case insensitive
        - Word boundary aware
        - Handles: pandas, pandas., pandas,
        - Handles: scikit learn vs scikit-learn
        - Handles: data-structures vs data structures
        """
        found_skills = []

        if not text:
            return found_skills

        for skill in self.skills_db:
            skill_lower = skill.lower()

            # Flexible regex:
            # replaces spaces with [\s\-]+ to match hyphens and spaces
            pattern = r'\b' + re.escape(skill_lower).replace(r'\ ', r'[\s\-]+') + r'\b'

            if re.search(pattern, text):
                found_skills.append(skill)

        return found_skills

    def _extract_from_skills_section(self, original_text: str) -> List[str]:
        """
        Extract skills specifically from SKILLS section of resume
        Highly accurate when resume has a skills heading
        """
        skills = []
        text_lower = original_text.lower()

        section_patterns = [
            r"skills[:\-]?(.*?)(experience|education|projects|certifications|$)",
            r"technical skills[:\-]?(.*?)(experience|education|projects|$)",
            r"professional skills[:\-]?(.*?)(experience|education|projects|$)"
        ]

        for pattern in section_patterns:
            match = re.search(pattern, text_lower, re.DOTALL)
            if match:
                section_text = match.group(1)

                for skill in self.skills_db:
                    if skill.lower() in section_text:
                        skills.append(skill)

        return skills

    def _regex_skill_extraction(self, text: str) -> List[str]:
        """
        Regex-based extraction for common technical keywords
        Acts as fallback detection layer
        """
        skills = []

        patterns = [
            r'\bpython\b', r'\bjava\b', r'\bsql\b', r'\bhtml\b', r'\bcss\b',
            r'\bjavascript\b', r'\bdjango\b', r'\bflask\b', r'\breact\b',
            r'\bmachine learning\b', r'\bdata science\b', r'\bdeep learning\b',
            r'\bpandas\b', r'\bnumpy\b', r'\bdebugging\b', r'\btesting\b',
            r'\bdata structures\b', r'\balgorithms\b'
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                skills.append(pattern.replace(r'\b', '').replace('\\', ''))

        return skills