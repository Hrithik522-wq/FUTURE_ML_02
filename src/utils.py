import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

def clean_text(text):
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    words = text.split()
    stop_words = set(stopwords.words('english'))
    words = [w for w in words if w not in stop_words]
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(w) for w in words]

    return " ".join(words)

def keyword_classifier(text):
    text = text.lower()
    
    keywords = {
        'Account access': ['password', 'login', 'lockout', 'access', 'account', 'sign in', 'reset'],
        'Refund request': ['refund', 'money back', 'return', 'cancel subscription', 'reimbursement'],
        'Billing inquiry': ['payment', 'invoice', 'charge', 'billing', 'credit card', 'pay', 'transaction'],
        'Technical issue': ['error', 'crash', 'bug', 'slow', 'freeze', 'technical', 'not working', 'broken'],
        'General inquiry': ['question', 'how to', 'information', 'help', 'details', 'query'],
    }
    
    for category, keys in keywords.items():
        if any(key in text for key in keys):
            return category

    return None

def normalize_category(category):
    if not isinstance(category, str):
        return "General Query"

    return category.strip().title()

def normalize_priority(priority):
    if not isinstance(priority, str):
        return "Medium"

    value = priority.strip().lower()
    mapping = {
        "critical": "High",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
    }
    return mapping.get(value, "Medium")
