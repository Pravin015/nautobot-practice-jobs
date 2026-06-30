# Setup Guide — Push Jobs to GitHub & Sync with Nautobot

## Step 1: Create a GitHub Repository

1. Go to https://github.com/new
2. Repository name: `nautobot-practice-jobs`
3. Set to **Public** (or Private if you add credentials in Nautobot)
4. Check "Add a README"
5. Click **Create repository**

## Step 2: Push the Job Files

```bash
# Clone your new repo
git clone https://github.com/YOUR_USERNAME/nautobot-practice-jobs.git
cd nautobot-practice-jobs

# Create the jobs directory
mkdir jobs

# Copy the job files (from training materials)
cp /path/to/github-jobs/jobs/*.py jobs/

# Commit and push
git add .
git commit -m "Add practice Nautobot jobs"
git push origin main
```

## Step 3: Add Git Repository in Nautobot

1. Open Nautobot: http://localhost:8088
2. Login: admin / admin
3. Navigate to: **Extensibility → Git Repositories**
4. Click **+ Add**
5. Fill in:

| Field | Value |
|-------|-------|
| Name | `My Practice Jobs` |
| Remote URL | `https://github.com/YOUR_USERNAME/nautobot-practice-jobs.git` |
| Branch | `main` |
| Provides | Check **Jobs** |

6. Click **Create**
7. Nautobot will sync and discover your jobs

## Step 4: Enable the Jobs

1. Go to **Jobs → Jobs**
2. You should see all 6 practice jobs listed
3. For each job, click the job name → click **Edit**
4. Check **Enabled** → Save
5. Now you can run them!

## Step 5: Edit → Push → Re-Sync Workflow

This is the key workflow students should practice:

```bash
# 1. Edit a job file locally
code jobs/job02_device_report.py

# 2. Complete the TODO sections

# 3. Commit and push
git add .
git commit -m "Complete TODO sections in job02"
git push origin main

# 4. In Nautobot UI: Extensibility → Git Repositories
#    Click on your repo → click "Sync"

# 5. Go to Jobs → Jobs → Run your updated job
```

## Troubleshooting

### "No jobs discovered"
- Check that `register_jobs()` is called at the bottom of each file
- Ensure the file has no syntax errors
- Re-sync the Git repository

### "Job not enabled"
- Go to Jobs → Jobs → click the job → Edit → check Enabled

### "Import error"
- Check the Nautobot container logs:
  ```bash
  docker logs nautobot_docker_compose-nautobot-1 --tail 50
  ```
- Common issues: wrong import paths, missing models

### "Git sync failed"
- Verify the repo URL is correct and accessible
- For private repos, add credentials in the Git Repository settings
- Check branch name matches (main vs master)
