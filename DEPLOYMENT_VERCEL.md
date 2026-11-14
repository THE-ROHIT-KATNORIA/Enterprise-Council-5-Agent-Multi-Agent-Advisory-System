# Deploying Enterprise Council Frontend to Vercel

You can host the frontend on [Vercel](https://vercel.com) for free with global CDN caching.

---

### Step 1: Push latest changes to GitHub
The repository already includes `vercel.json`:
```bash
git add .
git commit -m "feat: add vercel frontend support"
git push origin main
```

---

### Step 2: Import Project on Vercel
1. Go to [vercel.com/new](https://vercel.com/new).
2. Select your GitHub repository: `THE-ROHIT-KATNORIA/Enterprise-Council-5-Agent-Multi-Agent-Advisory-System`.
3. In **Project Configuration**:
   - **Framework Preset**: `Other`
   - **Root Directory**: `./` (leave default, `vercel.json` automatically sets output directory to `static`)
4. Click **Deploy**.

---

### Step 3: Connect Frontend to Render Backend
Once deployed, open your Vercel website (e.g., `https://enterprise-council.vercel.app`):
1. In the bottom-left of the sidebar, click **"API Host"**.
2. Enter your Render backend URL (e.g. `https://enterprise-council.onrender.com`).
3. That's it! Your Vercel frontend is now connected to your persistent Render AI backend.
