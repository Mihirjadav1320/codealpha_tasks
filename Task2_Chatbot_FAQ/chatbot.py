# ===== PART 1: IMPORTS =====
import nltk
import string
import numpy as np
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ===== PART 2: FAQ DATA =====
faqs = [
    {"question": "What is your return policy?",
     "answer": "You can return any product within 30 days of purchase."},
    
    {"question": "How do I track my order?",
     "answer": "Go to 'Track Order' section and enter your order ID."},
    
    {"question": "What payment methods do you accept?",
     "answer": "We accept credit cards, debit cards, UPI, and net banking."},
    
    {"question": "Do you offer free shipping?",
     "answer": "Yes! Free shipping on orders above Rs. 500."},
    
    {"question": "How can I contact customer support?",
     "answer": "Email us at support@example.com or call 1800-XXX-XXXX."},
    
    {"question": "Can I cancel my order?",
     "answer": "Yes, orders can be cancelled within 24 hours of placing them."},
    
    {"question": "How long does delivery take?",
     "answer": "Standard delivery takes 3-5 business days."},
    
    {"question": "Is my payment information secure?",
     "answer": "Yes, we use 256-bit SSL encryption for all transactions."},
]

print(f"✅ {len(faqs)} FAQs loaded!")

# ===== PART 3: PREPROCESS FUNCTION =====
def preprocess(text):
    text = text.lower()                          # lowercase karo
    tokens = word_tokenize(text)                 # words mein todo
    stop_words = set(stopwords.words('english')) # useless words
    tokens = [t for t in tokens 
              if t not in stop_words 
              and t not in string.punctuation]   # clean karo
    return " ".join(tokens)

# ===== PART 4: TF-IDF VECTORIZE =====
faq_questions = [preprocess(f["question"]) for f in faqs]
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(faq_questions)

print("✅ TF-IDF matrix ready!")

# ===== PART 5: MATCH FUNCTION =====
def get_best_answer(user_question, threshold=0.2):
    processed = preprocess(user_question)
    user_vec = vectorizer.transform([processed])
    scores = cosine_similarity(user_vec, tfidf_matrix).flatten()
    best_idx = scores.argmax()
    
    if scores[best_idx] < threshold:
        return "❌ Sorry, samajh nahi aaya. Thoda aur clear likho."
    
    return faqs[best_idx]["answer"]

