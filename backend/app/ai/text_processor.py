import re
import math
from typing import List, Dict, Optional
from collections import Counter
from app.core.config import settings

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class TextProcessor:
    """
    NLP Text Processing engine providing text sanitation, tokenization,
    and TF-IDF cosine similarity calculations.
    """

    # Common English stop words for lightweight pure-python fallback
    STOP_WORDS = {
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
        "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
        "below", "between", "both", "but", "by", "can", "cannot", "could", "couldn't",
        "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
        "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
        "have", "haven't", "having", "he", "her", "here", "hers", "herself", "him",
        "himself", "his", "how", "i", "if", "in", "into", "is", "isn't", "it", "it's",
        "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself",
        "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought",
        "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
        "should", "shouldn't", "so", "some", "such", "than", "that", "the", "their",
        "theirs", "them", "themselves", "then", "there", "these", "they", "this",
        "those", "through", "to", "too", "under", "until", "up", "very", "was",
        "wasn't", "we", "were", "weren't", "what", "when", "where", "which", "while",
        "who", "whom", "why", "with", "won't", "would", "wouldn't", "you", "your",
        "yours", "yourself", "yourselves"
    }

    def clean_text(self, text: Optional[str]) -> str:
        """
        Normalize input text by removing control characters, excess whitespace,
        and restricting to configured maximum safe length.
        """
        if not text or not isinstance(text, str):
            return ""

        # Remove null bytes and non-printable control characters (except newline and tab)
        cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

        # Normalize diverse newline representations
        cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")

        # Replace excessive whitespace while preserving paragraph structure
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)

        # Truncate to maximum configured length
        max_len = getattr(settings, "AI_MAX_TEXT_LENGTH", 50000)
        return cleaned[:max_len].strip()

    def tokenize(self, text: str, remove_stopwords: bool = True) -> List[str]:
        """
        Extract alphanumeric word tokens from cleaned text.
        """
        clean = self.clean_text(text).lower()
        # Find words including technical symbols like c++, c#, .net
        tokens = re.findall(r"\b[a-z0-9+#.-]+\b", clean)
        if remove_stopwords:
            tokens = [t for t in tokens if t not in self.STOP_WORDS and len(t) > 1]
        return tokens

    def compute_cosine_similarity(self, text_a: str, text_b: str) -> float:
        """
        Calculate cosine similarity between two text passages.
        Returns a float strictly between 0.0 and 1.0.
        """
        clean_a = self.clean_text(text_a)
        clean_b = self.clean_text(text_b)

        if not clean_a or not clean_b:
            return 0.0

        if clean_a.strip().lower() == clean_b.strip().lower():
            return 1.0

        if SKLEARN_AVAILABLE:
            try:
                vectorizer = TfidfVectorizer(
                    stop_words="english",
                    ngram_range=(1, 2),
                    max_features=5000,
                )
                tfidf_matrix = vectorizer.fit_transform([clean_a, clean_b])
                sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
                return max(0.0, min(1.0, float(sim)))
            except Exception:
                # Fallback to pure-Python TF-IDF below if sklearn errors out on input
                pass

        return self._pure_python_cosine_similarity(clean_a, clean_b)

    def _pure_python_cosine_similarity(self, text_a: str, text_b: str) -> float:
        """
        Pure-Python fallback for TF-IDF cosine similarity.
        Guarantees zero-dependency reliability and deterministic calculation.
        """
        tokens_a = self.tokenize(text_a, remove_stopwords=True)
        tokens_b = self.tokenize(text_b, remove_stopwords=True)

        if not tokens_a or not tokens_b:
            return 0.0

        counts_a = Counter(tokens_a)
        counts_b = Counter(tokens_b)

        # Build vocabulary
        all_terms = set(counts_a.keys()).union(set(counts_b.keys()))

        # Document frequencies (in a corpus of 2 documents)
        N = 2
        df = {term: (1 if term in counts_a else 0) + (1 if term in counts_b else 0) for term in all_terms}

        # Calculate TF-IDF vectors
        len_a = len(tokens_a)
        len_b = len(tokens_b)

        vec_a: Dict[str, float] = {}
        vec_b: Dict[str, float] = {}

        for term in all_terms:
            idf = math.log((N + 1) / (df[term] + 1)) + 1.0
            tf_a = counts_a.get(term, 0) / len_a if len_a > 0 else 0
            tf_b = counts_b.get(term, 0) / len_b if len_b > 0 else 0
            vec_a[term] = tf_a * idf
            vec_b[term] = tf_b * idf

        # Dot product
        dot = sum(vec_a[t] * vec_b[t] for t in all_terms)

        # Norms
        norm_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
        norm_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0

        sim = dot / (norm_a * norm_b)
        return max(0.0, min(1.0, float(sim)))


text_processor = TextProcessor()
