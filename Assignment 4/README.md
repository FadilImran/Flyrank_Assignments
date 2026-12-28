# Assignment 4 — Supabase Auth with FastAPI

This API uses Supabase Auth for signup, login, token verification, and logout. The task routes use PostgreSQL and remain public. A shared FastAPI dependency verifies bearer tokens for the profile, dashboard, and logout routes.

## Run locally

Install Docker Desktop with Docker Compose and create a Supabase project with email and password authentication enabled. For immediate login after signup, turn off **Confirm email** in the practice project's email provider settings.

In PowerShell, clone the repository and create your local configuration. If you already have a clone, start at the repository root and skip the first two commands.

```powershell
git clone https://github.com/FadilImran/Flyrank_Assignments.git flyrank-assignments
cd flyrank-assignments
cd "Assignment 4"
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Open `.env` and fill in the first three settings below. Find the project URL and public key in the Supabase project dashboard. Use the base URL without a `/rest/v1` suffix.

| Variable | Value |
| --- | --- |
| `SUPABASE_URL` | Project URL, such as `https://your-project-ref.supabase.co` |
| `SUPABASE_KEY` | Project's publishable or anon key |
| `POSTGRES_PASSWORD` | Local database password. Use a random alphanumeric value so it fits the connection URL. |
| `DATABASE_URL` | For running Python outside Docker. Compose supplies its own URL using the host `db`. |

Keep real credentials in the Git-ignored `.env`. Start the API and database with:

```powershell
docker compose up -d --build --wait
```

Open [Swagger UI](http://localhost:3000/docs). The default host port is 3000. If it is busy, change the host side of the port mapping in `compose.yaml` (for example, `"3001:3000"`) and use that port in the URLs below.

## Check the running API

Run these PowerShell commands before logging in:

```powershell
curl.exe -i http://localhost:3000/health
curl.exe -i http://localhost:3000/public/info
curl.exe -i http://localhost:3000/protected/profile
```

Expect `200` with `{"status":"ok"}`, `200` with a welcome message, and `401` with `{"error":"Access token required"}`, respectively. If startup fails, check `docker compose logs --tail 30 api db`. Run `docker compose down` when finished to stop the stack and keep the local PostgreSQL volume.

## Authentication endpoints

| Method | Path | Bearer token | Success |
| --- | --- | --- | --- |
| POST | `/auth/signup` | No | 201 with user details |
| POST | `/auth/login` | No | 200 with access and refresh tokens |
| GET | `/public/info` | No | 200 with a welcome message |
| GET | `/protected/profile` | Yes | 200 with ID, email, and creation date |
| GET | `/protected/dashboard` | Yes | 200 with a personalized greeting |
| POST | `/auth/logout` | Yes | 204 with an empty body |

## Test in Swagger UI

1. Expand **POST /auth/signup**, click **Try it out**, enter your email and password in the JSON body, and click **Execute**. Confirm your email if the project requires it.
2. Run **POST /auth/login** with the same credentials and copy the `access_token` value.
3. Click **Authorize**, paste the token without the `Bearer` prefix, select **Authorize**, then **Close**. Swagger sends the authorization header for protected requests.
4. Execute **GET /protected/profile** and **GET /protected/dashboard**. Both should return 200. Authorize with a token changed by one character to check that the profile returns 401.
5. Restore the original token and run **POST /auth/logout**. This revokes the current session's refresh token. An issued access token can remain valid until it expires. Clear the saved token in Swagger using **Authorize → Logout**.

Missing or empty login fields return 400. Incorrect credentials, missing bearer headers, and invalid or expired access tokens return 401.

![Swagger UI showing a successful protected profile request with the token and user details redacted](swagger-authorized.png)
