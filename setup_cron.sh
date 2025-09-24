#!/bin/bash

# Setup script for weekly JIRA ticket upload cron job
# This script adds a cron job to run every Monday at 9 AM

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/jira_uploader.py"

echo "Setting up weekly cron job for JIRA ticket upload..."

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed or not in PATH"
    exit 1
fi

# Check if the Python script exists
if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "Error: jira_uploader.py not found at $PYTHON_SCRIPT"
    exit 1
fi

# Make the Python script executable
chmod +x "$PYTHON_SCRIPT"

# Create a temporary cron file
TEMP_CRON_FILE=$(mktemp)

# Get current crontab (ignore errors if no crontab exists)
crontab -l 2>/dev/null > "$TEMP_CRON_FILE" || true

# Check if our job already exists
if grep -q "jira_uploader.py" "$TEMP_CRON_FILE"; then
    echo "JIRA uploader cron job already exists. Updating..."
    # Remove existing job
    grep -v "jira_uploader.py" "$TEMP_CRON_FILE" > "${TEMP_CRON_FILE}.tmp"
    mv "${TEMP_CRON_FILE}.tmp" "$TEMP_CRON_FILE"
fi

# Add the new cron job (every Monday at 9 AM)
echo "0 9 * * 1 cd $SCRIPT_DIR && python3 $PYTHON_SCRIPT >> $SCRIPT_DIR/cron.log 2>&1" >> "$TEMP_CRON_FILE"

# Install the new crontab
crontab "$TEMP_CRON_FILE"

# Clean up
rm "$TEMP_CRON_FILE"

echo "Cron job installed successfully!"
echo "The script will run every Monday at 9:00 AM"
echo "Logs will be written to $SCRIPT_DIR/cron.log"
echo ""
echo "To view current cron jobs: crontab -l"
echo "To remove the cron job: crontab -e (then delete the jira_uploader.py line)"
echo ""
echo "Before the first run, make sure to:"
echo "1. Update .env with your JIRA credentials"
echo "2. Install Python dependencies: pip3 install -r requirements.txt"
echo "3. Create your CSV file with the required columns"