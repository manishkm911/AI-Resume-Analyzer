import os
import pdfplumber


class ResumeParser:
    """
    Advanced Resume Parser
    Supports:
    - PDF text extraction (multi-page)
    - Clean structured extraction
    - Error handling for corrupted files
    - Scalable for future DOCX support
    """

    def __init__(self):
        pass

    def extract_text(self, file_path: str) -> str:
        """
        Main method to extract text from resume file.
        Currently supports PDF files.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError("Resume file not found.")

        file_extension = file_path.split('.')[-1].lower()

        if file_extension == 'pdf':
            return self._extract_from_pdf(file_path)
        else:
            raise ValueError("Unsupported file format. Only PDF is allowed.")

    def _extract_from_pdf(self, file_path: str) -> str:
        """
        Extracts text from PDF using pdfplumber.
        Handles multi-page resumes and formatting issues.
        """
        extracted_text = []

        try:
            with pdfplumber.open(file_path) as pdf:
                if len(pdf.pages) == 0:
                    raise ValueError("PDF contains no pages.")

                for page_number, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text()

                    if page_text:
                        cleaned_page_text = self._clean_page_text(page_text)
                        extracted_text.append(cleaned_page_text)
                    else:
                        # If a page has no extractable text, skip gracefully
                        continue

        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

        final_text = "\n".join(extracted_text).strip()

        if not final_text:
            raise ValueError("No readable text found in the resume.")

        return final_text

    def _clean_page_text(self, text: str) -> str:
        """
        Cleans raw page text:
        - Removes extra spaces
        - Fixes broken line spacing
        - Normalizes text for NLP processing
        """
        if not text:
            return ""

        # Remove excessive whitespace
        text = " ".join(text.split())

        # Normalize line breaks
        text = text.replace("\n", " ").replace("\r", " ")

        # Remove non-ASCII characters 
        text = text.encode("ascii", errors="ignore").decode()

        return text

    def extract_metadata(self, text: str) -> dict:
        """
        (Advanced Feature)
        Extracts basic metadata from resume text like:
        - Email
        - Phone (basic detection)
        """
        import re

        email_pattern = r"[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+"
        phone_pattern = r"\+?\d[\d\s\-]{8,15}"

        emails = re.findall(email_pattern, text)
        phones = re.findall(phone_pattern, text)

        return {
            "emails": list(set(emails)),
            "phones": list(set(phones))
        }