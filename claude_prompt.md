# Build Prompt: Interactive Technical Blog Platform

## Project Overview
Build an interactive technical blog platform that allows readers to execute code snippets (both client-side JavaScript and server-side Python) directly within blog posts. The system uses SvelteKit for the frontend and FastAPI for the backend, with separate authentication and database providers.

## Tech Stack

### Frontend
- **Runtime**: Bun 1.0+
- **Framework**: SvelteKit
- **Styling**: Tailwind CSS
- **Code Editor**: CodeMirror 6
- **Syntax Highlighting**: Shiki or Prism.js
- **Language Support**: 
  - Client-side: JavaScript/HTML/CSS (sandboxed iframe)
  - Server-side: Python (Docker containers via Lambda)

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Server**: Uvicorn (ASGI)
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0
- **Database Setup**: Direct table creation using SQLAlchemy (no migrations for initial development)
- **Validation**: Pydantic v2
- **Caching/Rate Limiting**: Redis
- **Authentication**: Auth0, AWS Cognito, or Supabase (separate from DB)

### Infrastructure
- **Code Execution**: AWS Lambda + Docker containers
- **Lambda Limits**: 
  - Max concurrent executions: 100
  - Timeout: 10 seconds max per execution
  - Memory: 512MB per container
- **Container Security**: 
  - No network access
  - Read-only filesystem
  - Resource limits enforced

## Core Requirements

### 1. Database Schema
Create PostgreSQL database with the following tables:

**users**
- id (UUID, primary key)
- auth_provider_id (unique, from Auth0/Cognito/Supabase)
- email (unique)
- display_name
- role (reader, author, admin)
- created_at, updated_at

**posts**
- id (UUID, primary key)
- author_id (foreign key to users)
- title
- slug (unique, URL-friendly)
- content (markdown or rich text)
- excerpt
- status (draft, published, archived)
- published_at
- created_at, updated_at
- view_count

**code_snippets**
- id (UUID, primary key)
- post_id (foreign key to posts)
- language (python, javascript, etc.)
- code (text)
- execution_type (client, server)
- is_editable (boolean)
- is_executable (boolean)
- position (order within post)
- created_at

**execution_logs**
- id (UUID, primary key)
- snippet_id (foreign key, nullable)
- user_id (foreign key, nullable)
- ip_address
- code_executed (text)
- output (text, nullable)
- error (text, nullable)
- execution_time_ms
- status (success, error, timeout)
- created_at

**tags** and **post_tags** (many-to-many)
- Standard tag system for categorizing posts

**rate_limits**
- Track rate limiting per user/IP
- Fields: user_id, ip_address, endpoint, request_count, window_start

### 2. Backend API Structure

**File Structure:**
```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration (env vars)
│   ├── database.py          # Database connection
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── code_snippet.py
│   │   └── execution_log.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── user.py
│   │   ├── post.py
│   │   └── code.py
│   ├── routers/             # API routes
│   │   ├── auth.py          # /api/v1/auth/*
│   │   ├── posts.py         # /api/v1/posts/*
│   │   ├── execution.py     # /api/v1/execute/*
│   │   └── admin.py         # /api/v1/admin/*
│   ├── services/            # Business logic
│   │   ├── auth_service.py
│   │   ├── post_service.py
│   │   ├── execution_service.py
│   │   └── rate_limiter.py
│   ├── utils/
│   │   └── security.py
│   └── scripts/
│       └── init_db.py       # Script to create tables
├── tests/
├── requirements.txt
└── Dockerfile
```

**API Endpoints:**

Authentication:
- POST /api/v1/auth/login - Initiate OAuth flow
- POST /api/v1/auth/callback - OAuth callback
- POST /api/v1/auth/refresh - Refresh token
- GET /api/v1/auth/me - Get current user

