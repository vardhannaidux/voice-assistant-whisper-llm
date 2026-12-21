# Voice Assistant

Speak in any language and hear the answer. Whisper turns your speech into text, an LLM
writes the reply, and the browser reads it aloud. Conversations are saved.

```text
Browser (React) --audio--> FastAPI --> Groq Whisper --> Groq LLM
      ^                       |
      +---- text reply -------+--> PostgreSQL (or SQLite locally)
```

No AI model runs on your computer, so the app needs little memory.

## Folders

```text
backend/
  app/main.py         App setup, CORS, health check
  app/routes.py       API endpoints
  app/groq_client.py  Whisper and LLM calls
  app/database.py     Connection and tables
  app/config.py       Environment variables
  tests/              API tests (no API key needed)
frontend/
  src/App.tsx         Page state and actions
  src/api.ts          Backend calls
  src/useRecorder.ts  Microphone recording
  src/speech.ts       Reading replies aloud
  src/components/     Sidebar, message list, talk button
database/schema.sql   Supabase tables
render.yaml           Render settings
```

## Run locally

You need Python 3.13+ and Node 22+. Commands are for PowerShell.

**Backend** (first time):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Put your [Groq API key](https://console.groq.com/keys) in `backend/.env`, then start it:

```powershell
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

**Frontend** (in a second terminal):

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and allow the microphone. API docs are at http://127.0.0.1:8000/docs.

**Tests** (from `backend`):

```powershell
.\.venv\Scripts\python -m unittest discover tests
```

## Environment variables

| Where | Name | Value |
|---|---|---|
| Backend | `GROQ_API_KEY` | Required |
| Backend | `DATABASE_URL` | Supabase connection string. Empty means local SQLite |
| Backend | `CORS_ORIGINS` | Frontend addresses, separated by commas |
| Backend | `WHISPER_MODEL`, `LLM_MODEL` | Optional model overrides |
| Frontend | `VITE_API_URL` | Backend address. Already set for local use |

Never commit `.env`. It is in `.gitignore`.

## Deploy

**1. GitHub.** Create an empty repository, then from the project root:

```powershell
git init -b main
git add .
git commit -m "Voice assistant"
git remote add origin https://github.com/YOUR-NAME/YOUR-REPO.git
git push -u origin main
```

**2. Supabase.** Create a project and run `database/schema.sql` in the SQL Editor. Click
**Connect** and copy the **Session pooler** connection string. Replace
`[YOUR-PASSWORD]`, including the brackets, with your database password.

**3. Render.** Choose **New > Blueprint** and select the repository. Render reads `render.yaml`
and asks for `GROQ_API_KEY`, `DATABASE_URL` and `CORS_ORIGINS`. Use `http://localhost:5173` for
`CORS_ORIGINS` for now. When it is live, `https://YOUR-API.onrender.com/health` returns `ok`.

**4. Vercel.** Import the repository, set **Root Directory** to `frontend`, and add
`VITE_API_URL` = `https://YOUR-API.onrender.com`. Vercel detects Vite by itself.

**5. Connect them.** In Render, change `CORS_ORIGINS` to your Vercel address, for example
`https://your-app.vercel.app`.

After this, each push to `main` redeploys both.

## Good to know

- There is no login. Each browser gets a random ID that links it to its own conversations, so
  clearing browser data loses access to them.
- Anyone with the public address can use your Groq quota. Add a login or rate limit before
  sharing it widely.
- Render's free service sleeps when idle, so the first request can take about a minute.
- Recordings stop after 60 seconds. Audio is sent to Groq and is not stored by this app.
- Reply voices come from the device. If it has no voice for a language, speech may sound wrong
  or be silent.
