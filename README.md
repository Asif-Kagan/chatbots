# WhatsApp AI Chatbot Platform

A production-ready, multi-tenant WhatsApp AI chatbot platform built with FastAPI, OpenAI Assistants API, and Twilio.

## Features

- Multi-tenant architecture
- WhatsApp webhook integration via Twilio
- OpenAI Assistants API with function calling
- RAG layer using Pinecone
- PostgreSQL for data storage
- Business onboarding crawler (Firecrawl/Playwright)
- Redis caching
- Admin dashboard API

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Update `.env` with your credentials

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the server:
```bash
uvicorn app.main:app --reload
```

## Project Structure

```
app/
  ├── api/           # API routes
  ├── core/          # Core configuration
  ├── db/            # Database models and session
  ├── models/        # Pydantic models
  ├── services/      # Business logic services
  ├── tools/         # AI agent tools
  ├── utils/         # Utility functions
  └── main.py        # FastAPI application entry point
```

