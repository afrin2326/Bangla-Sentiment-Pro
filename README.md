# Bangla Sentiment Pro
### An AI-Powered Customer Intelligence & Conversational Analytics Platform

Bangla Sentiment Pro is an AI-powered customer intelligence platform designed to analyze customer feedback, understand sentiment and emotions, and provide intelligent insights through conversational AI.

The platform combines Bangla Natural Language Processing (NLP), Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and database-driven analytics to help businesses understand customer opinions and make data-informed decisions.

It supports customer interactions, feedback analysis, and business-oriented insights through separate customer and owner interfaces.

---

## Key Features

### 1. Bangla Sentiment & Emotion Analysis
- Bangla sentiment classification using a fine-tuned BanglaBERT model.
- Sentiment prediction: Positive, Negative, and Neutral.
- Emotion detection from customer feedback.
- Prediction confidence scores.
- Text preprocessing and normalization for Bangla text.

### 2. AI-Powered Customer Chatbot
- Conversational AI for answering customer queries.
- Retrieval-Augmented Generation (RAG) architecture.
- Context-aware responses using business knowledge documents.
- ChromaDB-based vector retrieval.
- Qwen3 1.7B through Ollama for local LLM inference.

### 3. AI Owner Assistant
- AI-powered assistant for business owners.
- Database-oriented queries and business insights.
- Customer feedback analysis and interpretation.
- Assistance with understanding customer satisfaction trends.
- Actionable suggestions based on available business data.

### 4. Customer Feedback Management
- Customer feedback submission through the application.
- Feedback storage in MySQL.
- Automatic sentiment and emotion analysis.
- Owner dashboard for viewing submitted feedback.
- Feedback analysis status and management.

### 5. Voice Input
- Speech-to-text transcription using Whisper Base.
- Voice input support for converting spoken content into text.
- Transcribed text can be used for further processing.

### 6. Data Analytics
- Customer sentiment distribution.
- Emotion-based analysis.
- Feedback monitoring and visualization.
- Business insights from customer feedback.

### 7. Bulk Review Processing
- Excel-based customer review upload.
- Batch processing of customer reviews.
- Automated sentiment and emotion classification.

---

## System Architecture

The platform follows a modular architecture consisting of a Streamlit frontend, FastAPI backend, machine learning components, RAG pipeline, and MySQL database.

