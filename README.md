# Enterprise AI Intelligence

An AI-powered workforce transformation platform that analyzes business processes, identifies opportunities for AI automation, evaluates workforce impact, detects future skill gaps, and generates reskilling recommendations.

## Overview

Enterprise AI Intelligence helps organizations understand how AI can transform existing business processes.

For each business process, the platform:

1. Analyzes individual activities using AI.
2. Identifies potential AI capabilities and automation opportunities.
3. Evaluates the impact on employees and roles.
4. Compares current employee skills with future required skills.
5. Identifies skill gaps.
6. Generates prioritized reskilling recommendations.
7. Presents the results through an interactive dashboard.

## Features

### Process Analysis

Select a business process and view its AI transformation analysis.

The dashboard displays:

* Overall automation potential
* Number of activities analyzed
* Roles affected
* High/medium/low workforce impact
* Identified skill gaps
* Reskilling recommendations

### AI Opportunity Analysis

Each process activity is analyzed to determine:

* AI capability
* Automation potential
* Human involvement
* Business benefit
* Risk
* Role impact
* Required future skills

### Workforce Impact

The platform determines how AI adoption may affect the roles associated with each process.

Impact levels:

* **Low**
* **Medium**
* **High**

### Skill Gap Analysis

The system compares a role's current skills with the skills required after AI transformation.

For example:

```text
Current skills:
- Data Analysis

Future skills:
- Data Analysis
- Machine Learning

Skill gap:
- Machine Learning
```

Skills are normalized so that variations such as:

```text
Machine Learning Algorithms
Machine Learning Algorithms Knowledge
Machine Learning/Deep Learning Knowledge
```

can be mapped to a common skill such as:

```text
Machine Learning
```

### Reskilling Recommendations

For each identified skill gap, the platform generates a recommendation with:

* Role
* Skill
* Priority
* Recommended learning area
* Reason

## Architecture

```text
                    ┌─────────────────────┐
                    │    React Frontend   │
                    │     Dashboard       │
                    └──────────┬──────────┘
                               │
                               │ HTTP / REST API
                               ▼
                    ┌─────────────────────┐
                    │    FastAPI Backend  │
                    │                     │
                    │ Process Analysis    │
                    │ AI Analysis         │
                    │ Skill Gap Analysis  │
                    │ Recommendations     │
                    └───────┬─────┬───────┘
                            │     │
                   ┌────────┘     └─────────┐
                   ▼                        ▼
          ┌─────────────────┐      ┌─────────────────┐
          │   PostgreSQL    │      │    AI Model     │
          │    Database     │      │    / Analyzer   │
          └─────────────────┘      └─────────────────┘
```

## Tech Stack

### Backend

* Python
* FastAPI
* SQLAlchemy
* PostgreSQL
* Pydantic

### Frontend

* React
* TypeScript
* Vite
* CSS

### AI

* AI-powered activity analysis
* Structured AI analysis results
* Skill normalization and skill-gap calculation

## Project Structure

