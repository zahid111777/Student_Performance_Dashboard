# 📊 AI-Powered Student Performance Dashboard

A comprehensive, full-stack web application designed to help educators track student performance, identify at-risk learners, and generate AI-powered insights for classroom management and intervention strategies.

## 🎯 Overview

The Student Performance Dashboard combines modern web technologies with artificial intelligence to provide teachers and administrators with:

- **Real-time analytics** on class and student performance
- **Early warning system** for at-risk students based on multiple criteria
- **AI-generated insights** including class summaries, personalized progress reports, and intervention strategies
- **Bulk data management** via CSV import for grades and student information
- **Professional PDF exports** for parent communication
- **Multi-provider LLM fallback** for reliable AI features (Groq → OpenRouter → Gemini → OpenAI)
- **Role-based access control** with teacher and admin roles
- **Secure authentication** with JWT tokens and encrypted API keys

## 🏗️ Project Structure

```
Student_Performance_Dashboard/
├── backend/                    # FastAPI REST API (Python)
│   ├── models/                # SQLAlchemy ORM models
│   ├── routers/               # API endpoint handlers
│   ├── schemas/               # Pydantic validation schemas
│   ├── services/              # Business logic & AI providers
│   ├── main.py                # FastAPI app entry point
│   ├── database.py            # SQLAlchemy configuration
│   ├── requirements.txt        # Python dependencies
│   └── test_api.py            # Integration tests
├── frontend/                   # Next.js React application
│   ├── src/
│   │   ├── app/               # Next.js pages (App Router)
│   │   ├── components/        # Reusable React components
│   │   ├── hooks/             # Custom React hooks
│   │   └── lib/               # Utilities & API client
│   ├── package.json           # Node dependencies
│   └── tsconfig.json          # TypeScript configuration
└── README.md                   # This file
```

## 🛠️ Tech Stack

### Backend
- **Python 3.14** with FastAPI 0.136.1
- **SQLAlchemy 2.0** ORM with SQLite database
- **JWT authentication** (python-jose) with bcrypt password hashing
- **LLM integration** via Groq, OpenRouter, Gemini, and OpenAI APIs
- **Data processing** with pandas, numpy, and scipy
- **PDF generation** with ReportLab

### Frontend
- **Next.js 16** with React 19 (App Router)
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **Zustand** for state management
- **TanStack React Query** for server state management

## 🚀 Quick Start

### Prerequisites
- Python 3.12 or higher
- Node.js 18 or higher
- npm or yarn package manager

### Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create and activate Python virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Create .env file with your API keys (see .env.example template below)

# Start the server
python -m uvicorn main:app --reload --port 8000
```

**Verify backend is running:**
- API Health: http://localhost:8000/health
- Swagger Documentation: http://localhost:8000/docs

### Frontend Setup

```powershell
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start development server
npm run dev
```

**Access the application:**
- Frontend: http://localhost:3000

## 🔑 Environment Configuration

Create a `.env` file in the `backend/` directory with the following variables:

```env
# Security & JWT
SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">
ALGORITHM=HS256
DATABASE_URL=sqlite:///./student_dashboard.db
FERNET_KEY=<generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())">

# LLM Providers (optional, but recommended for AI features)
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=meta-llama/llama-3-70b-instruct:free

OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash
```

## 📝 Demo Credentials

For testing the application, use these pre-seeded credentials:

| Role | Email | Password |
|------|-------|----------|
| Teacher | `ahmad@test.com` | `demo1234` |

> **Note:** To create an admin account, register as a teacher and then promote the user in the database.

## 🧪 Running Tests

### Backend Tests

```powershell
cd backend

# Run core API tests (20 tests)
python test_api.py

