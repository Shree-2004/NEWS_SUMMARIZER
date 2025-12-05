# News Bias Analyzer

A comprehensive system for aggregating, analyzing, and comparing news coverage across multiple outlets with bias detection and category filtering.

## Features

- 📰 Multi-source news ingestion from RSS feeds
- 🏷️ Category-based filtering (Politics, Business, Technology, Sports, Health, Science, Entertainment)
- 🤖 AI-powered summarization using BART
- 📊 Bias detection and sentiment analysis
- 🔍 Intelligent article clustering
- 📈 Coverage comparison across outlets
- 🚀 FastAPI backend with interactive docs

## Quick Start

### Prerequisites

- Python 3.11
- PostgreSQL 15+ (or Docker)
- 6-8 GB free disk space

### Option 1: Docker Setup (Recommended)
```bash
# 1. Clone/navigate to project
cd NEWS_SUMMARIZER

# 2. Copy environment file
cp .env.example .env

# 3. Start all services
docker-compose up -d

# 4. Wait for services to start (30 seconds)

# 5. Run the pipeline
docker-compose exec backend python backend/workflow.py

# 6. Access API
# Open: http://localhost:8000/docs
```

### Option 2: Local Setup
```bash
# 1. Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download NLTK data
python -m textblob.download_corpora

# 4. Start PostgreSQL (if not using Docker)
docker-compose up -d postgres
# OR install PostgreSQL locally and create database

# 5. Configure environment
cp .env.example .env
# Edit .env with your database credentials

# 6. Initialize database
cd backend
python -c "from database import DatabaseManager; DatabaseManager()"

# 7. Run API server
cd backend
uvicorn main:app --reload

# 8. In another terminal, run pipeline
cd backend
python workflow.py
```

## Project Structure
```
NEWS_SUMMARIZER/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── ingestion.py           # News fetching
│   ├── preprocessing.py       # Text cleaning
│   ├── clustering.py          # Article grouping
│   ├── summarization.py       # Summary generation
│   ├── bias_analyzer.py       # Bias detection
│   ├── category_classifier.py # Category classification
│   ├── database.py            # Database operations
│   └── workflow.py            # Orchestration pipeline
├── tests/
│   ├── __init__.py
│   └── test_system.py
├── logs/
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── start.sh
└── README.md
```

## Usage

### API Endpoints
```bash
# Get all categories
curl http://localhost:8000/categories

# Get articles by category
curl http://localhost:8000/articles?category=technology&limit=10

# Get clustered stories
curl http://localhost:8000/clusters?category=politics

# Trigger news ingestion
curl -X POST http://localhost:8000/ingest

# Compare coverage
curl http://localhost:8000/compare/{cluster_id}

# Health check
curl http://localhost:8000/health
```

### Run Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_system.py::test_bias_analysis -v

# With coverage
pytest --cov=backend tests/
```

### Processing Pipeline
```bash
# Manual run
cd backend
python workflow.py

# Fetch specific categories
# Modify workflow.py or use API endpoint
```

## Configuration

Edit `.env` to customize:

- **Database**: Connection string
- **Categories**: Enable/disable news categories
- **Models**: Choose AI models (BART, Sentence-BERT)
- **Sources**: Add RSS feeds in `ingestion.py`
- **Clustering**: Adjust DBSCAN parameters

## Available Categories

- 🏛️ **Politics** - Government, elections, policy
- 💼 **Business** - Markets, economy, corporate news
- 💻 **Technology** - Tech industry, innovation
- ⚽ **Sports** - Games, tournaments, athletes
- 🏥 **Health** - Medical news, wellness
- 🔬 **Science** - Research, discoveries, environment
- 🎬 **Entertainment** - Movies, music, celebrities

## Adding News Sources

Edit `backend/ingestion.py`:
```python
self.rss_feeds = {
    'Your Source': {
        'url': 'https://example.com/rss',
        'category': 'technology'
    },
    # Add more...
}
```

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL status
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

### Import Errors
```bash
# Ensure PYTHONPATH is set
export PYTHONPATH="${PWD}:${PYTHONPATH}"

# Or run from project root
cd NEWS_SUMMARIZER
python -m backend.main
```

### Model Download Issues
```bash
# Manually download models
python -c "from transformers import BartForConditionalGeneration; BartForConditionalGeneration.from_pretrained('facebook/bart-large-cnn')"

python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

### Memory Issues

Use lighter models in `.env`:
```env
USE_GPU=false
SUMMARIZATION_MODEL=facebook/bart-base  # Instead of bart-large
```

## Development

### VS Code Setup

Recommended extensions:
- Python
- Pylance
- Docker
- REST Client

### Debug Configuration

Press `F5` to start debugging with the provided `.vscode/launch.json`

## Deployment

### Deploy to Render

1. Push code to GitHub
2. Create new Web Service on Render
3. Connect repository
4. Add PostgreSQL database
5. Set environment variables from `.env`
6. Deploy!

### Deploy to AWS EC2
```bash
# On EC2 instance
git clone <your-repo>
cd NEWS_SUMMARIZER
docker-compose up -d
```

## Performance

- **Articles processed**: ~50-100 per run
- **Processing time**: ~2-5 minutes
- **Storage**: ~100MB per 1000 articles
- **API response time**: <200ms

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open Pull Request

## License

MIT License - see LICENSE file

## Support

For issues or questions:
- Check troubleshooting section
- Review API docs at `/docs`
- Check logs: `docker-compose logs -f`

## Acknowledgments

- HuggingFace Transformers
- Sentence-BERT
- FastAPI
- PostgreSQL

---

**Built with ❤️ for unbiased news analysis**