```text
enterprise-ai-intelligence/
│
├── backend/
│   └── app/
│       ├── ai/
│       │   ├── analyzer.py
│       │   └── schemas.py
│       │
│       ├── api/
│       │   └── analysis.py
│       │
│       ├── database/
│       │   └── connection.py
│       │
│       ├── models/
│       │   └── ai_opportunity.py
│       │
│       └── main.py
│
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       ├── types/
│       └── ...
│
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Requirements

Before running the application, make sure you have:

* Python 3.11+
* Node.js 18+
* PostgreSQL
* npm

## Backend Setup

Navigate to the backend:

```powershell
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=postgresql://postgres:<password>@localhost:8001/enterprise_ai
```

Do not commit the `.env` file to Git.

The repository should contain `.env.example` instead:

```env
DATABASE_URL=postgresql://postgres:<password>@localhost:8001/enterprise_ai
```

### Database

Create the PostgreSQL database:

```sql
CREATE DATABASE enterprise_ai;
```

Make sure PostgreSQL is running before starting the backend.

Verify PostgreSQL if necessary:

```powershell
Get-Service postgresql*
```

Start the backend from the project root or backend directory according to the project's module configuration.

For example:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

The API will be available at:

```text
http://127.0.0.1:8080
```

FastAPI documentation:

```text
http://127.0.0.1:8080/docs
```

## Frontend Setup

Open another terminal and navigate to the frontend:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create the frontend environment file if required:

```env
VITE_API_BASE_URL=http://127.0.0.1:8080
```

Start the development server:

```powershell
npm run dev
```

The frontend will normally be available at:

```text
http://localhost:5173
```

## API Endpoints

### Get Processes

```http
GET /processes
```

Returns the available business processes.

### Run AI Analysis

```http
POST /analysis/process/{process_id}/run
```

Runs AI analysis for all activities belonging to a process.

Example:

```text
POST /analysis/process/2/run
```

The endpoint removes previous AI opportunities for the process before storing the newly generated analysis. This makes repeated analysis runs safe and prevents duplicate AI opportunity records.

### Get Process Analysis

```http
GET /analysis/process/{process_id}
```

Returns the stored AI opportunities for a process.

### Get Summary

```http
GET /analysis/summary/{process_id}
```

Returns:

* Executive summary
* Automation level
* Workforce impact
* Skill gaps
* Reskilling recommendations
* Role-level impact

### Get Skill Gaps

```http
GET /analysis/skill-gaps/{process_id}
```

Returns current skills, required future skills, and identified gaps for affected roles.

### Get Recommendations

```http
GET /analysis/recommendations/{process_id}
```

Returns prioritized reskilling recommendations.

## Example Workflow

A typical analysis workflow is:

```text
1. Select a business process
          ↓
2. Run AI Analysis
          ↓
3. Analyze process activities
          ↓
4. Store AI opportunities
          ↓
5. Calculate workforce impact
          ↓
6. Normalize and compare skills
          ↓
7. Identify skill gaps
          ↓
8. Generate reskilling recommendations
          ↓
9. Display results in dashboard
```

## Re-running Analysis

The `POST /analysis/process/{process_id}/run` endpoint is designed to be repeatable.

Before generating new results, the backend deletes the previous AI opportunity records associated with the process activities.

This prevents a second click on **Run AI Analysis** from creating duplicate records.

The flow is:

```text
Existing analysis
       ↓
Delete previous opportunities
       ↓
Run AI analysis
       ↓
Save new opportunities
       ↓
Commit transaction
```

## Data Model

The `ai_opportunities` table stores the generated analysis for each activity.

Important fields include:

```text
activity_id
description
ai_capability
automation_potential
human_involvement
business_benefit
risk
role_impact
skill_impact
```

`skill_impact` is stored as PostgreSQL `JSONB` because an activity can require multiple future skills.

Example:

```json
[
  "Data Analysis",
  "Machine Learning"
]
```

## Error Handling

The backend handles common analysis failures by:

* Returning `404` when a process does not exist.
* Returning `404` when a process has no activities.
* Rolling back the database transaction if saving analysis fails.
* Returning a `500` response with the database error when persistence fails.

The frontend provides loading and error states when the API is unavailable or analysis cannot be loaded.

## Development Notes

The application separates responsibilities into:

* API routes for HTTP requests
* AI services for analysis
* Database models for persistence
* Skill-gap logic for workforce analysis
* React components for dashboard presentation

This separation makes it easier to extend the platform with additional AI capabilities, processes, roles, skills, and analysis types.

## Security

Do not commit secrets or credentials.

The following should remain local:

```text
.env
.venv/
node_modules/
```

Use `.env.example` to document required environment variables without exposing real credentials.

## Future Improvements

Potential future improvements include:

* Authentication and role-based access
* Background processing for long-running AI analysis
* Analysis history and versioning
* Charts for workforce impact
* Process comparison
* Exportable reports
* Additional AI providers/models
* Human approval workflows
* More advanced skill taxonomy and matching
* Production deployment with Docker

## Status

The current implementation supports the complete workflow from business-process selection through AI analysis, workforce impact assessment, skill-gap detection, and reskilling recommendations.
