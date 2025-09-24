# JIRA Auto Tickets

Automated weekly upload of CSV tickets to JIRA with date progression using GitHub Actions.

## Setup

### GitHub Actions (Recommended)

1. **Push this repository to GitHub**

2. **Set up GitHub Secrets:**
   Go to your repository → Settings → Secrets and variables → Actions, and add:

   - `JIRA_URL`: https://your-domain.atlassian.net
   - `JIRA_USERNAME`: your-email@domain.com
   - `JIRA_API_TOKEN`: your-jira-api-token
   - `JIRA_PROJECT_KEY`: YOUR_PROJECT

3. **Create your CSV file:**
   Rename `example_tickets.csv` to `tickets.csv` and customize with your tickets

4. **The workflow runs automatically every Sunday at 9 PM UTC**
   - You can also trigger it manually from the Actions tab
   - Logs and run history are preserved in GitHub

### Local Setup (Alternative)

1. **Install dependencies:**

   ```bash
   pip3 install -r requirements.txt
   ```

2. **Configure JIRA credentials in `.env`:**

   ```
   JIRA_URL=https://your-domain.atlassian.net
   JIRA_USERNAME=your-email@domain.com
   JIRA_API_TOKEN=your-api-token
   JIRA_PROJECT_KEY=YOUR_PROJECT
   ```

3. **Set up weekly scheduling with cron:**
   ```bash
   ./setup_cron.sh
   ```

## How It Works

- Each week, the script reads your CSV and creates JIRA tickets
- Start and End dates automatically increment by one week from the previous run
- All tickets are designed to be one week long
- Tracks the last run date to calculate proper date offsets
- Logs all operations to `jira_uploader.log` and `cron.log`

## Manual Run

```bash
python3 jira_uploader.py
```

## CSV Format

The CSV should contain these columns:

- **Summary**: Ticket title
- **Description**: Ticket description
- **Parent**: Parent ticket key (optional)
- **Sprint**: Sprint ID (numeric, optional)
- **Labels**: Comma-separated labels (optional)
- **Priority**: High/Medium/Low (optional)
- **Story Points**: Numeric estimate (optional)
- **Assignee**: User email (optional)
- **Start Date**: YYYY-MM-DD format
- **End Date**: YYYY-MM-DD format

## Notes

- Story Points field may require customization for your JIRA instance (customfield_10016)
- Sprint field uses customfield_10020 (may need adjustment for your JIRA)
- Custom date fields can be added if needed for your JIRA setup
- GitHub Actions runs every Sunday at 9 PM UTC (adjust timezone in workflow file)
- Logs and artifacts are retained for 30-90 days

## Troubleshooting

- Check the Actions tab in GitHub for run logs
- Verify GitHub Secrets are set correctly
- Ensure your CSV file is named `tickets.csv` in the repository root
- Custom field IDs may need adjustment for your JIRA instance
