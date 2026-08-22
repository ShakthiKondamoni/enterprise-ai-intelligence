# Enterprise AI Intelligence — Frontend

React + TypeScript + Vite frontend for the Enterprise AI Intelligence project.

## Run

```powershell
npm install
npm run dev
```

Frontend:

http://localhost:5173

Backend expected at:

http://127.0.0.1:8080

## Environment

Copy `.env.example` to `.env` if you want to configure the backend URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8080
```

## API routes used

- `GET /processes/`
- `GET /analysis/summary/{process_id}`
- `GET /analysis/process/{process_id}`
- `GET /analysis/skill-gaps/{process_id}`
- `GET /analysis/recommendations/{process_id}`

The dashboard treats the last two endpoints as optional. If they are unavailable, it falls back to skill-gap and recommendation information already contained in the summary response.

## Build

```powershell
npm run build
```

## Lint

```powershell
npm run lint
```
