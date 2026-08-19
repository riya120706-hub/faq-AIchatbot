import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nlp.preprocessing import preprocess_text
from database.db_helper import get_all_faqs

DEFAULT_FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't find a relevant answer to your question. "
    "Please try asking in a different way or contact the college administration."
)

class FAQEngine:
    def __init__(self, confidence_threshold=0.35):
        self.confidence_threshold = confidence_threshold
        self.vectorizer = None
        self.faq_matrix = None
        self.faqs = []
        self.preprocessed_questions = []

    def reload(self):
        """Fetches all FAQs from database and retrains the TF-IDF model."""
        raw_faqs = get_all_faqs()
        self.faqs = [dict(faq) for faq in raw_faqs]
        
        if not self.faqs:
            self.vectorizer = None
            self.faq_matrix = None
            self.preprocessed_questions = []
            return

        self.preprocessed_questions = [
            preprocess_text(faq["question"]) for faq in self.faqs
        ]

        # Use custom preprocessed text in TfidfVectorizer
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), # Uni-grams and Bi-grams for better context matching
            sublinear_tf=True
        )
        
        # Fit and transform FAQ questions
        try:
            self.faq_matrix = self.vectorizer.fit_transform(self.preprocessed_questions)
        except ValueError: # Edge case if all preprocessed texts are empty
            self.faq_matrix = None

    def get_answer(self, user_question: str):
        """
        Receives user question, preprocesses it, calculates Cosine Similarity,
        and returns matching FAQ details or fallback response.
        """
        if not user_question or not user_question.strip():
            return {
                "answer": "Please type a question so I can assist you.",
                "confidence": 0.0,
                "matched_question": None,
                "faq_id": None,
                "is_fallback": True
            }

        # If engine has no FAQs or matrix is uninitialized
        if self.faq_matrix is None or not self.faqs:
            self.reload()

        if self.faq_matrix is None or not self.faqs:
            return {
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "confidence": 0.0,
                "matched_question": None,
                "faq_id": None,
                "is_fallback": True
            }

        # 1. Preprocess user query
        preprocessed_query = preprocess_text(user_question)

        # Fallback if preprocessing resulted in empty string (e.g. only symbols or stop words)
        if not preprocessed_query.strip():
            # Try raw lowercase text as backup before giving up
            preprocessed_query = user_question.lower()

        # 2. Vectorize user query
        try:
            query_vector = self.vectorizer.transform([preprocessed_query])
        except Exception:
            return {
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "confidence": 0.0,
                "matched_question": None,
                "faq_id": None,
                "is_fallback": True
            }

        # 3. Calculate Cosine Similarity
        similarities = cosine_similarity(query_vector, self.faq_matrix).flatten()

        if len(similarities) == 0:
            return {
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "confidence": 0.0,
                "matched_question": None,
                "faq_id": None,
                "is_fallback": True
            }

        # 4. Find highest similarity score and index
        best_idx = int(np.argmax(similarities))
        best_score = float(similarities[best_idx])

        # Round confidence score to 4 decimal places
        best_score = round(best_score, 4)

        # 5. Threshold comparison
        if best_score >= self.confidence_threshold:
            matched_faq = self.faqs[best_idx]
            return {
                "answer": matched_faq["answer"],
                "confidence": best_score,
                "matched_question": matched_faq["question"],
                "category": matched_faq.get("category", "General"),
                "faq_id": matched_faq["id"],
                "is_fallback": False
            }
        else:
            return {
                "answer": DEFAULT_FALLBACK_MESSAGE,
                "confidence": best_score,
                "matched_question": self.faqs[best_idx]["question"],
                "faq_id": self.faqs[best_idx]["id"],
                "is_fallback": True
            }

# Instantiate global chatbot engine
faq_engine = FAQEngine(confidence_threshold=0.35)
