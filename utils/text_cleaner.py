import re
import spacy
import nltk
from nltk.corpus import stopwords


class TextCleaner:
    """
    Advanced Text Cleaner for Resume NLP Processing
    Features:
    - Lowercasing
    - Stopword removal
    - Lemmatization (spaCy)
    - Special character cleaning
    - Email & URL removal
    - Whitespace normalization
    """

    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise OSError(
                "spaCy model not found. Run: python -m spacy download en_core_web_sm"
            )

        # Ensure NLTK stopwords are available
        try:
            self.stop_words = set(stopwords.words('english'))
        except LookupError:
            nltk.download('stopwords')
            # Fallback stopwords
            self.stop_words = {
                'i','me','my','myself','we','our','ours','ourselves','you','your','yours',
                'yourself','yourselves','he','him','his','himself','she','her','hers',
                'herself','it','its','itself','they','them','their','theirs','themselves',
                'what','which','who','whom','this','that','these','those','am','is','are',
                'was','were','be','been','being','have','has','had','having','do','does',
                'did','doing','a','an','the','and','but','if','or','because','as','until',
                'while','of','at','by','for','with','about','against','between','into',
                'through','during','before','after','above','below','to','from','up','down',
                'in','out','on','off','over','under','again','further','then','once','here',
                'there','when','where','why','how','all','any','both','each','few','more',
                'most','other','some','such','no','nor','not','only','own','same','so',
                'than','too','very','can','will','just','don','should','now'
            }

    def clean(self, text: str) -> str:
        """Main method to clean raw resume text for NLP pipeline."""
        if not text:
            return ""

        # Step 1: Lowercase
        text = text.lower()

        # Step 2: Remove emails
        text = self._remove_emails(text)

        # Step 3: Remove URLs
        text = self._remove_urls(text)

        # Step 4: Remove special characters & numbers
        text = self._remove_special_characters(text)

        # Step 5: Normalize whitespace
        text = self._normalize_whitespace(text)

        # Step 6: Lemmatization + stopword removal
        text = self._normalize_whitespace(text)

        return text.strip()
    def _remove_emails(self, text: str) -> str:
        """Removes email addresses from text"""
        email_pattern = r'\S+@\S+'
        return re.sub(email_pattern, ' ', text)

    def _remove_urls(self, text: str) -> str:
        """Removes URLs from text"""
        url_pattern = r'http\S+|www\S+|https\S+'
        return re.sub(url_pattern, ' ', text)

    def _remove_special_characters(self, text: str) -> str:
        """
        Removes unwanted special characters but keeps useful tech terms
        """
        # Keep alphabets, spaces, and +/# for skills like C++, C#
        text = re.sub(r'[^a-zA-Z+#\s]', ' ', text)
        return text

    def _normalize_whitespace(self, text: str) -> str:
        """Removes extra spaces and line breaks"""
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _lemmatize_and_remove_stopwords(self, text: str) -> str:
        """
        Uses spaCy for:
        - Lemmatization (running → run)
        - Stopword removal (the, is, and, etc.)
        """
        doc = self.nlp(text)
        cleaned_tokens = []

        for token in doc:
            # Skip stopwords, punctuation, and very short tokens
            if (
                token.text not in self.stop_words
                and not token.is_punct
                and len(token.text) > 2
            ):
                # Use lemma for better NLP accuracy
                cleaned_tokens.append(token.lemma_)

        return " ".join(cleaned_tokens)

    def basic_clean(self, text: str) -> str:
        """
        Lightweight cleaning (faster alternative)
        Use if you want quicker processing instead of full NLP cleaning.
        """
        if not text:
            return ""

        text = text.lower()
        text = re.sub(r'\S+@\S+', ' ', text)  # remove emails
        text = re.sub(r'http\S+|www\S+', ' ', text)  # remove URLs
        text = re.sub(r'[^a-zA-Z+#\s]', ' ', text)  # remove special chars
        text = re.sub(r'\s+', ' ', text)  # normalize spaces

        return text.strip()