# Nautobot Practice Jobs — Training Lab

This repository contains **6 practice Nautobot Jobs** for the 40-Hour Training Program.

## How to Use

### Option 1: Fork & Sync via Git Repository (Recommended)

1. **Fork** this repo to your own GitHub account
2. In Nautobot UI, go to **Extensibility → Git Repositories → Add**
3. Fill in:
   - **Name**: `My Practice Jobs`
   - **URL**: `https://github.com/YOUR_USERNAME/nautobot-practice-jobs.git`
   - **Branch**: `main`
   - **Provides**: check **Jobs**
4. Click **Save** → Nautobot auto-syncs the repo
5. Go to **Jobs → Jobs** and enable each job
6. Edit the files in GitHub, push, re-sync — your changes appear in Nautobot!

### Option 2: Copy into JOBS_ROOT

```bash
# Copy all job files into the Nautobot container
docker cp jobs/. nautobot_docker_compose-nautobot-1:/opt/nautobot/jobs/

# Restart to discover new jobs
docker restart nautobot_docker_compose-nautobot-1
```

## Jobs Overview (Progressive Difficulty)

| # | Job File | Difficulty | Concepts |
|---|----------|-----------|----------|
| 1 | `job01_hello_world.py` | Beginner | Basic Job class, logger, Meta |
| 2 | `job02_device_report.py` | Beginner | Querying models, counting, reporting |
| 3 | `job03_interface_audit.py` | Intermediate | ObjectVar inputs, filtering, validation |
| 4 | `job04_naming_compliance.py` | Intermediate | Regex, StringVar, data compliance |
| 5 | `job05_bulk_ip_allocator.py` | Advanced | IPNetwork, creating objects, error handling |
| 6 | `job06_site_health_dashboard.py` | Advanced | Multi-model queries, JSON output, scheduling |

## Student Instructions

Each job file has **TODO** sections marked clearly. Your tasks:

1. Read the existing code to understand the pattern
2. Complete the TODO sections
3. Push to your GitHub repo
4. Sync in Nautobot and run the job
5. Check the job result logs

## Lab Environment

- **Nautobot URL**: http://localhost:8088
- **Credentials**: admin / admin
- **API Token**: `0123456789abcdef0123456789abcdef01234567`

## Nautobot Job Quick Reference

```python
from nautobot.apps.jobs import Job, register_jobs
from nautobot.apps.jobs import StringVar, IntegerVar, BooleanVar, ObjectVar

class MyJob(Job):
    class Meta:
        name = "My Job Name"
        description = "What this job does"
        has_sensitive_variables = False

    def run(self):
        self.logger.info("Starting job...")
        self.logger.success("Done!")

register_jobs(MyJob)
```

### Logger Methods

| Method | Purpose | Icon |
|--------|---------|------|
| `self.logger.info()` | Informational message | Blue |
| `self.logger.success()` | Success message | Green check |
| `self.logger.warning()` | Warning message | Yellow triangle |
| `self.logger.failure()` | Error/failure message | Red X |

### Common Input Variables

| Variable | Usage |
|----------|-------|
| `StringVar` | Free-text input |
| `IntegerVar` | Number with min/max |
| `BooleanVar` | Checkbox toggle |
| `ObjectVar(model=Device)` | Dropdown to pick a Nautobot object |
| `MultiObjectVar(model=Location)` | Multi-select dropdown |
| `ChoiceVar(choices=...)` | Dropdown with fixed choices |
| `FileVar` | File upload |
