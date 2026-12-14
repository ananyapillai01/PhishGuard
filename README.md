# PhishGuard

**Machine Learning-Based Phishing Email Detection**

PhishGuard is a web-based email analysis application that uses machine learning and URL-based feature engineering to classify email content as **Phishing** or **Safe**.

The system combines TF-IDF text features with numerical email and URL characteristics, evaluates multiple traditional machine learning classifiers, and provides an interactive React dashboard backed by a FastAPI service.

## Features

- **Machine Learning Classification:** Compares Multinomial Naive Bayes, Logistic Regression and Linear SVM.
- **Text Analysis:** TF-IDF feature extraction using unigrams and bigrams.
- **URL Analysis:** Extracts URL characteristics such as IP-based hosts, shortened URLs, non-HTTPS links and host counts.
- **Email Indicators:** Identifies configured urgency, credential and payment-related language, along with HTML form indicators.
- **JSON Analysis Reports:** Exports completed email analysis results as downloadable JSON files, including the prediction, model-estimated score, feature summary, detected indicators and individual URL inspection findings.
- **Model Evaluation:** Reports accuracy, precision, recall, F1-score and confusion matrix.
- **Interactive Dashboard:** React-based interface for submitting and analyzing email content.
- **REST API:** FastAPI endpoints for health checks and email analysis.
- **Input Validation:** Rejects empty messages and email bodies exceeding 50,000 characters.
- **Privacy-Conscious Processing:** Submitted email content is not persisted by the analysis API.
- **Sample Email Library:** Includes four built-in synthetic email examples, with two phishing and two safe samples, for quick testing through the frontend.
- **Edge-Case Validation:** Handles empty, whitespace-only, null, non-string, and oversized email inputs, with support for the maximum permitted input length of 50,000 characters.
- **Model Performance Dashboard:** Displays validation model comparisons, held-out test metrics, evaluation sample counts, and a confusion matrix.

## Technology Stack

| Component | Technologies |
|---|---|
| Language | Python, JavaScript |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF, TfidfVectorizer |
| Data Processing | Pandas, NumPy |
| Feature Engineering | Custom URL and email feature extraction |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, CSS |
| Visualization | Matplotlib |
| Model Serialization | Joblib |
| Testing | Pytest |

## System Architecture

```mermaid
flowchart TD
    A["React Frontend"] -->|HTTP / JSON| B["FastAPI Backend"]
    B --> C["Input Validation"]
    C --> D["Email and URL Feature Extraction"]
    D --> E["Trained Scikit-learn Pipeline"]
    E --> F["Prediction and Analysis Result"]
    F --> G["Classification, Score, Indicators and Summary"]
```

## Machine Learning Approach

### Dataset

