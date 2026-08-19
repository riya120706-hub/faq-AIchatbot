import re
import string
import nltk

# Ensure required NLTK resources are downloaded
def download_nltk_deps():
    resources = ['punkt', 'stopwords', 'wordnet', 'omw-1.4', 'punkt_tab']
    for res in resources:
        try:
            nltk.download(res, quiet=True)
        except Exception as e:
            print(f"Notice: Failed to auto-download {res}: {e}")

download_nltk_deps()

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

try:
    stop_words = set(stopwords.words('english'))
except Exception:
    stop_words = set()

def preprocess_text(text: str) -> str:
    """
    NLP Preprocessing Pipeline:
    1. Lowercase text
    2. Remove punctuation and special characters
    3. Tokenize into words
    4. Remove stop words
    5. Lemmatize tokens
    6. Rejoin into clean preprocessed text string
    """
    if not text or not isinstance(text, str):
        return ""

    # 1. Lowercasing
    text = text.lower()

    # 2. Punctuation & Special Character Removal
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)

    # 3. Tokenization
    try:
        tokens = word_tokenize(text)
    except Exception:
        tokens = text.split()

    # 4 & 5. Stop-word removal and Lemmatization
    cleaned_tokens = []
    for token in tokens:
        token = token.strip()
        if token and token not in stop_words and len(token) > 1:
            lemmatized = lemmatizer.lemmatize(token)
            cleaned_tokens.append(lemmatized)

    return " ".join(cleaned_tokens)
