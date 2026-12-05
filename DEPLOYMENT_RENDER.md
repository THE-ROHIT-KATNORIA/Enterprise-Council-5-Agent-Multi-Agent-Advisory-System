# Deploying Enterprise Council to Render

This repository is pre-configured for deployment on [Render](https://render.com).

---

## Deployment Options

### Option 1: Fast Web Service (Recommended)

1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "feat: production deployment for Render"
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git push -u origin main
   ```

2. **Create New Web Service on Render**:
   - Go to the [Render Dashboard](https://dashboard.render.com/).
   - Click **New +** and select **Web Service**.
   - Connect your GitHub repository.

3. **Configure Service Settings**:
   - **Name**: `enterprise-council` (or your preferred name)
   - **Environment**: `Python 3`
   - **Region**: Any (e.g. `Oregon (US West)` or `Frankfurt`)
   - **Branch**: `main`
   - **Build Command**:
     ```bash
     pip install --upgrade pip && pip install -r requirements.txt
     ```
   - **Start Command**:
     ```bash
     uvicorn server:app --host 0.0.0.0 --port $PORT
     ```
   - **Plan**: `Free`

4. **Add Environment Variables**:
   Under **Environment Variables** in Render, add the following key-value pairs:

   | Key | Value | Description |
   |---|---|---|
   | `PYTHON_VERSION` | `3.11.9` | Ensures Python 3.11 runtime |
   | `MODEL` | `gemini/gemini-3.5-flash-lite` | Google Gemini AI Studio model |
   | `GEMINI_API_KEY` | `your_gemini_ai_studio_api_key` | Your Google AI Studio API Key |
   | `CREWAI_TELEMETRY_OPT_OUT` | `true` | Disables telemetry prompts |
   | `OTEL_SDK_DISABLED` | `true` | Disables tracing overhead |
   | `POSTGRES_HOST` | `ep-steep-base-bbfmskha.c-15.us-east-1.aws.neon.tech` | Neon DB Host |
   | `POSTGRES_PORT` | `5432` | Neon DB Port |
   | `POSTGRES_DB` | `neondb` | Neon Database |
   | `POSTGRES_USER` | `neondb_owner` | Neon User |
   | `POSTGRES_PASSWORD` | `your_neon_password` | Neon Database Password |
   | `POSTGRES_SSLMODE` | `require` | SSL mode for cloud PostgreSQL |

5. Click **Deploy Web Service**.

---

### Option 2: Blueprint Deployment (One-Click with `render.yaml`)

Because this repo includes a `render.yaml` file:
1. In Render Dashboard, click **New +** -> **Blueprint**.
2. Connect your GitHub repository.
3. Render will read `render.yaml` automatically, set up the web service, and prompt you to input the secret keys (`GEMINI_API_KEY`, `POSTGRES_PASSWORD`).
4. Click **Apply**.

---

## Verifying Deployment

Once deployed, Render provides a public URL (e.g., `https://enterprise-council.onrender.com`):
- **Web UI**: `https://<your-render-app>.onrender.com/`
- **Swagger API Docs**: `https://<your-render-app>.onrender.com/docs`
- **Health Check**: `https://<your-render-app>.onrender.com/health` (Returns `{"status": "ONLINE"}`)
