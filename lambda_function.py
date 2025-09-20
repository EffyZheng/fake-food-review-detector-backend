import json
import re
from datetime import datetime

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
                evidence.append(f"Contains suspicious pattern")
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

def lambda_handler(event, context):
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
        'Access-Control-Allow-Methods': 'OPTIONS,POST,GET'
    }

    try:
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': headers,
                'body': ''
            }

        body = json.loads(event.get('body', '{}'))

        if 'review' not in body:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({
                    'error': 'No review text provided',
                    'message': 'Please provide a review field in the request body'
                })
            }

        review_text = body['review']

        if not review_text or len(review_text.strip()) == 0:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({
                    'error': 'Empty review text',
                    'message': 'Review text cannot be empty'
                })
            }

        if len(review_text) > 5000:
            return {
                'statusCode': 400,
                'headers': headers,
                'body': json.dumps({
                    'error': 'Review too long',
                    'message': 'Review text cannot exceed 5000 characters'
                })
            }

        suspicious_score, evidence = detector.calculate_suspicious_score(review_text)
        interpretation = detector.get_interpretation(suspicious_score)

        response = {
            'suspicious_score': suspicious_score,
            'evidence': evidence[:5],
            'interpretation': interpretation,
            'review_length': len(review_text.split()),
            'timestamp': datetime.now().isoformat()
        }

        return {
            'statusCode': 200,
            'headers': headers,
            'body': json.dumps(response)
        }

    except json.JSONDecodeError:
        return {
            'statusCode': 400,
            'headers': headers,
            'body': json.dumps({
                'error': 'Invalid JSON',
                'message': 'Request body must be valid JSON'
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': headers,
            'body': json.dumps({
                'error': 'Internal server error',
                'message': 'An error occurred while processing your request'
            })
        }