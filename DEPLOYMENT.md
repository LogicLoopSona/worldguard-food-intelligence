# LIVE DEPLOYMENT — step-by-step, no terminal required

## Step 1 — Upload the application to GitHub

Repository: https://github.com/LogicLoopSona/worldguard-food-intelligence

1. Download and **extract** `WORLDGUARD_Build_Complete.zip` on your computer.
2. Open the extracted **`WORLDGUARD_Build_Complete`** folder and select **all files and folders inside it** (`app.py`, `data`, `worldguard`, `.streamlit`, `requirements.txt`, etc.). Do **not** upload only the `.zip` file, and do not upload the outer parent directory as one nested folder.
3. Open the GitHub repository URL. On the empty repository page, use **uploading an existing file**; if you see a populated repository, use **Add file → Upload files**.
4. Drag the selected extracted files and folders into the upload area.
5. Review the filenames and directory hierarchy. `app.py` and `requirements.txt` must be directly under repository root.
6. Enter a truthful commit message, e.g. `feat: add tested WORLDGUARD prototype` and commit to the repository. Never manufacture earlier commit dates or pretend AI-generated code was authored without assistance.

GitHub's official browser-upload instructions: https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository

### Optional command-line upload

If Git is installed on Windows, macOS or Linux, you can use a fresh local Git repository after extracting the ZIP:

```bash
git init
git branch -M main
git add .
git commit -m "feat: add tested WORLDGUARD prototype"
git remote add origin https://github.com/LogicLoopSona/worldguard-food-intelligence.git
git push -u origin main
```

If the GitHub repo already contains commits, `git push` may reject due to unrelated histories. In that case use GitHub's web file uploader or clone the existing repo first; **do not force-push or destroy existing history**.

## Step 2 — Link GitHub to Streamlit Community Cloud

1. Open https://share.streamlit.io/user/logicloopsona
2. Sign in, using **Continue with GitHub**. If the repository is not offered, see **Settings → Connected GitHub account / Source control** and authorize the `LogicLoopSona` account.
3. Click **Create app** → **Deploy a public app from GitHub** (labels can change).
4. Set:

| Field | Value |
|---|---|
| Repository | `LogicLoopSona/worldguard-food-intelligence` |
| Branch | `main` |
| Main file path | `app.py` |
| App URL | Choose a free address, if available |

5. Click **Deploy**. Streamlit uses `requirements.txt` to install dependencies and reads `.streamlit/config.toml` for colors.
6. Copy the **actual** `https://...streamlit.app` URL after deployment. **A Streamlit profile URL is not the live app URL.**

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## Step 3 — Judges' public-link acceptance test

- Open the live app URL in an **Incognito** browser window **while logged out**.
- If the page is private or shows a login prompt, change Streamlit sharing to public.
- Open each of the eight sidebar pages.
- Select India, then Pakistan; verify country score charts change.
- Set scenario price +20; verify hypothetical GFVS increases and resets correctly.
- Change Early Warnings thresholds; verify the table changes.
- On Data Explorer, download the sample CSV successfully.
- On World Bank Context, click Fetch; if it fails, the UI should show a nonfatal API error.
- Test on mobile width, and check Streamlit **Manage app → Logs** for errors.
- Keep the deployment running for the competition's required hosting period.

## Common problems and fixes

**Repository not listed:** ensure GitHub is connected to Streamlit, repository access is authorized, and repo is visible.

**Main file path invalid:** check `app.py` is at repository root, not inside a nested extracted folder.

**No module named streamlit/plotly:** confirm `requirements.txt` is in repository root and redeploy.

**No module named worldguard:** make sure the `worldguard/` directory and its `__init__.py` are present.

**Missing CSV error:** make sure `data/demo_countries.csv` and `data/demo_india.csv` were uploaded.

**Public app still not accessible:** inspect logs, sharing visibility, and deployment status before submitting.

**World Bank endpoint fails:** optional external API; the synthetic demo app should remain functional.
