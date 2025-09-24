# GitHub Actions Setup Guide

## Step-by-Step GitHub Configuration

### 1. Push Repository to GitHub

```bash
git init
git add .
git commit -m "Initial commit: JIRA automation setup"
git remote add origin https://github.com/yourusername/jira-auto-tickets.git
git push -u origin main
```

### 2. Configure GitHub Secrets

1. Go to your GitHub repository
2. Click on **Settings** tab
3. In the left sidebar, click **Secrets and variables** → **Actions**
4. Click **New repository secret** and add each of the following:

| Secret Name | Value | Example |
|-------------|-------|---------|
| `JIRA_URL` | Your JIRA instance URL | `https://mycompany.atlassian.net` |
| `JIRA_USERNAME` | Your JIRA email | `user@company.com` |
| `JIRA_API_TOKEN` | Your JIRA API token | `ATATT3xFfGF0wIZ45-WbU...` |
| `JIRA_PROJECT_KEY` | Your JIRA project key | `PROJ` |

### 3. Get Your JIRA API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click **Create API token**
3. Give it a label (e.g., "GitHub Actions JIRA Uploader")
4. Copy the token and save it as `JIRA_API_TOKEN` secret

### 4. Prepare Your CSV File

1. Rename `example_tickets.csv` to `tickets.csv`
2. Update it with your actual ticket data
3. Commit and push the file:

```bash
git add tickets.csv
git commit -m "Add ticket data"
git push
```

### 5. Verify Setup

1. Go to the **Actions** tab in your repository
2. You should see the "JIRA Weekly Ticket Upload" workflow
3. Click **Run workflow** to test it manually
4. Check the logs to ensure it runs successfully

### 6. Schedule Configuration

The workflow is set to run every Monday at 9:00 AM UTC. To change this:

1. Edit `.github/workflows/jira-upload.yml`
2. Modify the cron schedule:
   ```yaml
   schedule:
     - cron: '0 9 * * 1'  # Monday 9 AM UTC
   ```
3. Use https://crontab.guru/ to generate different schedules

### 7. Monitoring

- **View runs**: Actions tab shows all execution history
- **Download logs**: Click on any run to see detailed logs
- **Artifacts**: Last run date and logs are preserved between runs
- **Notifications**: GitHub can email you on workflow failures

## Timezone Considerations

The workflow uses UTC time. To run at 9 AM in your local timezone:

| Timezone | Cron Expression |
|----------|----------------|
| EST (UTC-5) | `'0 14 * * 1'` |
| PST (UTC-8) | `'0 17 * * 1'` |
| CET (UTC+1) | `'0 8 * * 1'` |

## Security Best Practices

- ✅ Never commit API tokens to the repository
- ✅ Use GitHub Secrets for all sensitive data
- ✅ Regularly rotate API tokens
- ✅ Limit API token permissions in JIRA
- ✅ Use repository secrets (not environment secrets) for better security