# FAQ AI Assistant - College Student Support Chatbot

An intelligent, modern, natural-language **FAQ Chatbot Web Application** built with **Python, Flask, NLTK, scikit-learn, SQLite, and Bootstrap 5**.

This chatbot allows university students to ask questions in free-form natural language and instantly receive accurate answers retrieved from a predefined knowledge base using **TF-IDF Vectorization** and **Cosine Similarity**.

---

## 🌟 Features

- 🤖 **Natural Language Understanding**: Free-text query matching using NLTK preprocessing and TF-IDF.
- 📐 **Cosine Similarity Engine**: Mathematical vector comparison with a confidence threshold (`0.35` / 35%).
- 🛡️ **Polite Fallback System**: Automatically handles out-of-domain or low-confidence queries without hallucinating.
- 🔐 **Complete Authentication**: User Registration, Login, Session Management, and Role-Based Control (Student vs. Admin).
- 💬 **Interactive Chat Dashboard**: Modern SaaS-style chat interface with typing animation, user/bot bubbles, and confidence score indicators.
- 📜 **Chat History Tracking**: Logged-in users can view past queries, search history live, or clear their log.
- 🛠️ **Admin Knowledge Base Management**: Admin dashboard to Add, Edit, Delete, and Search FAQs with real-time TF-IDF engine retraining.
- 📱 **Fully Responsive UI**: Modern Bootstrap 5 layout optimized for mobile, tablet, and desktop screens.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, Flask
- **NLP & Machine Learning**: NLTK (Tokenization, Lemmatization, Stop-word removal), scikit-learn (`TfidfVectorizer`, `cosine_similarity`), NumPy
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5, FontAwesome 6
- **Security**: Werkzeug password hashing (`pbkdf2:sha256`) & Flask sessions

---

## 🧠 How the NLP System Works

### 1. Preprocessing Pipeline (`nlp/preprocessing.py`)
Whenever text is processed (either FAQ questions during training or user queries during inference):
1. **Lowercasing**: Normalizes casing (e.g. `"Library"` &rarr; `"library"`).
2. **Special Character Stripping**: Removes punctuation and non-alphanumeric symbols using Regular Expressions.
3. **Tokenization**: Splits text into individual words using NLTK `word_tokenize`.
4. **Stop-Word Removal**: Filters out common non-informative English words (e.g., `"what"`, `"is"`, `"the"`).
5. **Lemmatization**: Reduces words to their morphological base form using NLTK `WordNetLemmatizer` (e.g., `"timings"` &rarr; `"time"`, `"applied"` &rarr; `"apply"`).

### 2. TF-IDF Vectorization
- **Term Frequency (TF)**: Measures how frequently a word occurs in a document/question.
- **Inverse Document Frequency (IDF)**: Measures how important a word is across all 30+ FAQ questions by penalizing words that appear everywhere.
- `TfidfVectorizer` transforms every preprocessed FAQ question into an $N$-dimensional numerical vector in a sparse matrix.

### 3. Cosine Similarity Calculation
When a student types a question, it is vectorized using the trained TF-IDF model. The cosine of the angle $\theta$ between the user's question vector $\vec{U}$ and each FAQ question vector $\vec{F_i}$ is calculated:

$$\text{Cosine Similarity} = \cos(\theta) = \frac{\vec{U} \cdot \vec{F_i}}{\|\vec{U}\| \|\vec{F_i}\|}$$

- A score of **1.0** indicates identical vector directions (exact semantic match).
- A score of **0.0** indicates orthogonal vectors (no common keywords).

### 4. Similarity Threshold
- If $\text{Max Similarity} \ge 0.35$, the application returns the corresponding FAQ answer along with the match confidence percentage.
- If $\text{Max Similarity} < 0.35$, the bot responds with a polite fallback message asking the user to rephrase or contact administration.

---

## 📂 Project Structure

```
faq_chatbot/
├── app.py                     # Main Flask application entrypoint & REST endpoints
├── requirements.txt           # Python dependencies
├── README.md                  # Comprehensive documentation
├── .gitignore                 # Git ignore configuration
├── data/
│   └── faqs.json              # Initial seed dataset of 32 student support FAQs
├── database/
│   ├── chatbot.db             # SQLite database (auto-generated on first run)
│   └── db_helper.py           # SQLite connection & database operations
├── nlp/
│   └── preprocessing.py       # NLTK cleaning, tokenization, lemmatization
├── chatbot/
│   └── similarity.py          # TF-IDF & Cosine Similarity engine
├── templates/
│   ├── base.html              # Base layout template
│   ├── index.html             # Landing page
│   ├── login.html             # User login page
│   ├── register.html          # User registration page
│   ├── chat.html              # Chatbot dashboard
│   ├── history.html           # User chat history page
│   ├── admin_faqs.html        # Admin FAQ management (CRUD) page
│   ├── 404.html               # 404 Error page
│   └── 500.html               # 500 Error page
└── static/
    ├── css/
    │   └── style.css          # Modern custom CSS styling
    ├── js/
    │   └── app.js             # AJAX chat engine & UI interactivity
    └── images/
```

---

## 🚀 Installation & Setup Guide

### 1. Prerequisites
Ensure you have **Python 3.8+** installed on your system.

### 2. Clone / Open Project Directory
Navigate to the project folder in your terminal:
```bash
cd c:\Users\riya1\OneDrive\Desktop\faq_chatbot
```

### 3. Install Dependencies
Run the following command to install required packages:
```bash
pip install -r requirements.txt
```

*(Note: NLTK resources `punkt`, `stopwords`, `wordnet`, and `omw-1.4` will automatically download when the app starts).*

---

## ▶️ Running the Application

Execute the main Flask application:
```bash
python app.py
```

Open your web browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🔑 Demo Credentials

| Role | Email | Password | Access Rights |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@university.edu` | `admin123` | Chat, History, Add/Edit/Delete FAQs |
| **Student** | `student@university.edu` | `student123` | Chat, History |

*You can also register a new account anytime via the `/register` page.*

---

## 🧪 Sample Questions to Test

Test the NLP engine's capability with different variations of the same underlying question:

### Library Hours
- **Stored FAQ**: *"What are the library timings?"*
- **Test Query 1**: `"When is the library open?"`
- **Test Query 2**: `"What time does the library close?"`
- **Test Query 3**: `"Tell me library hours"`

### Fee Payment
- **Stored FAQ**: *"How can I pay my college fees?"*
- **Test Query 1**: `"Where can I clear my semester fees?"`
- **Test Query 2**: `"Can I pay fees online?"`

### Out-of-Domain / Low-Confidence Test
- **Test Query**: `"How do I bake a chocolate cake?"`
- **Expected Outcome**: Triggers threshold fallback response (< 35% similarity).

---

## 🔮 Future Improvements

- 🎙️ Speech-to-Text input for voice queries.
- 🌐 Multi-language support (NLTK translation).
- 📊 Admin Analytics Dashboard showing most frequently asked questions.
- ⚡ Integration with Transformer embeddings (Sentence-BERT) for deeper semantic understanding.
