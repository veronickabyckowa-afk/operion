# Evaluation protocol

## Forecasting

A Ridge model uses time index and sine/cosine weekly features. Train on the first 70 days and evaluate on the last 14 days; the comparator repeats the preceding seven days. MAE = sum of absolute errors / observation count. Refit on all 84 days before forecasting the next seven. Synthetic metrics demonstrate the method, not real-world validity.

## Computer vision

Synthetic dials use a fixed 240×240 canvas, center (120,120), 270-degree sweep and red needle. Segment the needle, estimate the angle from the farthest red pixels, convert linearly to 0–100. Automated tests cover seven positions with maximum allowed absolute error 0.6 units. A separate real-world study would need variation in camera pose, lighting, instrument types and independently labeled reference values.

## LLM review

Similarity is TF-IDF cosine, in [0,1]. It can miss negation and paraphrases. Do not interpret it as correctness. Human review rubric: factual correctness, relevance, completeness, clarity and attribution. Each criterion can be manually scored 0 (fails), 1 (partial), 2 (meets). Treat critical factual errors as rejection irrespective of similarity. The current UI persists lexical similarity only; the rubric is a documented review procedure, not automated scoring.

## Retrieval

Seven synthetic procedures are indexed with unigrams and bigrams. Return up to three matches with similarity >= 0.08. The small corpus and threshold are illustrative; retrieval precision, recall and calibration need a larger independent test collection.
