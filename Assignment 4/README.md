# Assignment 4 — Supabase Auth with FastAPI

This API uses Supabase Auth for signup, login, token verification, and logout. The task routes use PostgreSQL and remain public. A shared FastAPI dependency verifies bearer tokens for the profile, dashboard, and logout routes.

## Run locally

Install Docker Desktop with Docker Compose and create a Supabase project with email and password authentication enabled. For immediate login after signup, turn off **Confirm email** in the practice project's email provider settings.

From the repository root in PowerShell:

```powershell
cd "Assignment 4"
Copy-Item .env.example .env
```

Edit `.env` before starting the stack.

| Variable | Value |
| --- | --- |
| `SUPABASE_URL` | Project URL, such as `https://your-project-ref.supabase.co` |
| `SUPABASE_KEY` | Project's publishable or anon key |
| `POSTGRES_PASSWORD` | Local database password. Use a random alphanumeric value so it fits the connection URL. |
| `DATABASE_URL` | For running Python outside Docker. Compose supplies its own URL using the host `db`. |
| `PORT` | The example uses 3000. Compose publishes port 3000 directly in `compose.yaml`. |

Keep real credentials in the Git-ignored `.env`. Start the API and database with:

```powershell
docker compose up -d --build --wait
```

Check [server health](http://localhost:3000/health) and open [Swagger UI](http://localhost:3000/docs).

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
