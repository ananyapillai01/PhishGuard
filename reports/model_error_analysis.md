# Day 7: Error Analysis

## 1. Objective

Investigate false-positive and false-negative predictions on the held-out test dataset. Examine model-estimated phishing scores and numerical feature patterns to identify potential weaknesses and document dataset limitations.

## 2. Overall Error Summary

The held-out test dataset contains 3,498 samples.

| Metric | Result |
|---|---:|
| Total test samples | 3,498 |
| Correct predictions | 3,437 |
| Total errors | 61 |
| False positives | 43 |
| False negatives | 18 |
| Test accuracy | 98.26% |

These error categories are defined relative to the dataset labels.

## 3. Error Score Analysis

The model-estimated phishing scores for misclassified samples were examined.

| Metric | False Positives | False Negatives |
|---|---:|---:|
| Count | 43 | 18 |
| Minimum score | 0.5087 | 0.1797 |
| Median score | 0.6186 | 0.4192 |
| Mean score | 0.6385 | 0.4029 |
| Maximum score | 0.9671 | 0.4944 |

### Observations

- All observed false positives had phishing scores above 0.50.
- All observed false negatives had phishing scores below 0.50.
- Some misclassifications had relatively strong model-estimated scores, indicating that the errors were not limited to borderline predictions.

These scores are model outputs and should not be interpreted as calibrated probabilities or guarantees of malicious activity.

## 4. Feature-Level Comparison

Numerical feature averages were compared across correctly classified and misclassified groups.

| Feature | Correct Phishing | False Negative | Correct Safe | False Positive |
|---|---:|---:|---:|---:|
| URL count | 0.24 | 2.00 | 0.77 | 0.93 |
| Non-HTTPS URL count | 0.21 | 1.94 | 0.70 | 0.93 |
| Credential keyword count | 0.02 | 0.22 | 0.06 | 0.12 |
| Urgency keyword count | 0.16 | 0.00 | 0.04 | 0.28 |
| Payment keyword count | 0.20 | 0.00 | 0.10 | 0.28 |
| Exclamation count | 3.25 | 2.28 | 0.58 | 1.58 |

### Observations

**False positives:**
- Misclassified safe emails had higher average urgency and payment keyword counts than correctly classified safe emails.
- Their average URL count was also somewhat higher.
- Legitimate commercial promotions and newsletters can contain language and link patterns that overlap with phishing-labelled examples.

**False negatives:**
- Misclassified phishing-labelled emails had substantially higher average URL counts and non-HTTPS URL counts than correctly classified phishing emails.
- Their average credential keyword count was also higher.
- This indicates that individual numerical indicators alone do not determine the final prediction. The combined textual and numerical representation may be influenced by the broader context and wording of an email.

These are observed associations between feature values and prediction groups. They do not establish that an individual feature caused a misclassification.

## 5. Representative Error Patterns

Inspection of selected misclassified examples revealed the following patterns.

### False positives
- Commercial product promotions and discount announcements.
- Sports broadcast and newsletter promotions.
- Professional network invitations.
- Promotional messages containing product links.
- Newsletter content with HTML or formatting-related text.

### False negatives
- Newsletter and article-style messages.
- Recruitment and promotional messages.
- Short conversational replies.
- Fragmented or noisy text.
- Messages whose context may not be adequately represented by isolated keywords.

These descriptions are based on sample inspection. They do not independently establish whether an email is malicious.

## 6. Limitations

1. **Broad dataset labels:** The source dataset's phishing category includes generic spam, promotional and other unwanted messages, not exclusively credential theft or targeted phishing.
2. **Potential label noise:** Some examples may be inconsistently labelled. Predictions were evaluated against the provided labels rather than independently verified maliciousness.
3. **Dataset scope:** The held-out test set comes from the same source dataset. Independent external validation has not been performed.
4. **Feature limitations:** Keyword counts and URL characteristics provide useful signals but cannot fully capture context, sender reputation or actual URL destination behaviour.
5. **Score interpretation:** The Logistic Regression model's prediction score is not calibrated as a real-world probability of phishing.

## 7. Conclusions

The error analysis identified two notable patterns:

- Legitimate promotional content can be classified as phishing when its wording and structural characteristics overlap with phishing-labelled examples.
- Some phishing-labelled messages are classified as safe despite containing multiple URLs or credential-related terms, suggesting that contextual text representation remains important.

The findings reinforce that PhishGuard should be treated as an email screening aid rather than a definitive security verdict.

No model retraining, threshold adjustment or algorithm changes were made as part of this error investigation.