# Run AI provider tests (4 tests)
python test_ai.py
```

Both test suites will:
- Create tables automatically
- Seed test data (classrooms, students, subjects, grades)
- Execute CRUD operations
- Validate analytics and AI features
- Clean up after completion

## 📊 Key Features

### For Teachers
- ✅ Create and manage classrooms
- ✅ Add students and subjects
- ✅ Record student grades and assessments
- ✅ View class and individual student analytics
- ✅ Identify at-risk students automatically
- ✅ Add personal notes to student records
- ✅ Get AI-powered class summaries and intervention strategies
- ✅ Export student progress reports as PDF
- ✅ Bulk import grades via CSV

### For Administrators
- ✅ All teacher capabilities
- ✅ View platform statistics and user management
- ✅ Manage teacher accounts (activate/deactivate)
- ✅ Access all classroom data across the institution

### AI-Powered Capabilities
- **Class Summary:** LLM-generated narrative analysis of overall class performance
- **Student Progress Report:** Personalized parent-ready letters with performance analysis
- **Intervention Strategies:** Evidence-based recommendations for supporting at-risk students
- **Multi-Provider Fallback:** Automatic failover between LLM providers for reliability

### Analytics & Insights
- Grade distributions and histograms
- Subject-wise performance comparison
- Performance trends over assessment sequences
- At-risk detection using 5 criteria:
  - Overall average below 50%
  - Failing in 2+ subjects
  - Declining trend in scores
  - Low attendance (< 75%)
  - Statistical outlier (z-score < -1.5)
- Student ranking within class

## 🔐 Security Features

- **Password Security:** Bcrypt hashing with passlib
- **JWT Authentication:** Secure token-based access with refresh token rotation
- **Encrypted API Keys:** Fernet AES-128 encryption for per-teacher LLM API keys
- **Role-Based Access Control:** Teacher and Admin roles with granular permissions
- **CORS Protection:** Frontend and backend on separate ports with explicit CORS configuration
- **Refresh Token Rotation:** Automatic token refresh on expiration with auto-retry

## 📚 API Documentation

Once the backend is running, interactive API documentation is available at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Main API Endpoints

| Resource | Method | Endpoint | Description |
|----------|--------|----------|-------------|
| **Auth** | POST | `/auth/register` | Register new teacher account |
| | POST | `/auth/login` | Login and receive JWT tokens |
| | POST | `/auth/refresh` | Refresh access token |
| **Classrooms** | GET/POST | `/classrooms` | CRUD classroom records |
| | GET | `/classrooms/{id}/students` | List students in classroom |
| **Students** | POST | `/classrooms/{id}/students` | Add student to classroom |
| **Grades** | POST | `/grades` | Record student grade |
| | POST | `/grades/import` | Bulk import grades from CSV |
| **Analytics** | GET | `/analytics/class/{id}` | Get class performance analytics |
| | GET | `/analytics/class/{id}/at-risk` | Identify at-risk students |
| **Insights** | POST | `/insights/class/{id}` | Generate AI class summary |
| | POST | `/insights/student/{id}/report` | Generate AI student report |
| | POST | `/insights/student/{id}/intervention` | Get AI intervention strategies |
| **Export** | GET | `/export/student/{id}/report` | Download student PDF report |

See [code_explainer.md](code_explainer.md) for comprehensive documentation.

## 📋 CSV Import Formats

### Wide Format
```
student_name,roll_no,Mathematics,English,Science,History
Alice Johnson,101,78,65,82,71
Bob Smith,102,91,88,75,95
```

### Long Format
```
student_name,subject,assessment,marks,max_marks
Alice Johnson,Mathematics,Midterm,78,100
Alice Johnson,English,Midterm,65,100
```

## 🐛 Troubleshooting

### Backend won't start
- Verify Python 3.12+ is installed: `python --version`
- Ensure virtual environment is activated
- Check that port 8000 is not in use
- Review `.env` file for required variables

### Frontend won't connect to backend
- Verify backend is running on http://localhost:8000
- Check browser console for CORS errors
- Ensure `CORS_ORIGINS` in `main.py` includes http://localhost:3000

### AI features not working
- Verify at least one LLM API key is configured in `.env`
- Check that API keys are valid and have sufficient quota
- Review backend logs for provider-specific errors
- The system will automatically try fallback providers

### Database issues
- Delete `student_dashboard.db` to reset (development only)
- Run tests to verify database setup: `python test_api.py`

## 📖 Documentation

- **[code_explainer.md](code_explainer.md)** — Comprehensive technical documentation covering:
  - System architecture and data flow
  - Role-based access control (RBAC)
  - LLM provider fallback chain
  - Analytics pipeline and algorithms
  - At-risk detection system
  - Error handling and validation
  - All API endpoints and schemas

## 🤝 Development Workflow

1. **Backend Development:**
   ```powershell
   cd backend
   .venv\Scripts\python.exe -m uvicorn main:app --reload
   ```
   Hot-reload enabled for Python changes

2. **Frontend Development:**
   ```powershell
   cd frontend
   npm run dev
   ```
   Hot-reload enabled for React/TypeScript changes

3. **Testing:**
   ```powershell
   # Backend tests
   cd backend
   python test_api.py

   # Frontend (if configured)
   cd frontend
   npm test
   ```

## 📄 License

This project is provided as-is for educational and institutional use.

## 🤝 Support & Contribution

For issues, questions, or contributions, please refer to the [code_explainer.md](code_explainer.md) for architecture details and the inline code comments for implementation specifics.

---

**Last Updated:** May 26, 2026  
**Python Version:** 3.14  
**Node Version:** 18+
