# Quick Start Guide

## 🚀 Start All Services

### 1. Start Docker Services
```bash
# From project root
docker-compose up -d

# Check status
docker-compose ps
```

### 2. Start Backend
```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# If venv doesn't exist:
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create database tables (first time only)
python -c "from app.database import Base, engine; from app.models import *; Base.metadata.create_all(bind=engine)"

# Start server
uvicorn app.main:app --reload
```

✅ Backend running at: **http://localhost:8000**
📖 API Docs at: **http://localhost:8000/api/v1/docs**

### 3. Start Frontend
```bash
cd frontend/frontend

# Install dependencies (first time)
bun install

# Start dev server
bun run dev
```

✅ Frontend running at: **http://localhost:5173**

---

## 🧪 Quick Tests

### Test Backend API
```bash
# Health check
curl http://localhost:8000/health

# Get posts
curl http://localhost:8000/api/v1/posts

# Execute Python code
curl -X POST http://localhost:8000/api/v1/execute/server \
  -H "Content-Type: application/json" \
  -d '{"code": "print(2 + 2)", "language": "python"}'
```

### Test Frontend
1. Open http://localhost:5173
2. Browse to /blog
3. Try /playground for code execution
4. Test JavaScript and Python execution

---

## 🛑 Stop All Services

```bash
# Stop Docker
docker-compose down

# Stop backend (Ctrl+C in terminal)
# Stop frontend (Ctrl+C in terminal)
```

---

## 📊 Service Ports

| Service    | Port | URL                          |
|------------|------|------------------------------|
| Frontend   | 5173 | http://localhost:5173        |
| Backend    | 8000 | http://localhost:8000        |
| PostgreSQL | 5433 | localhost:5433               |
| Redis      | 6379 | localhost:6379               |

---

## 🔑 Default Credentials

**PostgreSQL**:
- Username: `blog_user`
- Password: `blog_pass`
- Database: `blog`

**Redis**: No password (development)

---

## ⚠️ Common Issues

### Port Already in Use
```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in backend
uvicorn app.main:app --reload --port 8001
```

### Database Connection Error
```bash
# Check Docker services are running
docker-compose ps

# Restart PostgreSQL
docker-compose restart postgres
```

### Frontend Build Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules .svelte-kit
bun install
```

---

## 📝 Environment Setup

### Backend .env
Create `backend/.env`:
```
DATABASE_URL=postgresql://blog_user:blog_pass@localhost:5433/blog
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=dev-secret-key-change-in-production
AUTH0_DOMAIN=your-domain.auth0.com
AUTH0_CLIENT_ID=your-client-id
AUTH0_CLIENT_SECRET=your-client-secret
ENVIRONMENT=development
```

### Frontend .env
Create `frontend/frontend/.env`:
```
PUBLIC_API_URL=http://localhost:8000
PUBLIC_AUTH_DOMAIN=your-domain.auth0.com
PUBLIC_AUTH_CLIENT_ID=your-client-id
```

---

## 🎯 What to Test

### ✅ Working Features
- [x] Home page with recent posts
- [x] Blog listing with pagination
- [x] Individual post view
- [x] Code playground (JS & Python)
- [x] JavaScript execution (client-side)
- [x] Python execution (server-side, mock in dev)
- [x] Rate limiting
- [x] Post editor (requires auth)
- [x] Markdown rendering

### ⚠️ Requires Configuration
- [ ] Auth0 login (needs Auth0 app setup)
- [ ] Real Python execution (needs AWS Lambda)
- [ ] Code snippet persistence (needs implementation)

---

## 🎓 Ready to Test!

Your TechBlog platform is ready. Start with the playground at http://localhost:5173/playground to test code execution!