```text
                 ┌─────────────────────────────┐
                 │       Streamlit UI          │
                 │                             │
                 │   Customer Dashboard        │
                 │   Owner Dashboard           │
                 └──────────────┬──────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │       FastAPI Backend       │
                 │                             │
                 │   Main API                  │
                 │   Customer Chat API         │
                 │   Owner Chat API            │
                 │   Feedback API              │
                 └──────────────┬──────────────┘
                                │
             ┌──────────────────┼──────────────────┐
             │                  │                  │
             ▼                  ▼                  ▼
    ┌────────────────┐  ┌────────────────┐  ┌────────────────┐
    │  BanglaBERT    │  │  RAG Pipeline  │  │ Owner Assistant│
    │                │  │                │  │                │
    │ Sentiment      │  │ Embeddings     │  │ SQL Queries    │
    │ Classification │  │ ChromaDB       │  │ Business       │
    │ Emotion        │  │ Qwen3 + Ollama │  │ Insights       │
    │ Detection      │  │                │  │                │
    └────────────────┘  └────────────────┘  └────────────────┘
             │                  │                  │
             └──────────────────┼──────────────────┘
                                │
                                ▼
                 ┌─────────────────────────────┐
                 │         MySQL Database      │
                 │                             │
                 │   Customer Feedback         │
                 │   Sentiment Results         │
                 │   Emotion Results           │
                 └─────────────────────────────┘
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Machine Learning | PyTorch |
| NLP Model | BanglaBERT |
| NLP Processing | Transformers, Hugging Face |
| Text Normalization | csebuetnlp Normalizer |
| LLM | Qwen3 1.7B |
| LLM Runtime | Ollama |
| RAG Framework | Custom RAG Pipeline |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Speech Processing | OpenAI Whisper Base |
| Database | MySQL |
| Data Processing | Pandas, NumPy |
| API Testing | FastAPI Swagger UI |
| Testing | Pytest |

---

## Project Structure

```text
Bangla_Sentiment_Pro/
│
├── api/
│   ├── main.py
│   ├── chat.py
│   ├── owner_chat.py
│   ├── chat_voice_backup.py
│   │
│   └──
│
├── data/
│   └── grocery_knowledge/
│       ├── faq.txt
│       └── store_policy.txt
│
├── models/
│   ├── banglabert_model/
│   │   ├── config.json
│   │   ├── tokenizer.json
│   │   └── tokenizer_config.json
│   │
│   ├── model_state.pt
│   ├── sentiment_encoder.pkl
│   └── emotion_encoder.pkl
│
├── src/
│   ├── llm/
│   │   ├── llm_provider.py
│   │   └── llm_provider_backup.py
│   │
│   ├── model/
│   │   └── architecture.py
│   │
│   ├── owner/
│   │   ├── database.py
│   │   ├── owner_assistant.py
│   │   ├── owner_assistant_backup.py
│   │   ├── owner_queries.py
│   │   └── owner_queries_backup.py
│   │
│   ├── preprocess/
│   │   └── cleaner.py
│   │
│   ├── rag/
│   │   ├── document_loader.py
│   │   ├── embeddings.py
│   │   ├── indexer.py
│   │   ├── rag_chatbot.py
│   │   ├── rag_pipeline.py
│   │   ├── text_splitter.py
│   │   └── vector_store.py
│   │
│   └── utils/
│       └── helpers.py
│
├── webapp/
│   ├── app.py
│   ├── app_backup.py
│   ├── app_before_owner_login.py
│   └── app_voice_backup.py
│
├── vector_db/
│   ├── chroma.sqlite3
│   └── [ChromaDB generated index files]
│
├── tests/
│   └── [Test scripts are currently in the project root]
│
├── BanglaBERT Training.ipynb
├── bangla_sentiment_pro_backup.sql
├── requirements.txt
├── README.md
│
└── test_*.py
```

---

## Technical Implementation

### 1. BanglaBERT-Based Classification

The sentiment and emotion classification component uses a fine-tuned BanglaBERT model.

The processing pipeline:

1. Receives customer feedback.
2. Applies Bangla text preprocessing and normalization.
3. Tokenizes the input text.
4. Passes the tokenized input to the trained model.
5. Predicts sentiment and emotion.
6. Returns the classification results.

The model uses a dual-output architecture for sentiment and emotion prediction.

### 2. Retrieval-Augmented Generation (RAG)

The customer chatbot uses a RAG-based architecture to generate context-aware responses from business knowledge.

**RAG workflow:**

1. Loads business knowledge documents.
2. Splits documents into smaller text chunks.
3. Generates vector embeddings.
4. Stores embeddings in ChromaDB.
5. Retrieves relevant information based on user queries.
6. Provides retrieved context to the LLM.
7. Generates a response using Qwen3 1.7B through Ollama.

### 3. AI Owner Assistant

The Owner Assistant combines business data retrieval with LLM-based response generation.

It helps business owners understand customer feedback and obtain insights from available database records.

Example business question:

```text
গত ৩০ দিনে আমাদের grocery shop-এর মোট কতগুলো
customer review জমা হয়েছে?

এর মধ্যে কতগুলো Positive, Negative এবং Neutral?

Customer satisfaction বাড়ানোর জন্য কী কী
পদক্ষেপ নেওয়া উচিত?
```

### 4. Database Integration

MySQL is used to store customer feedback and related analysis results.

The `customer_feedback` table stores:

| Column | Description |
|---|---|
| id | Unique feedback ID |
| feedback_text | Customer feedback |
| sentiment | Predicted sentiment |
| emotion | Predicted emotion |
| created_at | Feedback submission timestamp |

### 5. Voice Input Processing

Whisper Base is used to convert speech into text.

The transcribed text can then be processed by the application's existing text-based NLP components.

---

## REST API Endpoints

The FastAPI backend provides endpoints for customer interaction and feedback management.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/feedback` | Submit customer feedback |
| GET | `/owner-feedback` | Retrieve customer feedback |
| POST | `/owner-feedback/analyze` | Analyze pending feedback |

