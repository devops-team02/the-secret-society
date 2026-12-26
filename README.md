# The Secret Society

Full-stack web application built with a Django backend and a React + Vite frontend.

## Backend

Initialized the core Django backend inside the backend/ folder based on the project architecture and database schema.

### Structure
- Modular Django apps: users, map_events, expeditions, and voting
- Database connection configured with initial models and migrations matching the ER diagram
- Healthcheck endpoint at /api/health/ for Docker and Grafana monitoring

### Packages
- API: Django and Django REST Framework
- Auth: Built-in Django authentication
- CORS: django-cors-headers with a strict origin whitelist loaded from .env (no wildcards)
- Env config: django-environ for SECRET_KEY, DEBUG, ALLOWED_HOSTS, and CORS_ALLOWED_ORIGINS
- Testing: Django built-in unit test runner

### Run Locally
1. cd backend
2. Create and activate a virtual environment
3. Copy .env.example to .env and fill in the required values (including SECRET_KEY and CORS_ALLOWED_ORIGINS=http://localhost:5173)
4. python manage.py migrate
5. python manage.py runserver

### Run Tests
- python manage.py test

---

## Frontend

Initialized the React + Vite frontend inside the frontend/ folder with a basic home page at the root route (/).

### Structure
- src/pages/HomePage/ (HomePage.jsx, HomePage.css, HomePage.test.jsx)
- src/services/ (api.js for backend health check calls)
- src/styles/ (variables.css for shared colors and borders)

### What Was Done
- Home page displaying the app name and main sections: Map Events, Expeditions, Voting, and Members
- Live backend status indicator connected to /api/health/ (handles loading, ok, and error states)
- frontend/.env.example added with VITE_API_URL=http://localhost:8000 (local .env and node_modules/ ignored in .gitignore)
- Unit test setup with Vitest and React Testing Library (one passing HomePage test)

### Stack
- React
- Vite
- Vitest and React Testing Library

### Run Locally
1. cd frontend
2. Copy .env.example to .env
3. npm install
4. npm run dev

### Run Tests
- npm test

---

## Automated AI PR Review

Configured Google Gemini (AI Studio) for automated pull request reviews in GitHub Actions.

### Configuration
- Provider: Google Gemini (AI Studio)
- Model: gemini-helium
- GitHub Secret: GEMINI_API_KEY
- Tier: Free tier

### Security
- The API key is stored in repository Settings -> Secrets and variables -> Actions

---

## CI/CD (Jenkins)

Docker image builds, Trivy vulnerability scans, and AWS ECR pushes are handled by a single parameterized Jenkins pipeline (`infra/jenkins/pipelines/build_push.Jenkinsfile`). See `infra/jenkins/README.md` for parameters and usage instructions.[cite: 11, 12, 13]
