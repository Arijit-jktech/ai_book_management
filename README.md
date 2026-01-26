# AI Book Management System

A scalable, containerized AI-powered book recommendation and summarization system. This project leverages FastAPI, PostgreSQL, Redis, and Weaviate(vector db) for a robust backend, with support for LLM-based features such as intent detection, embeddings, and book summaries.

---

## Features

- **Book Management:** Create, read, update, and delete books with detailed metadata.
- **Book Recommendations:** Personalized book suggestions using AI and vector search.
- **Book Summaries:** Generate concise summaries for books using LLMs.
- **User Reviews:** Collect and manage user reviews for books.
- **Authentication:** Secure endpoints with authentication.
- **Caching:** Fast response times with Redis caching.
- **Vector Search:** Semantic search and recommendations powered by Weaviate.
- **Embeddings & LLM Services:** Modular services for embeddings and LLM-based tasks.

---

## Architecture

```
book-ai-system/
├── app/
│   ├── main.py                # FastAPI app entrypoint
│   ├── api/                   # API route handlers
│   │   ├── auth.py
│   │   ├── books.py
│   │   ├── deps.py
│   │   ├── recommendations.py
│   │   ├── reviews.py
│   │   └── summary.py
│   ├── core/                  # Core utilities (config, cache, security)
│   │   ├── cache.py
│   │   ├── config.py
│   │   └── security.py
│   ├── db/                    # Database models and schemas
│   │   ├── base.py
│   │   ├── models.py
│   │   └── schemas.py
│   ├── services/              # AI/ML services
│   │   ├── embedding_service.py
│   │   ├── intent_service.py
│   │   └── llm_service.py
│   └── vector/                # Vector DB utilities
│       ├── backfill.py
│       ├── delete.py
│       ├── schema.py
│       ├── upsert.py
│       └── utils.py
└── Test/                # Vector DB utilities
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_book.py
│       ├── test_recommendation.py
│       └── test_review.py
│
│
├── docker-compose.yml         # Multi-service orchestration
├── Dockerfile                 # App container build
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables
└── README.md                  # Project documentation
```

---

## Tech Stack

- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL (async)
- **Cache:** Redis
- **Vector DB:** Weaviate
- **AI/ML:** LLMs (via Groq API), custom embedding and intent services
- **Containerization:** Docker, Docker Compose

---

## Getting Started

### Prerequisites

- Docker & Docker Compose installed
- (Optional) Python 3.9+ for local development

### Setup

1. **Clone the repository:**
   ```sh
   git clone <repo-url>
   cd book-ai-system
   ```

2. **Configure environment variables:**
   - Create `.env` and fill in secrets, or use the provided `.env`.

3. **Build and start all services:**
   ```sh
   docker-compose up --build
   ```

