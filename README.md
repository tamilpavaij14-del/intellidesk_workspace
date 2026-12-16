
# IntelliDesk Workspace

A private, AI-augmented workspace with a Next.js frontend and FastAPI backend.

## Project Structure

- frontend/ - Next.js application
- backend/ - FastAPI backend
- .env.example - Environment variable template

## Prerequisites

- Git
- Node.js and npm
- Python 3.11 or later

## Installation

Clone the repository:

```powershell
git clone https://github.com/YOUR-USERNAME/intellidesk_workspace.git
cd intellidesk_workspace
```

Install root and frontend dependencies:

```powershell
npm install
npm install --prefix frontend
```

Create environment files:

```powershell
Copy-Item .env.example frontend/.env.local
Copy-Item .env.example backend/.env
```

Install backend dependencies:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

Edit your environment files and add your own credentials.

## Run the Application

From the root directory:

```powershell
npm run dev
```

Frontend:
http://localhost:3000

Backend:
http://localhost:8000

Backend health check:
http://localhost:8000/health

API documentation:
http://localhost:8000/docs

Press Ctrl+C to stop both servers.

## Environment Safety

Never commit .env files, API keys, or passwords.

Only .env.example should be committed.