Blog Posts:
- GET /api/v1/posts - List published posts (paginated)
- GET /api/v1/posts/:slug - Get single post
- POST /api/v1/posts - Create post (author/admin)
- PUT /api/v1/posts/:id - Update post (author/admin)
- DELETE /api/v1/posts/:id - Delete post (author/admin)
- PATCH /api/v1/posts/:id/publish - Publish draft

Code Execution:
- POST /api/v1/execute/server - Execute server-side code
- GET /api/v1/execute/history - User's execution history
- GET /api/v1/execute/limits - Current rate limit status

### 3. Code Execution Service

**Security Requirements:**
- Docker container isolation for Python execution
- Timeout enforcement (max 10 seconds)
- Memory limit: 512MB per execution
- No network access in containers
- Read-only filesystem (except /tmp)
- CPU quota limits
- Forbidden operations blacklist:
  - No `import os`, `subprocess`, `sys`
  - No `eval`, `exec`, `compile`
  - No file operations (`open`, `file`)
  - Static AST analysis before execution

**Rate Limiting:**
- Per user: 10 executions/minute, 100/hour, 500/day
- Per IP: Same limits for anonymous users
- Use Redis for fast rate limit tracking
- Return 429 status when limits exceeded

**Lambda Function:**
- Invoke Lambda with code payload
- Lambda spins up Docker container
- Execute code with timeout
- Capture stdout/stderr
- Kill container after execution
- Return result to API
- Log all executions to database

**Docker Container Config:**
```yaml
security_opt:
  - no-new-privileges:true
cap_drop: ALL
network_mode: none
read_only: true
tmpfs: /tmp:rw,noexec,nosuid,size=50m
memory: 512m
cpu_quota: 50000
pids_limit: 50
```

### 4. Frontend Structure

**File Structure:**
```
frontend/
├── src/
│   ├── routes/
│   │   ├── +page.svelte           # Home page
│   │   ├── +layout.svelte         # Root layout
│   │   ├── blog/
│   │   │   ├── +page.svelte       # Blog list
│   │   │   └── [slug]/
│   │   │       └── +page.svelte   # Individual post
│   │   ├── editor/
│   │   │   └── +page.svelte       # Post editor
│   │   └── admin/
│   │       └── +page.svelte       # Admin dashboard
│   ├── lib/
│   │   ├── components/
│   │   │   ├── auth/
│   │   │   │   ├── LoginButton.svelte
│   │   │   │   └── LogoutButton.svelte
│   │   │   ├── blog/
│   │   │   │   ├── PostCard.svelte
│   │   │   │   ├── PostList.svelte
│   │   │   │   └── PostEditor.svelte
│   │   │   ├── code/
│   │   │   │   ├── CodeEditor.svelte
│   │   │   │   ├── ClientExecutor.svelte
│   │   │   │   ├── ServerExecutor.svelte
│   │   │   │   └── OutputDisplay.svelte
│   │   │   └── common/
│   │   │       ├── Header.svelte
│   │   │       ├── Footer.svelte
│   │   │       └── Spinner.svelte
│   │   ├── stores/
│   │   │   ├── auth.ts
│   │   │   ├── posts.ts
│   │   │   └── execution.ts
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   ├── auth.ts
│   │   │   └── execution.ts
│   │   └── utils/
│   │       └── constants.ts
│   ├── app.html
│   └── app.css
├── package.json
├── svelte.config.js
├── tailwind.config.js
└── tsconfig.json
```

**Key Components:**

**CodeEditor.svelte**
- Use CodeMirror 6 for code editing
- Support syntax highlighting for Python and JavaScript
- Editable/read-only modes
- Execute button
- Output/error display
- Loading states

**ClientExecutor.svelte**
- Execute JavaScript in sandboxed iframe
- iframe with `sandbox="allow-scripts"` attribute
- Post message communication
- Capture console.log output
- Handle errors

**ServerExecutor.svelte**
- Make POST request to /api/v1/execute/server
- Show loading spinner during execution
- Display output or error
- Show execution time
- Handle rate limit errors (429)