4. **Access the API:**
   - The FastAPI app will be available at: [http://localhost:8000](http://localhost:8000)
   - Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Environment Variables

See `.env` for all configuration options. Key variables:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: App secret for authentication
- `REDIS_URL`: Redis connection string
- `GROQ_API_KEY`: API key for LLM provider
- `GROQ_MODEL`: LLM model name

---

## Development

- **Hot reload:** The app runs with `--reload` for live code updates.
- **Code structure:** Follow the modular structure under `app/` for adding new features.
- **Testing:** See [Testing](#testing) section below for instructions.

---

## Testing

### Test Structure

Tests are organized by module and located in a `tests/` directory:

```
tests/
├── test_auth.py              # Authentication endpoints
├── test_books.py             # Book management endpoints
├── test_reviews.py           # Review endpoints
├── test_recommendations.py   # Recommendation endpoints
└── conftest.py               # Pytest fixtures and configuration
```

### Running Tests

1. **Install test dependencies:**
   ```sh
   pip install pytest pytest-asyncio httpx
   ```

2. **Run all tests:**
   ```sh
   docker-compose exec app pytest -v
   ```

3. **Run specific test file:**
   ```sh
   docker-compose exec app pytest tests/test_books.py
   ```

4. **Run in verbose mode:**
   ```sh
   pytest -v
   ```

### Test Examples

- **Unit tests:** Test individual service functions (embeddings, LLM, intent detection).
- **Integration tests:** Test API endpoints with mock database and Redis.
- **Mock fixtures:** Use pytest fixtures to mock Weaviate, PostgreSQL, and Redis connections.

### Key Testing Considerations

- Use test database or in-memory database for integration tests.
- Mock external API calls (Groq API) to avoid costs and ensure consistency.
- Test authentication and authorization for protected endpoints.
- Validate input/output schemas and error handling.
- Test caching behavior and vector search functionality.

---

## Deployment

- Use the provided `Dockerfile` and `docker-compose.yml` for production deployments.
- Ensure secrets are managed securely in production.

---


## Acknowledgements

- [FastAPI](https://fastapi.tiangolo.com/)
- [Weaviate](https://weaviate.io/)
- [Groq](https://groq.com/)
- [PostgreSQL](https://www.postgresql.org/)
- [Redis](https://redis.io/)

---

### Authentication & Roles

- The system supports two user roles: `user` and `admin`.
- Only authenticated users with the `admin` role can add new books.

## System Components

- **Redis:** Used for caching to improve API response times.
- **Vector DB (Weaviate):** Stores and searches vector embeddings for semantic book recommendations and search.

---

## Example Workflow

1. User signs up and logs in to receive a JWT token.
2. User as Admin adds a new book (`POST /books/`).
3. User requests an initial summary (`POST /books/{id}/generate-summary`).
4. Other users add reviews and ratings.
5. User requests a review-based summary (`POST /books/{id}/summary`).


# API Documentation

---

## Authentication

### Register a User

```http
POST /auth/register
Content-Type: application/json

{
  "username": "alice",
  "password": "yourpassword",
  "role": "user"   // or "admin"
}
```
**Response:** User details (without password).

---

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "username": "alice",
  "password": "yourpassword"
}
```
**Response:** JWT access token.

---

## Books

> **Note:** Only users with the `admin` role can add, update, or delete books.

### Add Books (Admin Only)

```http
POST /books/
Authorization: Bearer <token>
Content-Type: application/json

[
  {
    "title": "Book Title",
    "author": "Author Name",
    "genre": "Fiction",
    "year_published": 2024
  }
]
```
**Response:** List of created books.

---

### Get All Books

```http
GET /books/
Authorization: Bearer <token>
```
**Response:** List of all books.

---

### Get Book by ID

```http
GET /books/{book_id}
Authorization: Bearer <token>
```
**Response:** Book details.

---

### Update Book (Admin Only)

```http
PUT /books/{book_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated Title",
  "author": "Updated Author"
  // other fields as needed
}
```
**Response:** Updated book details.

---

### Delete Book (Admin Only)

```http
DELETE /books/{book_id}
Authorization: Bearer <token>
```
**Response:** 204 No Content

---

## Reviews

### Add or Update Review

```http
POST /books/{book_id}/reviews
Authorization: Bearer <token>
Content-Type: application/json

{
  "review_text": "Great book!",
  "rating": 5
}
```
- If the user already reviewed the book, this will update their review.

**Response:** Review details.

---

### Get Reviews for a Book

```http
GET /books/{book_id}/reviews
Authorization: Bearer <token>
```
**Response:** List of reviews for the book.

---

## Recommendations

### Get Book Recommendations

```http
POST /recommendations/
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_input": "I like science fiction with strong female leads"
}
```
**Response:** List of recommended books.

- Uses Redis for caching recommendations per user and input.
- Uses Weaviate (vector DB) for semantic search.

---

## Summaries

### Generate Initial Book Summary (LLM, No Reviews)

```http
POST /generate-summary
Authorization: Bearer <token>
Content-Type: application/json

{
  "book_id": 1
}
```
**Response:** LLM-generated summary for the book (does not use reviews/ratings).

---

### Generate Summary Based on Reviews and Ratings

```http
GET /books/{book_id}/summary
Authorization: Bearer <token>
```
**Response:** Summary generated using book reviews and ratings.

---

## Roles

- `user`: Can review books, get recommendations, and request summaries.
- `admin`: Can add, update, and delete books.

---

## System Notes

- **Redis** is used for caching recommendations and possibly other data.
- **Weaviate** (vector DB) is used for semantic search and recommendations.
- All endpoints require authentication except `/auth/register` and `/auth/login`.

---

For more details and interactive API exploration, visit [http://localhost:8000/docs](http://localhost:8000/docs) after running the app.

## Contact

For questions or support, please open an issue or contact the maintainer.