The project uses the [Phishing Email Dataset](https://huggingface.co/datasets/zefang-liu/phishing-email-dataset) hosted on Hugging Face.

The original dataset contains approximately 18,650 labelled email records with two categories:

- Safe Email
- Phishing Email

### Data Cleaning and Preprocessing

The dataset was audited and cleaned before model training.

The preprocessing workflow included:

1\. Removing missing and empty email records.

2\. Removing placeholder records.

3\. Excluding email bodies exceeding 50,000 characters.

4\. Removing duplicate normalized email content.

5\. Converting labels into `safe` and `phishing`.

6\. Creating a stratified training and test split.

| Dataset | Records |
|---|---:|
| Original dataset | 18,650 |
| Cleaned dataset | 17,488 |
| Training dataset | 13,990 |
| Held-out test dataset | 3,498 |

The training data was further divided into fitting and validation subsets:

- Model fitting: 11,891 samples
- Validation: 2,099 samples

The final test set was kept separate from model selection and training.

### Feature Engineering

PhishGuard combines textual and numerical features.

**1. Text Features**

TF-IDF vectorization captures the importance of words and word combinations in email content.

Configuration includes:

- Unigrams and bigrams
- English stop-word filtering
- Maximum vocabulary size of 30,000
- Minimum document frequency of 2
- Sublinear term frequency scaling

**2. URL and Numerical Features**

Custom feature extraction identifies characteristics including:

- Number of URLs
- Number of unique hosts
- IP-address-based URLs
- URL shorteners
- Non-HTTPS URLs
- URL length statistics
- HTTPS URL ratio
- Hyphenated hostnames
- `@` symbols in URLs
- Email length and word count
- Uppercase and exclamation-mark ratios
- Urgency-related language
- Credential-related language
- Payment-related language
- HTML form and password-field indicators

The textual and numerical features are combined using a Scikit-learn feature pipeline.


**3. Detailed URL Inspection**

In addition to aggregate URL feature extraction, PhishGuard performs individual inspection of every URL found in the submitted email.

For each extracted URL, the inspection module reports:

- Original URL and extracted hostname
- URL scheme and HTTPS usage
- Whether the hostname is an IP address
- Whether the URL uses a recognised shortening service
- Presence of `@` symbols in the URL
- Presence of hyphens in the hostname
- Individual findings associated with detected characteristics

The API returns these details through the `url_inspection` response field. The React dashboard displays each URL separately, along with its hostname, characteristic badges, and inspection findings.

These checks are heuristic indicators only. A detected characteristic does not independently establish that a URL is malicious, and the inspection does not perform live website verification.


### Model Selection

Three classifiers were evaluated using the same training and validation data.

| Model | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| Logistic Regression | 98.33% | 96.99% | 98.60% | 97.79% |
| Linear SVM | 98.28% | 97.58% | 97.83% | 97.71% |
| Multinomial Naive Bayes | 97.09% | 98.79% | 93.37% | 96.00% |

**Selected model: Logistic Regression**

The selection criterion was phishing-class F1-score, with phishing-class recall used as a tie-breaker.

After selection, the chosen pipeline was retrained using all 13,990 training samples.

## Final Model Evaluation

The selected model was evaluated on the separate held-out test set containing 3,498 samples.

| Metric | Result |
|---|---:|
| Accuracy | 98.26% |
| Phishing Precision | 96.77% |
| Phishing Recall | 98.62% |
| Phishing F1-score | 97.69% |

### Confusion Matrix

| Actual / Predicted | Safe | Phishing |
|---|---:|---:|
| Safe | 2,148 | 43 |
| Phishing | 18 | 1,289 |

The model correctly classified 2,148 safe emails and 1,289 phishing-labelled emails in the held-out test set.

The evaluation also recorded:

- 43 safe emails incorrectly classified as phishing.
- 18 phishing-labelled emails incorrectly classified as safe.

These results describe performance on a random held-out split from the selected dataset. They do not establish equivalent performance on independent real-world email traffic.

## Project Structure

```text
PhishGuard/
├── artifacts/
│   └── models/
├── data/
│   ├── raw/
│   └── processed/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── reports/
│   ├── generated/                 # Generated evaluation reports
│   └── model_error_analysis.md
├── src/
│   └── phishguard/
│       ├── api/
│       │   └── main.py
│       ├── data/
│       │   ├── audit_dataset.py
│       │   ├── clean_dataset.py
│       │   ├── inspect_dataset.py
│       │   └── split_dataset.py
│       ├── evaluation/
│       │   ├── analyze_errors.py
│       │   └── evaluate.py
│       ├── features/
│       │   ├── email_transformer.py
│       │   └── url_features.py
│       └── models/
│           └── train.py
├── tests/
│   ├── test_api.py
│   ├── test_email_transformer.py
│   └── test_url_features.py
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12 or compatible version
- Node.js and npm
- Git

### 1. Clone the repository

```bash

git clone https://github.com/ananyapillai01/PhishGuard.git

cd PhishGuard

```

### 2. Set up the Python environment

**Windows PowerShell**

```powershell

python -m venv .venv

.venv\Scripts\Activate.ps1

pip install -r requirements.txt

```

### 3. Obtain the dataset

Download the CSV file from:

https://huggingface.co/datasets/zefang-liu/phishing-email-dataset

Place it at:

```text

data/raw/Phishing_Email.csv

```

The raw and processed dataset files are excluded from GitHub because of their size.

### 4. Prepare the dataset

Run the following commands from the project root:

```powershell

python -m src.phishguard.data.inspect_dataset

python -m src.phishguard.data.audit_dataset

python -m src.phishguard.data.clean_dataset

python -m src.phishguard.data.split_dataset

```

### 5. Train and evaluate the model

```powershell

python -m src.phishguard.models.train

python -m src.phishguard.evaluation.evaluate

```

The trained model is saved to:

```text

artifacts/models/phishguard_best_model.joblib

```

### 6. Start the backend

```powershell

uvicorn src.phishguard.api.main:app --reload

```

The API runs at:

```text

http://127.0.0.1:8000

```

Interactive API documentation:

```text

http://127.0.0.1:8000/docs

```

### 7. Start the frontend

Open another terminal:

```powershell

cd frontend

npm install

npm run dev

```

Open the local URL printed by Vite, usually:

```text

http://localhost:5173

```

The Vite development server proxies `/api` requests to the FastAPI backend.

## Exportable Analysis Reports

After analysing an email, users can download the results as a JSON report directly from the dashboard.

Each report contains:

- Report version and generation timestamp.
- Classification result and model-estimated phishing score.
- Extracted email feature summary.
- Detected heuristic indicators.
- Individual URL inspection results and associated findings.
- Important limitations of the analysis.

The exported report does not include the original submitted email text.

Reports are generated in the browser using the existing API response. No additional backend endpoint or database storage is required.

The phishing score is not a calibrated probability, and detected indicators should not be treated as definitive proof of malicious activity.

## API Reference

### Health Check

`GET /api/health`

Checks whether the trained model is available.

Example response:

```json

{

&#x20; "status": "healthy",

&#x20; "model_loaded": true

}

```

### Analyze Email

`POST /api/analyze`

Request:

```json

{

&#x20; "email_text": "Your account requires immediate verification..."

}

```

The response includes:

- Classification: `Phishing` or `Safe`
- Model-estimated phishing score
- Configured heuristic indicators
- Email feature summary

The API rejects empty messages and inputs exceeding 50,000 characters.

The score is not calibrated and must not be interpreted as a guaranteed probability of malicious activity.

## Running Tests

Activate the Python virtual environment and run:

```powershell

pytest -v

```

The test suite covers:

- API endpoints and response validation
- Empty and oversized input handling
- URL extraction and hostname analysis
- IP-address and URL-shortener detection
- Email feature extraction
- Combined text and numerical feature pipeline behaviour

**Current test result:** 46 passed.

### API Edge-Case Coverage

The API tests also verify input validation and boundary conditions:

- Empty and whitespace-only email content is rejected.
- Missing, null, and non-string email values are rejected.
- Email content exceeding 50,000 characters is rejected.
- Email content containing exactly 50,000 characters is accepted.
- Submitted email content is not included in the API response.

### Model Performance

`GET /api/model-performance`

Returns model evaluation data generated by the training and evaluation pipeline.

The response includes:
- Validation metrics for Logistic Regression, Linear SVM, and Multinomial Naive Bayes.
- Selected model and selection criteria.
- Final held-out test metrics.
- Confusion matrix.

The endpoint returns HTTP 503 when the required generated reports are unavailable. Run the model training and evaluation steps before starting the application.


## Model Error Analysis

Error analysis was performed on the held-out test dataset of 3,498 emails.

| Result | Count |
|---|---:|
| Correct predictions | 3,437 |
| Total errors | 61 |
| False positives | 43 |
| False negatives | 18 |

The analysis identified overlapping promotional and commercial language among some false positives. Some false negatives contained URLs or other suspicious signals but were classified as safe.

These observations are dataset-specific and do not establish causation. The analysis is documented in `reports/model_error_analysis.md`. Generated per-email error records are excluded from version control to avoid publishing email content.

## Model Performance Dashboard

The dashboard presents:

- Validation comparison of three machine learning models.
- Accuracy, phishing precision, phishing recall, and phishing F1-score on the held-out test dataset.
- Training, validation, and test sample counts.
- Confusion matrix showing correct and incorrect classifications.

Model selection is based on phishing F1-score, with phishing recall as the tie-breaker.

Evaluation results are dataset-specific and should not be interpreted as a guarantee of real-world phishing detection performance.

## Limitations and Responsible Use

- The dataset's phishing-labelled category includes broader spam, promotional and scam content. It does not exclusively represent credential-phishing emails.
- Evaluation uses a random held-out split from the same dataset, not an independent external dataset.
- Dataset performance may not generalize to new or evolving phishing campaigns.
- URL and language indicators are heuristic signals, not definitive evidence of malicious activity.
- The model-estimated score is not calibrated.
- A `Safe` classification does not guarantee that an email is legitimate.
- PhishGuard is an educational and analytical project, not a replacement for email security gateways or professional security review.

## Future Improvements

- External dataset evaluation
- More robust email header and `.eml` parsing
- Improved URL normalization and analysis
- Model calibration and threshold analysis
- Expanded adversarial and edge-case testing
- Deployment with production-grade configuration

---

**PhishGuard** | Machine Learning • Email Security • Cybersecurity
