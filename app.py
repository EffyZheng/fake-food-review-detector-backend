from flask import Flask, request, jsonify
from flask_cors import CORS
import re
from datetime import datetime
import nltk
from textblob import TextBlob
import logging

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FakeReviewDetector:
    def __init__(self):
        self.promotional_keywords = [
            'amazing', 'incredible', 'perfect', 'best ever', 'must try',
            'absolutely', 'definitely', 'highly recommend', '10/10',
            'life changing', 'mind blowing', 'outstanding', 'exceptional',
            'unbelievable', 'fantastic', 'wonderful', 'excellent'
        ]

        self.generic_phrases = [
            'great food', 'good service', 'nice place', 'will come back',
            'love this place', 'awesome experience', 'delicious food',
            'friendly staff', 'great atmosphere', 'highly recommended'
        ]

        self.suspicious_patterns = [
            r'\b(wow|omg|amazing)\b.*\b(wow|omg|amazing)\b',
            r'!!!+',
            r'\d{1,2}/10',
            r'best .* ever',
            r'(never|always) .* (disappointing|amazing|perfect)',
            r'(everything|nothing) was',
            r'\b(absolutely|totally|completely)\b .* \b(perfect|terrible|awful)\b'
        ]

        self.fake_review_indicators = {
            'excessive_capitals': r'[A-Z]{4,}',
            'excessive_punctuation': r'[!?]{3,}',
            'repetitive_words': r'\b(\w+)\b.*\b\1\b.*\b\1\b',
            'marketing_language': r'\b(discount|promotion|deal|offer|sale|limited time)\b',
            'urgency_words': r'\b(hurry|quick|fast|now|today|limited)\b',
            'contact_info': r'(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})|([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            'url_pattern': r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        }

    def calculate_suspicious_score(self, review_text):
        review_lower = review_text.lower()
        score = 0
        evidence = []

        promotional_count = sum(1 for keyword in self.promotional_keywords if keyword in review_lower)
        if promotional_count > 3:
            score += min(promotional_count * 10, 40)
            evidence.append(f"Contains {promotional_count} promotional keywords")

        generic_count = sum(1 for phrase in self.generic_phrases if phrase in review_lower)
        if generic_count > 2:
            score += min(generic_count * 8, 25)
            evidence.append(f"Uses {generic_count} generic phrases")

        for pattern in self.suspicious_patterns:
            if re.search(pattern, review_lower):
                score += 15
                evidence.append(f"Contains suspicious pattern: {pattern.split('(')[0]}")
                break

        for indicator_name, pattern in self.fake_review_indicators.items():
            if re.search(pattern, review_text, re.IGNORECASE):
                if indicator_name == 'excessive_capitals':
                    score += 10
                    evidence.append("Excessive use of capital letters")
                elif indicator_name == 'excessive_punctuation':
                    score += 12
                    evidence.append("Excessive punctuation marks")
                elif indicator_name == 'repetitive_words':
                    score += 15
                    evidence.append("Repetitive word patterns detected")
                elif indicator_name == 'marketing_language':
                    score += 20
                    evidence.append("Contains marketing/promotional language")
                elif indicator_name == 'urgency_words':
                    score += 15
                    evidence.append("Uses urgency-inducing words")
                elif indicator_name == 'contact_info':
                    score += 25
                    evidence.append("Contains contact information")
                elif indicator_name == 'url_pattern':
                    score += 30
                    evidence.append("Contains URL links")

        try:
            blob = TextBlob(review_text)
            polarity = blob.sentiment.polarity

            if abs(polarity) > 0.9:
                score += 20
                evidence.append("Extreme sentiment polarity detected")
            elif polarity == 1.0 or polarity == -1.0:
                score += 25
                evidence.append("Perfect sentiment score (likely fake)")
        except:
            pass

        word_count = len(review_text.split())
        if word_count < 10:
            score += 15
            evidence.append("Very short review (less than 10 words)")
        elif word_count > 500:
            score += 10
            evidence.append("Unusually long review (over 500 words)")

        sentences = review_text.split('.')
        if len(sentences) > 1:
            exclamation_ratio = review_text.count('!') / len(sentences)
            if exclamation_ratio > 0.5:
                score += 15
                evidence.append("High ratio of exclamation marks to sentences")

        unique_words = set(review_lower.split())
        total_words = review_lower.split()
        if len(total_words) > 20:
            diversity_ratio = len(unique_words) / len(total_words)
            if diversity_ratio < 0.4:
                score += 10
                evidence.append("Low vocabulary diversity")

        score = min(score, 100)

        if not evidence:
            if score > 0:
                evidence.append("Minor suspicious patterns detected")
            else:
                evidence.append("No significant suspicious patterns found")

        return score, evidence

    def get_interpretation(self, score):
        if score < 30:
            return {
                "level": "Low Risk",
                "description": "This review appears to be genuine with minimal suspicious indicators.",
                "recommendation": "Likely authentic review"
            }
        elif score < 60:
            return {
                "level": "Medium Risk",
                "description": "This review shows some suspicious patterns that warrant attention.",
                "recommendation": "Review with caution, may require verification"
            }
        else:
            return {
                "level": "High Risk",
                "description": "This review exhibits multiple indicators of being fake or manipulated.",
                "recommendation": "Highly suspicious, recommend further investigation"
            }

detector = FakeReviewDetector()

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

@app.route('/detect', methods=['POST', 'OPTIONS'])
def detect_fake_review():
    if request.method == 'OPTIONS':
        return '', 200

    try:
        data = request.get_json()

        if not data or 'review' not in data:
            return jsonify({
                "error": "No review text provided",
                "message": "Please provide a 'review' field in the request body"
            }), 400

        review_text = data['review']

        if not review_text or len(review_text.strip()) == 0:
            return jsonify({
                "error": "Empty review text",
                "message": "Review text cannot be empty"
            }), 400

        if len(review_text) > 5000:
            return jsonify({
                "error": "Review too long",
                "message": "Review text cannot exceed 5000 characters"
            }), 400

        suspicious_score, evidence = detector.calculate_suspicious_score(review_text)
        interpretation = detector.get_interpretation(suspicious_score)

        response = {
            "suspicious_score": suspicious_score,
            "evidence": evidence[:5],
            "interpretation": interpretation,
            "review_length": len(review_text.split()),
            "timestamp": datetime.now().isoformat()
        }

        logger.info(f"Processed review - Score: {suspicious_score}, Evidence count: {len(evidence)}")

        return jsonify(response), 200

    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": "An error occurred while processing your request"
        }), 500