Additional customer chatbot and owner assistant endpoints are implemented in their respective API modules.

**API documentation:**

```text
http://localhost:8000/docs
```

### Example: Submit Customer Feedback

**Request**

```http
POST /feedback
Content-Type: application/json
```

```json
{
  "feedback_text": "পণ্য ও সার্ভিস দুটোই অনেক ভালো ছিল।"
}
```

**Example response**

```json
{
  "success": true,
  "message": "Feedback submitted successfully."
}
```

*Response fields may vary according to the current API implementation.*

---

## Installation & Setup

### Prerequisites

- Python 3.10+
- MySQL 8.0+
- Ollama
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/afrin2326/Bangla_Sentiment_Pro.git

cd Bangla_Sentiment_Pro
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**

```bash
venv\Scripts\activate
```

**Git Bash:**

```bash
source venv/Scripts/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE bangla_sentiment_pro
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Configure database credentials using environment variables or your local configuration.

```env
DB_HOST=localhost
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=bangla_sentiment_pro
```

Do not commit real credentials to GitHub.

### 5. Set Up Ollama

Install Ollama and pull the required model:

```bash
ollama pull qwen3:1.7b
```

Make sure the Ollama service is running before using the LLM-powered features.

### 6. Run the FastAPI Backend

```bash
uvicorn api.main:app --reload --port 8000
```

Backend:

```text
http://localhost:8000
```

Swagger documentation:

```text
http://localhost:8000/docs
```

### 7. Run the Streamlit Application

Open another terminal and activate the virtual environment.

```bash
streamlit run webapp/app.py --server.port 8502
```

Application:

```text
http://localhost:8502
```

---

## Testing & Validation

The project includes test scripts covering different components of the RAG pipeline, retrieval process, LLM integration, and Owner Assistant.

### Test Coverage

| Component | Test Files |
|---|---|
| RAG Pipeline | `test_rag_pipeline.py` |
| RAG Chatbot | `test_rag_chatbot.py` |
| Text Splitter | `test_text_splitter.py` |
| Embeddings | `test_embedding.py` |
| Indexing | `test_indexer.py` |
| Vector Store | `test_vector_store.py` |
| Retrieval | `test_retrieval.py` |
| Chunk Retrieval | `test_chunk_retrieval.py` |
| Retrieval Threshold | `test_retrieval_threshold.py` |
| Threshold Comparison | `test_threshold_comparison.py` |
| Relevance Analysis | `test_relevance_analysis.py` |
| LLM Provider | `test_llm_provider.py` |
| Owner Assistant | `test_owner_assistant.py` |
| Owner Database | `test_owner_db.py` |
| Owner Queries | `test_owner_queries.py` |

Run tests using:

```bash
pytest -v
```

*Test files are included in the repository; individual test results should be verified by running the test suite.*

---

## Potential Use Cases

- Understanding customer satisfaction through sentiment analysis.
- Identifying customer emotions from feedback.
- Monitoring positive and negative customer experiences.
- Answering customer questions using business knowledge.
- Helping business owners understand customer feedback trends.
- Generating actionable insights for improving customer service.
- Processing large volumes of customer reviews.

---

## Future Development

- Improved bilingual Bangla and English NLP support.
- More robust Bangla and English conversational capabilities.
- Advanced Voice AI integration.
- Real-time speech-based customer interaction.
- Improved multilingual sentiment and emotion classification.
- Enhanced RAG retrieval and response quality.
- Advanced business analytics and reporting.
- Improved authentication, authorization, and API security.
- Production deployment and performance optimization.

---

## Author

**Mst Afrin Binte Amin**

CSE Background | AI/ML & Data Science Enthusiast

- GitHub: [afrin2326](https://github.com/afrin2326)
- LinkedIn: [Mst Afrin Binte Amin](https://www.linkedin.com/in/afrin-binte-amin-48a52b417/)
- Hugging Face: [afrin23](https://huggingface.co/afrin23)
- Kaggle: [afrinbinteamin](https://www.kaggle.com/afrinbinteamin)

---

*Bangla Sentiment Pro — Transforming customer feedback into meaningful business intelligence.*
