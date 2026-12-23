# Formline

Clients can browse architecture studios, send project briefs and choose when to share contact details. Studios can reply and update inquiry statuses.

## Run with one command

Use Docker Compose v2.20+ from the project root in Bash or WSL. On first setup, create the environment file and set a URL-safe `POSTGRES_PASSWORD` in `backend/.env`.

```bash
cp -n backend/.env.example backend/.env
```

Start PostgreSQL, FastAPI and Next.js together. The backend applies migrations automatically.

```bash
docker compose up --build -d --wait
```

### Demo accounts

Seed a fresh development database once.

```bash
docker compose exec backend python src/seed.py
```

[Sign in](http://localhost:3000/login) as a client (`maya@example.org`) or studio (`courtyard@example.org`) with the password printed by the seed script.

## Docker commands

```bash
docker compose ps
docker compose logs -f frontend backend
docker compose exec backend alembic upgrade head
docker compose down
```

**Reset deletes all accounts, sessions, inquiries and messages before reseeding.**

```bash
docker compose exec backend python src/seed.py --reset
```

## Local development

Run the backend and frontend in separate terminals.

```bash
docker compose stop frontend backend
docker compose up -d --wait db
cd backend
uv sync --frozen
uv run alembic upgrade head
uv run uvicorn backend.main:app --app-dir src --reload --port 8000
```

```bash
cd frontend
pnpm install --frozen-lockfile
pnpm dev
```

## Tests and checks

Run all backend tests in Docker. Pytest removes the temporary database schema after the run.

```bash
docker compose run --rm --build tests
```

Local checks

```bash
(cd backend && uv run pytest -q)
(cd frontend && pnpm lint && pnpm exec tsc --noEmit)
```

## Main decisions

- FastAPI routes handle HTTP, services enforce business rules, and repositories scope queries to the signed-in user. This keeps access checks consistent across inquiry actions.
- Next.js forwards API calls to FastAPI so the browser uses one origin for pages and authentication cookies.
- Short-lived access tokens avoid a session lookup on every request. Rotating the refresh cookie extends active sessions and lets the backend detect reuse.
- PostgreSQL stores the first studio reply time so later messages cannot change the response-time metric. Pytest runs migrations in a temporary schema to exercise the same database behavior safely.

## What I skipped

- **Live updates.** The inbox fetches data over HTTP. A reply from another user can stay invisible until the inbox reloads.
- **Server-side search.** The browser filters studios by name and project type after downloading the full directory. The inbox API filters by status but cannot search brief text.
- **Flexible sorting and pagination.** Studios appear alphabetically in one response. The inbox supports offset pagination and lists newest inquiries first, so a fresh reply to an older brief can stay buried.
- **Browser automation.** The backend suite checks API behavior. Cross-role browser flows and mobile layouts still need manual verification.

## What I would do next

1. **Deliver live inbox updates over WebSockets.** After a message or status change commits, publish an event through a shared broker such as Redis Pub/Sub. Each API instance subscribes and forwards updates only to authorized clients and studios connected to it. This publisher-subscriber model works across workers, clusters and separate hosts that share the broker. On reconnect, reload the inbox from PostgreSQL through the API to catch missed events.
2. **Improve listing order.** Default the inbox to latest activity so a new reply brings an older inquiry back to the top. Let users sort inquiries by creation date and studios by name or minimum budget. Use the record ID to break ties and add cursor pagination to both listings.
3. **Move search into the API.** Search studios by name and filter by project type and budget. Let users search their own inquiries by city or brief text. Apply access rules, filters and sorting before pagination so results cover all matching records.
4. **Automate the highest-risk browser flow once the UI settles.** Use separate client and studio sessions to verify that the studio sees contact details only after the client shares them.

## Estimated time budget

**Total budget of 7 hr 40 min to 7 hr 50 min**, including manual testing. Milestones come from December 2026 commit and file timestamps. The durations are planning estimates. Active work time was not tracked separately.

| Step | Milestone (IST) | Work | Estimated time |
| --- | --- | --- | ---: |
| 1 | 16 Dec, 19:02 | Docker initialization for PostgreSQL and FastAPI | 10 min |
| 2 | 16 Dec, 19:29 | Product setup with FastAPI, configuration, logging and a health endpoint | 15 min |
| 3 | 17 Dec, 17:18 | Backend models for clients, studios, inquiries and messages | 25 min |
| 4 | 18 Dec, 11:37 | Write, run and verify the initial authentication and inquiry tests | 30 min |
| 5 | 18 Dec, 16:38 | First-reply migration, authentication and inquiry APIs, and isolated pytest fixtures | 2 hr 30 min |
| 6 | 18 Dec, 17:18 | Studio directory API, seed script, refresh token rotation and session tests | 40 min |
| 7 | 18 Dec, 21:51 | Frontend login, studio directory and inquiry screens, including mobile layouts | 2 hr |
| 8 | 18 Dec, 22:14 | Full-project Docker Compose integration with automatic migrations | 20 min |
| 9 | 19 Dec, 09:13 | Project documentation covering setup, testing and API examples with expected responses | 15 min |
| 10 | 19 Dec, 09:26 | Final README edits, Docker test command and implementation notes | 15 min |
| 11 | Planned | Manual testing of both roles, inquiry replies, contact sharing and mobile layouts | 20–30 min |

## curl examples

Run in order with the seed password. Use the returned IDs if they differ from the examples. Timestamps and tokens vary.

```bash
API=http://localhost:8000
COOKIES=$(mktemp)
read -rsp 'Seed password: ' PASSWORD && echo
```

### GET /health

```bash
curl -sS "$API/health"
```

**200 OK**

```json
{
  "status": "healthy",
  "timestamp": "2026-12-19T03:43:16.000000",
  "environment": "development",
  "version": "0.1.0"
}
```

### GET /studios

```bash
curl -sS "$API/studios"
```

**200 OK**

```json
[
  {
    "id": 3,
    "name": "Arc Practice",
    "project_types": ["healthcare", "institutional"],
    "minimum_budget": "2000000.00"
  },
  {
    "id": 1,
    "name": "Courtyard Studio",
    "project_types": ["residential", "hospitality"],
    "minimum_budget": "500000.00"
  },
  {
    "id": 2,
    "name": "North Works",
    "project_types": ["commercial", "industrial"],
    "minimum_budget": "1500000.00"
  }
]
```

### POST /auth/login — client

```bash
curl -sS -c "$COOKIES" "$API/auth/login" \
  -H 'Content-Type: application/json' \
  -d "{\"role\":\"client\",\"email\":\"maya@example.org\",\"password\":\"$PASSWORD\"}"
```

**200 OK**

```json
{
  "access_token": "<access-token>",
  "expires_in": 900,
  "token_type": "bearer"
}
```

Login sets the `refresh_token` cookie. Refresh replaces both tokens.

### POST /auth/refresh

```bash
curl -sS -X POST -b "$COOKIES" -c "$COOKIES" "$API/auth/refresh"
```

**200 OK**

```json
{
  "access_token": "<access-token>",
  "expires_in": 900,
  "token_type": "bearer"
}
```

### GET /auth/me

```bash
TOKEN='<access_token from refresh>'
curl -sS "$API/auth/me" -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
{
  "role": "client",
  "id": 1,
  "name": "Maya Rao",
  "email": "maya@example.org",
  "last_login_at": "2026-12-19T03:43:17.149191Z"
}
```

### POST /inquiries

```bash
STUDIO_ID=1  # Courtyard Studio
curl -sS "$API/inquiries" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"studio_id":'"$STUDIO_ID"',"project_type":"residential","city":"Pune",
       "budget":800000,"timeline":"3 months","description":"Design a home office."}'
```

**201 Created**

```json
{
  "studio_id": 1,
  "project_type": "residential",
  "city": "Pune",
  "budget": "800000",
  "timeline": "3 months",
  "description": "Design a home office.",
  "id": 7,
  "created_at": "2026-12-19T03:44:00Z",
  "status": "new",
  "outside_criteria": false,
  "contact_shared_at": null,
  "first_replied_at": null
}
```

### GET /inquiries

```bash
curl -sS "$API/inquiries?status=new&limit=1" -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
[
  {
    "studio_id": 1,
    "project_type": "residential",
    "city": "Pune",
    "budget": "800000.00",
    "timeline": "3 months",
    "description": "Design a home office.",
    "id": 7,
    "created_at": "2026-12-19T03:44:00Z",
    "status": "new",
    "outside_criteria": false,
    "contact_shared_at": null,
    "first_replied_at": null
  }
]
```

### POST /inquiries/{id}/share-contact

```bash
ID=7  # Created inquiry
curl -sS -X POST "$API/inquiries/$ID/share-contact" -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
{
  "studio_id": 1,
  "project_type": "residential",
  "city": "Pune",
  "budget": "800000.00",
  "timeline": "3 months",
  "description": "Design a home office.",
  "id": 7,
  "created_at": "2026-12-19T03:44:00Z",
  "status": "new",
  "outside_criteria": false,
  "contact_shared_at": "2026-12-19T03:45:00Z",
  "first_replied_at": null
}
```

### DELETE /inquiries/{id}/share-contact

The client who owns the inquiry can revoke contact sharing without deleting the inquiry or its messages.

```bash
curl -sS -X DELETE "$API/inquiries/$ID/share-contact" -H "Authorization: Bearer $TOKEN"
```

Returns 200 with the inquiry summary and `contact_shared_at` set to `null`, even if sharing was already off. Subsequent studio requests for the inquiry return `contact: null`. Studios receive 403 and other clients receive 404 when attempting to revoke sharing.

### POST /auth/logout

```bash
curl -sS -X POST -b "$COOKIES" -c "$COOKIES" "$API/auth/logout" -w '%{http_code}\n'
```

**204 No Content** — curl prints `204` with no response body.

### POST /auth/login — studio

```bash
curl -sS -c "$COOKIES" "$API/auth/login" \
  -H 'Content-Type: application/json' \
  -d "{\"role\":\"studio\",\"email\":\"courtyard@example.org\",\"password\":\"$PASSWORD\"}"
```

**200 OK**

```json
{
  "access_token": "<access-token>",
  "expires_in": 900,
  "token_type": "bearer"
}
```

### POST /inquiries/{id}/messages

```bash
TOKEN='<access_token from studio login>'
curl -sS "$API/inquiries/$ID/messages" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"body":"Can you send a floor plan?"}'
```

**201 Created**

```json
{
  "body": "Can you send a floor plan?",
  "id": 9,
  "sender": "studio",
  "created_at": "2026-12-19T03:46:00Z"
}
```

### PATCH /inquiries/{id}/status

```bash
curl -sS -X PATCH "$API/inquiries/$ID/status" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d '{"status":"proposal_sent"}'
```

**200 OK**

```json
{
  "studio_id": 1,
  "project_type": "residential",
  "city": "Pune",
  "budget": "800000.00",
  "timeline": "3 months",
  "description": "Design a home office.",
  "id": 7,
  "created_at": "2026-12-19T03:44:00Z",
  "status": "proposal_sent",
  "outside_criteria": false,
  "contact_shared_at": "2026-12-19T03:45:00Z",
  "first_replied_at": "2026-12-19T03:46:00Z"
}
```

### GET /inquiries/{id}

```bash
curl -sS "$API/inquiries/$ID" -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
{
  "studio_id": 1,
  "project_type": "residential",
  "city": "Pune",
  "budget": "800000.00",
  "timeline": "3 months",
  "description": "Design a home office.",
  "id": 7,
  "created_at": "2026-12-19T03:44:00Z",
  "status": "proposal_sent",
  "outside_criteria": false,
  "contact_shared_at": "2026-12-19T03:45:00Z",
  "first_replied_at": "2026-12-19T03:46:00Z",
  "messages": [
    {
      "body": "Can you send a floor plan?",
      "id": 9,
      "sender": "studio",
      "created_at": "2026-12-19T03:46:00Z"
    }
  ],
  "contact": {
    "email": "maya@example.org",
    "phone": "0000000001"
  }
}
```

### GET /inquiries/reply-stats

```bash
curl -sS "$API/inquiries/reply-stats" -H "Authorization: Bearer $TOKEN"
```

**200 OK**

```json
{
  "median_seconds": 3600
}
```

### End the studio session

```bash
curl -sS -X POST -b "$COOKIES" -c "$COOKIES" "$API/auth/logout" -w '%{http_code}\n'
rm -f "$COOKIES"
unset PASSWORD TOKEN COOKIES
```

**204 No Content**