@app.route('/batch-detect', methods=['POST'])
def batch_detect_fake_reviews():
    try:
        data = request.get_json()

        if not data or 'reviews' not in data:
            return jsonify({
                "error": "No reviews provided",
                "message": "Please provide a 'reviews' array in the request body"
            }), 400

        reviews = data['reviews']

        if not isinstance(reviews, list):
            return jsonify({
                "error": "Invalid format",
                "message": "Reviews must be an array"
            }), 400

        if len(reviews) > 50:
            return jsonify({
                "error": "Too many reviews",
                "message": "Maximum 50 reviews per batch"
            }), 400

        results = []
        for review in reviews:
            if isinstance(review, str) and review.strip():
                suspicious_score, evidence = detector.calculate_suspicious_score(review)
                interpretation = detector.get_interpretation(suspicious_score)
                results.append({
                    "review": review[:100] + "..." if len(review) > 100 else review,
                    "suspicious_score": suspicious_score,
                    "evidence": evidence[:3],
                    "interpretation": interpretation
                })

        return jsonify({
            "results": results,
            "total_processed": len(results),
            "timestamp": datetime.now().isoformat()
        }), 200

    except Exception as e:
        logger.error(f"Error in batch processing: {str(e)}")
        return jsonify({
            "error": "Internal server error",
            "message": "An error occurred while processing your request"
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)