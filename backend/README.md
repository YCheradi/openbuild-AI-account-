# OpenBuild AI Backend

FastAPI-based backend for the OpenBuild AI platform.

## Features

- **JWT Authentication**: Secure user authentication with role-based access
- **PostgreSQL Database**: Scalable database with SQLAlchemy ORM
- **Modular Architecture**: Clean separation of concerns
- **AI Agent System**: Ready for AI-powered building plan generation
- **SaaS Ready**: Subscription management and feature gating

## Project Structure

```
backend/
├── main.py              # FastAPI application entry point
├── requirements.txt     # Python dependencies
├── .env.example        # Environment variables template
├── database/
│   └── config.py       # Database configuration
├── middleware/
│   └── auth.py         # JWT authentication middleware
├── models/
│   └── user.py         # User model
├── routes/
│   └── auth.py         # Authentication routes
├── services/           # Business logic (to be added)
└── agents/            # AI agents (to be added)
```

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Set up PostgreSQL database**:
   - Create database: `openbuild_ai`
   - Update `DATABASE_URL` in `.env`

4. **Run the application**:
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Authentication Endpoints

- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user info (protected)

## Next Steps

1. Add project and plan models
2. Implement AI agent system
3. Add subscription management
4. Create API documentation
5. Add comprehensive testing
