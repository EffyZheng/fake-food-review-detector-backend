# Fake Food Review AI-Detector Backend

A Python Flask backend API for detecting suspicious or potentially fake restaurant reviews using Natural Language Processing (NLP) techniques.

## Features

- **Advanced Detection Algorithm**: Multi-factor analysis including promotional keywords, text patterns, sentiment analysis, and linguistic markers
- **REST API**: Clean JSON-based API endpoints with comprehensive error handling
- **CORS Support**: Configured for frontend integration
- **Batch Processing**: Support for analyzing multiple reviews simultaneously
- **AWS Lambda Ready**: Includes deployment configuration for serverless architecture
- **Comprehensive Scoring**: Returns suspicious score (0-100%), evidence list, and risk interpretation

## Detection Methodology

The algorithm analyzes reviews using multiple indicators:

### Promotional Content Detection
- Excessive promotional keywords (amazing, incredible, perfect, etc.)
- Generic phrases commonly found in fake reviews
- Marketing language and urgency indicators

### Pattern Analysis
- Suspicious text patterns and repetitive structures
- Excessive punctuation and capitalization
- Contact information and URL detection

### Linguistic Analysis
- Vocabulary diversity assessment
- Sentence structure evaluation
- Text length analysis

### Sentiment Analysis
- Extreme sentiment polarity detection
- Perfect sentiment scores (likely artificial)

## API Endpoints

### `POST /detect`
Analyze a single review for suspicious content.

**Request:**
```json
{
  "review": "This is the most amazing restaurant ever! Perfect food, perfect service, perfect everything!!!"
}
```

**Response:**
```json
{
  "suspicious_score": 75,
  "evidence": [
    "Contains 4 promotional keywords",
    "Excessive punctuation marks",
    "Extreme sentiment polarity detected"
  ],
  "interpretation": {
    "level": "High Risk",
    "description": "This review exhibits multiple indicators of being fake or manipulated.",
    "recommendation": "Highly suspicious, recommend further investigation"
  },
  "review_length": 12,
  "timestamp": "2025-09-20T16:30:00.000Z"
}
```

### `POST /batch-detect`
Analyze multiple reviews in a single request (max 50 reviews).

**Request:**
```json
{
  "reviews": [
    "Great food and service!",
    "Amazing experience, highly recommend!!! 10/10"
  ]
}
```

### `GET /health`
Health check endpoint for monitoring.

## Installation & Setup

### Local Development

1. **Clone and navigate to the backend directory:**
   ```bash
   cd fake-food-review-detector-backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run the application:**
   ```bash
   python app.py
   ```

   The API will be available at `http://localhost:5000`

### Production Deployment

#### Option 1: AWS Lambda + API Gateway (Serverless)

1. **Install Serverless Framework:**
   ```bash
   npm install -g serverless
   npm install serverless-python-requirements
   ```

2. **Configure AWS credentials:**
   ```bash
   aws configure
   ```

3. **Deploy to AWS:**
   ```bash
   serverless deploy
   ```

4. **Get your API endpoint:**
   The deployment will output your API Gateway URL (e.g., `https://abc123.execute-api.us-east-1.amazonaws.com/dev/detect`)

#### Option 2: Traditional Server Deployment

1. **Install production server:**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn:**
   ```bash
   gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
   ```

3. **Configure reverse proxy (Nginx example):**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## Frontend Integration

Update your Vue.js frontend's API endpoint in `ReviewDetector.vue`:

```javascript
// For local development
apiEndpoint: 'http://localhost:5000/detect'

// For AWS Lambda deployment
apiEndpoint: 'https://your-api-id.execute-api.region.amazonaws.com/stage/detect'
```

## Testing the API

### Using curl:

```bash
# Test single review detection
curl -X POST http://localhost:5000/detect \
  -H "Content-Type: application/json" \
  -d '{"review": "This place is absolutely amazing! Best food ever, perfect service, 10/10 would recommend!!!"}'

# Test health endpoint
curl http://localhost:5000/health

# Test batch detection
curl -X POST http://localhost:5000/batch-detect \
  -H "Content-Type: application/json" \
  -d '{"reviews": ["Great food!", "Amazing experience, highly recommend!!! 10/10"]}'
```

### Using Python requests:

```python
import requests

# Single review
response = requests.post('http://localhost:5000/detect',
    json={'review': 'Amazing food and service!'})
print(response.json())

# Batch reviews
response = requests.post('http://localhost:5000/batch-detect',
    json={'reviews': ['Good food', 'Amazing experience!!!']})
print(response.json())
```

## Project Structure

```
fake-food-review-detector-backend/
├── app.py                    # Main Flask application
├── lambda_function.py        # AWS Lambda handler
├── requirements.txt          # Python dependencies
├── serverless.yml           # Serverless deployment config
├── .env.example             # Environment variables template
└── README.md               # This file
```

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

- `FLASK_APP`: Application entry point (default: app.py)
- `FLASK_ENV`: Environment mode (development/production)
- `FLASK_DEBUG`: Enable debug mode (True/False)
- `SECRET_KEY`: Flask secret key for security
- `PORT`: Server port (default: 5000)

### AWS Lambda Configuration

The `serverless.yml` file includes:
- CORS configuration for cross-origin requests
- Memory and timeout settings optimized for text processing
- Python dependencies management
- API Gateway integration

## Performance Considerations

- **Response Time**: Typical analysis takes 50-200ms per review
- **Memory Usage**: ~50MB base memory + ~1MB per concurrent review
- **Scaling**: Supports horizontal scaling with load balancers
- **Rate Limiting**: Consider implementing rate limiting for production use

## Security Best Practices

- Input validation and sanitization
- Request size limits (5000 characters per review)
- CORS properly configured
- No sensitive data logged
- Error messages don't expose internal details

## Monitoring & Logging

The application includes:
- Health check endpoint for monitoring
- Structured logging with request tracking
- Error handling with appropriate HTTP status codes
- Performance metrics in response timestamps

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `400`: Bad Request (invalid input)
- `500`: Internal Server Error

All errors include descriptive messages and suggestions for resolution.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
1. Check the error messages and logs
2. Verify your request format matches the API specification
3. Test with the provided curl examples
4. Review the configuration settings