### 5. Authentication Integration

**Choose ONE provider:**
- Auth0
- AWS Cognito
- Supabase Auth

**Requirements:**
- OAuth2/OIDC flow
- JWT token-based authentication
- Token stored in secure httpOnly cookie or localStorage
- Refresh token mechanism
- Role-based access control (reader, author, admin)
- Protected routes on frontend
- JWT validation middleware on backend

**Backend JWT Validation:**
```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    # Validate JWT token with auth provider
    # Return user object or raise 401
    pass
```

### 6. Client-Side Code Execution

**Sandboxed Iframe Approach:**
```html
<iframe 
  sandbox="allow-scripts" 
  srcdoc="<!-- user code here -->"
  style="display: none;">
</iframe>
```

**Implementation:**
1. Create iframe dynamically
2. Inject user's JavaScript code
3. Override console.log to capture output
4. Use postMessage to communicate results back
5. Set timeout to prevent infinite loops
6. Clean up iframe after execution

**Security:**
- CSP headers to prevent XSS
- No network access from iframe
- No access to parent window
- Timeout enforcement (client-side: 5 seconds)

### 7. Database Setup

**Direct Table Creation (Development Approach):**
For initial development, use SQLAlchemy's `Base.metadata.create_all()` to create tables directly:

```python
from app.database import Base, engine
from app.models import User, Post, Tag, CodeSnippet, ExecutionLog

# Create all tables
Base.metadata.create_all(bind=engine)
```

**Important Indexes (already defined in models):**
- posts(slug) - unique index
- posts(status) - for filtering
- posts(published_at) - for ordering
- execution_logs(user_id) - for user history
- execution_logs(created_at) - for ordering

**Connection Pooling:**
- Use SQLAlchemy connection pool
- Max connections: 20
- Pool recycle: 3600 seconds

**Note:** For production or when you need to modify schemas with existing data, consider implementing Alembic migrations later.

### 8. Environment Configuration

**Backend (.env):**
```
DATABASE_URL=postgresql://user:pass@localhost:5432/blog
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=your-secret-key-here
AUTH_PROVIDER=auth0
AUTH_PROVIDER_CLIENT_ID=xxx
AUTH_PROVIDER_CLIENT_SECRET=xxx
AUTH_PROVIDER_DOMAIN=xxx.auth0.com
AWS_REGION=us-east-1
LAMBDA_FUNCTION_NAME=code-executor-lambda
MAX_CONCURRENT_LAMBDA=100
RATE_LIMIT_ENABLED=true
ENVIRONMENT=development
```

**Frontend (.env):**
```
PUBLIC_API_URL=http://localhost:8000
PUBLIC_AUTH_DOMAIN=xxx.auth0.com
PUBLIC_AUTH_CLIENT_ID=xxx
```

### 9. Docker Setup

**Backend Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Python Executor Dockerfile:**
```dockerfile
FROM python:3.11-slim

# Install common packages
RUN pip install --no-cache-dir numpy pandas matplotlib requests

# Security: non-root user
RUN useradd -m -u 1000 coderunner
USER coderunner
WORKDIR /home/coderunner
```

**docker-compose.yml for local development:**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: blog
      POSTGRES_USER: blog_user
      POSTGRES_PASSWORD: blog_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://blog_user:blog_pass@postgres:5432/blog
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - postgres
      - redis
    volumes:
      - ./backend:/app

volumes:
  postgres_data:
```

### 10. Testing Requirements

**Backend Tests (pytest):**
- Test authentication flow
- Test post CRUD operations
- Test code execution service
- Test rate limiting
- Test input validation
- Test error handling

**Frontend Tests (Vitest):**
- Test CodeEditor component
- Test code execution (mocked API)
- Test authentication flow
- Test post rendering

### 11. Development Workflow

**Phase 1: Setup & Core Infrastructure**
1. Initialize SvelteKit project with Bun
2. Initialize FastAPI project
3. Setup PostgreSQL and Redis (Docker Compose)
4. Create database tables using `Base.metadata.create_all()`
5. Setup authentication provider (Auth0/Cognito/Supabase)

**Phase 2: Authentication**
1. Implement auth endpoints in FastAPI
2. Create JWT validation middleware
3. Build login/logout components in Svelte
4. Test authentication flow end-to-end

**Phase 3: Blog Functionality**
1. Implement post CRUD endpoints
2. Create post listing page
3. Create individual post page
4. Build post editor for authors
5. Test blog functionality

**Phase 4: Code Execution**
1. Build client-side executor (sandboxed iframe)
2. Build server-side executor (Lambda + Docker)
3. Implement rate limiting
4. Create CodeEditor component
5. Test both execution types

**Phase 5: Integration & Polish**
1. Integrate code snippets into blog posts
2. Add syntax highlighting
3. Style all components with Tailwind
4. Add loading states and error handling
5. End-to-end testing

**Phase 6: Deployment**
1. Deploy PostgreSQL (RDS)
2. Deploy Redis (ElastiCache)
3. Deploy backend (ECS/Lambda)
4. Deploy Lambda executor function
5. Deploy frontend (S3 + CloudFront)
6. Configure DNS and SSL

## Success Criteria

### Functional Requirements
- [ ] Users can read blog posts
- [ ] Users can execute JavaScript code in browser
- [ ] Users can execute Python code on server
- [ ] Authors can create/edit posts with embedded code snippets
- [ ] Code execution is properly sandboxed and secure
- [ ] Rate limiting prevents abuse
- [ ] Authentication works correctly
- [ ] Posts support markdown formatting

### Performance Requirements
- [ ] API response time < 500ms (p95)
- [ ] Code execution completes within timeout (10s max)
- [ ] Frontend loads in < 2 seconds
- [ ] Database queries optimized with indexes

### Security Requirements
- [ ] All code execution is properly isolated
- [ ] No sensitive data exposed in logs
- [ ] JWT tokens validated on all protected endpoints
- [ ] HTTPS enforced in production
- [ ] Rate limiting active and tested
- [ ] Input validation on all endpoints
- [ ] SQL injection prevented (parameterized queries)

## Additional Notes

### Code Execution Error Handling
- Syntax errors: Show error message to user
- Runtime errors: Show error message and line number
- Timeout: Show "Execution timeout" message
- Rate limit: Show "Too many requests" with retry time

### Post Content Format
- Support Markdown for blog content
- Code snippets stored separately in code_snippets table
- Use position field to insert snippets at correct locations
- Render markdown + code editors on frontend

### Admin Features
- View all posts (including drafts)
- Manage users and roles
- View execution logs
- Monitor rate limit usage
- System health dashboard

## Deliverables

1. **Backend**: Fully functional FastAPI application
2. **Frontend**: SvelteKit application with all features
3. **Database**: PostgreSQL with migrations
4. **Docker Setup**: Local development environment
5. **Documentation**: README with setup instructions
6. **Tests**: Backend and frontend test suites
7. **Deployment Guide**: Instructions for AWS deployment

## Optional Enhancements (Future)

- Support for more languages (Java, C++, Go, Rust)
- Collaborative editing
- Code snippet sharing
- Comments on blog posts
- Search functionality
- Analytics dashboard
- Email notifications
- Social sharing
- Dark mode

---

## Quick Start Commands

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Create database tables
python -c "from app.database import Base, engine; from app.models import *; Base.metadata.create_all(bind=engine)"

# Or use the init script
python app/scripts/init_db.py

# Start the server
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
bun install
bun run dev
```

**Docker (Full Stack):**
```bash
docker-compose up -d
```

---

**Ready to build!** Start with Phase 1 and work through each phase systematically. Test thoroughly at each stage before moving to the next phase.
