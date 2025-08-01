
# RedditScamsScrapping

RedditScamsScrapping is a pipeline for classifying, analyzing, and extracting scam-related content from Reddit posts. It combines traditional machine learning, deep learning (BERT/Roberta), and large language models (LLMs) to identify scam communication channels and extract scam message content. The project includes data collection, preprocessing, OCR extraction, and model evaluation.

---

## File Descriptions

### `data_tokenizing.py`
Handles text normalization and Reddit formatting cleanup. Provides functions for scraping Reddit posts, extracting text from images using Tesseract OCR, and creating CSV datasets for downstream analysis.

### `data_processing.ipynb`
Demonstrates basic preprocessing and classification of text data. Includes a simple keyword-based classifier to identify communication channels (email, SMS, etc.) and combines body and image text for analysis.

### `spam_type_model.ipynb`
Implements traditional machine learning models (Naive Bayes, Logistic Regression, SVM, Random Forest, etc.) for classifying scam communication types. Handles text preprocessing, feature extraction, and model evaluation (accuracy, precision, recall, F1).

### `spam_type_model_bert.ipynb`
Uses BERT/Roberta-based deep learning models for sequence classification. Includes label encoding, tokenization, dataset balancing, and evaluation metrics. Trains and saves transformer models for scam classification.

### `test_model.ipynb`
End-to-end pipeline for classifying Reddit scam posts using an LLM (Ollama) and a BERT model.
- Prompts the LLM to classify posts as "Direct Communication" or "Non-direct Communication".
- For "Direct Communication" posts, runs a BERT model to further classify as "Email" or "Instant Messaging".
- Extracts scam message content using a strict extractor prompt.
- Computes and prints overall and model-specific metrics (accuracy, precision, recall, F1, confusion matrix).

### Data Files
- `scam_posts.csv`, `All post coding (Reddit scams).csv`, `spam2.csv`, etc.:  
  Datasets containing Reddit posts, scam labels, and extracted features for training and evaluation.
- `praw.ini`:  
  Configuration file for Reddit API credentials (required for scraping and OCR functions).

---

## Setup Instructions

1. **Clone the repository:**
   ```
   git clone https://github.com/yourusername/RedditScamsScrapping.git
   cd RedditScamsScrapping
   ```

2. **Install dependencies:**
   - Python 3.8+
   - Install required packages:
     ```
     pip install pandas numpy scikit-learn transformers torch praw pytesseract opencv-python Pillow imbalanced-learn
     ```
   - Download NLTK stopwords:
     ```python
     import nltk
     nltk.download('stopwords')
     ```

3. **Configure Reddit API:**
   - Create a `praw.ini` file in the `data/` directory with your Reddit API credentials:
     ```
     [OAuth]
     client_id=YOUR_CLIENT_ID
     client_secret=YOUR_CLIENT_SECRET
     user_agent=YOUR_USER_AGENT
     username=YOUR_USERNAME
     password=YOUR_PASSWORD
     ```

4. **Run Data Preparation:**
   - Use `data_tokenizing.py` to generate datasets with OCR and cleaned text.

5. **Train and Evaluate Models:**
   - Open and run the notebooks:
     - `spam_type_model.ipynb` for traditional ML.
     - `spam_type_model_bert.ipynb` for BERT/Roberta models.
     - `test_model.ipynb` for the LLM + BERT pipeline and scam message extraction.

---

## Notes

- OCR extraction requires Tesseract to be installed and available in your PATH.
- Some notebooks require GPU for deep learning models (BERT/Roberta).
- The project is designed for research and educational purposes to help identify and analyze scam communication patterns on Reddit.

---

For more details, see the docstrings and comments in each file. If you have questions or issues, open an issue in the repository.4. **Run Data Preparation:**
   - Use `data_tokenizing.py` to generate datasets with OCR and cleaned text.

5. **Train and Evaluate Models:**
   - Open and run the notebooks:
     - `spam_type_model.ipynb` for traditional ML.
     - `spam_type_model_bert.ipynb` for BERT/Roberta models.
     - `test_model.ipynb` for the LLM + BERT pipeline and scam message extraction.

---

## Notes

- OCR extraction requires Tesseract to be installed and available in your PATH.
- Some notebooks require GPU for deep learning models (BERT/Roberta).
- The project is designed for research and educational purposes to help identify and analyze scam communication patterns on Reddit.

---

For more details, see the docstrings and comments in each file. If you have questions or issues, open an issue in the repository.
