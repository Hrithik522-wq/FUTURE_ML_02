# Support Ticket Intelligence System

A professional, end-to-end Machine Learning pipeline and web dashboard for automated support ticket classification and prioritization. This system combines **Natural Language Processing (NLP)** with a **Hybrid AI + Keyword Engine** to ensure high accuracy and business-ready reliability.

---

## 🚀 Key Features

- **Hybrid Classification Engine**: Combines a tuned `LinearSVC` model with a rule-based keyword engine for mission-critical routing (e.g., login or billing issues).
- **Intelligent Prioritization**: Automatically predicts ticket urgency (Low, Medium, High) based on subject and description context.
- **Advanced NLP Pipeline**:
  - Semantic text cleaning (lemmatization, stopword removal).
  - TF-IDF feature extraction (Unigrams + Bigrams).
  - Multi-target prediction using optimized SVC pipelines.
- **Interactive Dashboard**: A modern, animated web interface to analyze tickets in real-time.
- **Production-Ready API**: FastAPI backend with CORS support, no-cache static serving, and normalized business labels.

---

## 🏗️ Project Structure

- `server.py`: FastAPI application serving the API and the frontend dashboard.
- `src/train_model.py`: The core ML pipeline (Preprocessing -> Tuning -> Evaluation -> Export).
- `src/utils.py`: Utility library for text cleaning, keyword rules, and output normalization.
- `frontend/`: Modern web dashboard (HTML, CSS, JS).
- `models/`: Trained model artifacts (`.joblib`) and performance metrics.
- `data/`: Dataset storage for training and testing.
- `output/`: Visualizations, confusion matrices, and classification reports.

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.10 or higher
- A virtual environment (recommended)

### Quick Start
1. **Clone the repository** and navigate to the project root.
2. **Setup Environment**:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

---

## 🏁 How to Run

### Windows One-Click (Recommended)
Simply run the **`run.bat`** script. The intelligent launcher will:
- Detect and prioritize your virtual environment.
- Check for port conflicts and offer to resolve them.
- Validate your workspace and missing directories.
- Launch the API server and automatically open the dashboard in your browser.

**To retrain models**, run:
```batch
run.bat train
```

### Manual Execution
If you prefer the command line:
1. **Train**: `python -m src.train_model`
2. **Server**: `python server.py`
3. **Access**: Open `http://localhost:8000` in your browser.

---

## 📊 Deliverables & Monitoring

After running the training pipeline, the system generates:
- **Model Artifacts**: `tfidf_vectorizer.joblib`, `category_model.joblib`, `priority_model.joblib`.
- **Metrics**: `metrics.json` containing accuracy, precision, and recall scores.
- **Insights**: Detailed confusion matrices and classification reports in the `output/` folder to help debug model performance.

---

## ⚖️ Normalization Logic
The system maps technical model outputs to business-facing labels:
- **Categories**: Billing, Technical Issue, Account, General Query.
- **Priorities**: High (for Critical/High), Medium, Low.
