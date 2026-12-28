
# CyberSentinel AI - Model Evaluation and Limitations

## 1. Dataset

UCI PhiUSIIL Phishing URL Dataset

- Original records: 235,795
- Unique URL records: 235,370
- Domain-separated training, validation and testing.

## 2. Model V1

Algorithm: XGBoost
Features: 26

- Accuracy: 99.59%
- Precision: 99.82%
- Recall: 99.04%
- F1-score: 99.43%
- False positive rate: 0.10%

Despite high dataset-level performance, V1 exhibited
severe bias towards HTTPS and www-related URL features.

## 3. Model V2

Algorithm: XGBoost
Features: 25

- Accuracy: 84.21%
- Precision: 92.59%
- Recall: 60.60%
- F1-score: 73.25%
- False positive rate: 2.69%

V2 introduced protocol-independent feature extraction
and leading www normalization.

## 4. Robustness Testing

- HTTP/HTTPS consistency: Passed
- WWW normalization: Passed
- Legitimate root URLs: 5/5 correctly classified
- Legitimate URLs with paths: 0/6 correctly classified
- Synthetic suspicious URLs: 5/5 flagged

The results indicate residual path-related dataset bias.

## 5. Risk Engine Mitigation

The ML contribution was reduced from 60 to 30 points.

Current scoring components:

- Machine learning: Maximum 30 points
- Domain registration age: Maximum 20 points
- Confirmed malicious history: Maximum 30 points

ML predictions alone cannot generate HIGH or CRITICAL
investigation priorities.

The maximum possible combined score is 80.

## 6. Known Limitations

- Path-related dataset bias.
- False positives on legitimate URLs containing paths.
- Limited phishing recall.
- Uncalibrated ML prediction scores.
- Experimental risk scoring weights.
- Historical records contain different model versions.
- Independent real-world validation is pending.
- Analyst verification workflow is under development.

## 7. Future Improvements

- Collect representative legitimate URLs with paths.
- Introduce independent evaluation datasets.
- Improve feature engineering and dataset balance.
- Calibrate model prediction scores.
- Validate risk scoring weights.
- Implement analyst verification and feedback.

## 8. Conclusion

CyberSentinel AI is an experimental cyber threat
intelligence and investigation support system.

ML predictions are preliminary indicators rather than
verified conclusions. DNS intelligence, RDAP intelligence,
historical correlation and human verification support
the investigation process.
