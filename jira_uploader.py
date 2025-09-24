#!/usr/bin/env python3
"""
JIRA CSV Ticket Uploader
Reads CSV file and creates JIRA tickets with weekly date increments
"""

import csv
import json
import logging
import os
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jira_uploader.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class JiraUploader:
    # Starting session number (change this as needed)
    STARTING_SESSION_NUMBER = 5

    def __init__(self):
        self.jira_url = os.getenv('JIRA_URL')
        self.username = os.getenv('JIRA_USERNAME')
        self.api_token = os.getenv('JIRA_API_TOKEN')
        self.project_key = os.getenv('JIRA_PROJECT_KEY')
        self.csv_file = os.getenv('CSV_FILE_PATH', './tickets.csv')
        self.last_run_file = os.getenv('LAST_RUN_FILE', './last_run_date.txt')
        
        if not all([self.jira_url, self.username, self.api_token, self.project_key]):
            raise ValueError("Missing required JIRA credentials in .env file")
        
        self.session = requests.Session()
        self.session.auth = (self.username, self.api_token)
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def get_user_account_id(self, email: str) -> Optional[str]:
        """Get user accountId by email using JIRA API"""
        try:
            url = f"{self.jira_url}/rest/api/3/user/search"
            params = {"query": email}
            response = self.session.get(url, params=params)
            
            if response.status_code == 200:
                users = response.json()
                if users and len(users) > 0:
                    account_id = users[0].get('accountId')
                    # logger.info(f"Found accountId for {email}: {account_id}")
                    return account_id
                else:
                    logger.warning(f"No user found for email: {email}")
                    return None
            else:
                logger.error(f"Failed to search for user {email}: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error searching for user {email}: {e}")
            return None

    def get_last_run_date(self) -> Optional[datetime]:
        """Get the last run date from file"""
        try:
            if os.path.exists(self.last_run_file):
                with open(self.last_run_file, 'r') as f:
                    date_str = f.read().strip()
                    return datetime.strptime(date_str, '%Y-%m-%d')
        except Exception as e:
            logger.warning(f"Could not read last run date: {e}")
        return None

    def save_last_run_date(self, date: datetime):
        """Save the last run date to file"""
        try:
            with open(self.last_run_file, 'w') as f:
                f.write(date.strftime('%Y-%m-%d'))
        except Exception as e:
            logger.error(f"Could not save last run date: {e}")

    def calculate_dates_and_session(self, original_start: str, original_end: str) -> tuple:
        """Calculate new start and end dates based on weeks elapsed, and session number"""
        last_run = self.get_last_run_date()
        today = datetime.now().date()

        try:
            start_date = datetime.strptime(original_start, '%Y-%m-%d').date()
            end_date = datetime.strptime(original_end, '%Y-%m-%d').date()
        except ValueError:
            logger.error(f"Invalid date format. Expected YYYY-MM-DD")
            raise

        # Calculate session number starting from the constant
        session_number = self.STARTING_SESSION_NUMBER

        if last_run:
            # Calculate weeks since last run
            weeks_elapsed = (today - last_run.date()).days // 7
            if weeks_elapsed > 0:
                start_date += timedelta(weeks=weeks_elapsed)
                end_date += timedelta(weeks=weeks_elapsed)
                session_number += weeks_elapsed

        return start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), session_number

    def read_csv(self) -> List[Dict]:
        """Read and parse the CSV file"""
        tickets = []
        try:
            with open(self.csv_file, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    tickets.append(row)
            logger.info(f"Read {len(tickets)} tickets from CSV")
            return tickets
        except FileNotFoundError:
            logger.error(f"CSV file not found: {self.csv_file}")
            raise
        except Exception as e:
            logger.error(f"Error reading CSV: {e}")
            raise

    def create_jira_ticket(self, ticket_data: Dict) -> bool:
        """Create a single JIRA ticket"""
        try:
            # Calculate updated dates and session number
            start_date, end_date, session_number = self.calculate_dates_and_session(
                ticket_data['Start Date'],
                ticket_data['End Date']
            )
            # Prepare JIRA issue data with session-prefixed summary
            original_summary = ticket_data.get('Summary', 'Auto-generated ticket')
            summary_with_session = f"Session {session_number}: {original_summary}"

            issue_data = {
                "fields": {
                    "project": {"key": self.project_key},
                    "summary": summary_with_session,
                    "description": {
                        "type": "doc",
                        "version": 1,
                        "content": [
                            {
                                "type": "paragraph",
                                "content": [
                                    {
                                        "type": "text",
                                        "text": ticket_data.get('Description', '')
                                    }
                                ]
                            }
                        ]
                    },
                    "issuetype": {"name": "Algo Class"},  # Use Algo Class issue type
                }
            }
            
            # Add optional fields if they exist and are not empty
            if ticket_data.get('Parent'):
                issue_data["fields"]["parent"] = {"key": ticket_data['Parent']}
            
            if ticket_data.get('Sprint'):
                # Sprint field expects numeric sprint ID
                try:
                    sprint_id = int(ticket_data['Sprint'])
                    issue_data["fields"]["customfield_10020"] = sprint_id  # Common sprint field ID
                except ValueError:
                    logger.warning(f"Invalid sprint ID '{ticket_data['Sprint']}', skipping sprint assignment")
                except Exception as e:
                    logger.warning(f"Error setting sprint: {e}")
            
            if ticket_data.get('Labels'):
                labels = [label.strip() for label in ticket_data['Labels'].split(',')]
                issue_data["fields"]["labels"] = labels
            
            if ticket_data.get('Priority'):
                issue_data["fields"]["priority"] = {"name": ticket_data['Priority']}
            
            if ticket_data.get('Story Points'):
                # Custom field for story points (field ID varies by instance)
                try:
                    story_points = float(ticket_data['Story Points'])
                    issue_data["fields"]["customfield_10016"] = story_points  # Common story points field ID
                except ValueError:
                    logger.warning(f"Invalid story points '{ticket_data['Story Points']}', skipping")
                except Exception as e:
                    logger.warning(f"Error setting story points: {e}")
            
            if ticket_data.get('Assignee'):
                assignee = ticket_data['Assignee'].strip()
                if '@' in assignee:
                    # Get accountId for email
                    account_id = self.get_user_account_id(assignee)
                    if account_id:
                        issue_data["fields"]["assignee"] = {"accountId": account_id}
                    else:
                        logger.warning(f"Could not find accountId for {assignee}, ticket will be unassigned")
                else:
                    # Try as username
                    issue_data["fields"]["assignee"] = {"name": assignee}
                    logger.info(f"Trying to assign to username: {assignee}")
            
            # Don't set reporter field - let JIRA automatically use the authenticated user
            # Some JIRA instances reject explicit reporter settings
            # Log the intended reporter for reference
            if ticket_data.get('Reporter'):
                logger.info(f"Note: Intended reporter was {ticket_data['Reporter']}, JIRA will use authenticated user")
            
            issue_data["fields"]["customfield_10015"] = start_date  # Start Date field
            issue_data["fields"]["duedate"] = end_date    # End Date field
            # Create the ticket
            url = f"{self.jira_url}/rest/api/3/issue"
            response = self.session.post(url, data=json.dumps(issue_data))
            
            if response.status_code == 201:
                ticket_key = response.json()['key']
                logger.info(f"Created ticket: {ticket_key} (Dates: {start_date} to {end_date})")
                return True
            else:
                logger.error(f"Failed to create ticket: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error creating ticket: {e}")
            return False

    def run(self):
        """Main execution method"""
        try:
            
            # Read tickets from CSV
            tickets = self.read_csv()
            
            success_count = 0
            total_count = len(tickets)
            
            # Process each ticket
            for i, ticket in enumerate(tickets, 1):
                logger.info(f"Processing ticket {i}/{total_count}")
                if self.create_jira_ticket(ticket):
                    success_count += 1
            
            # Save current date as last run
            self.save_last_run_date(datetime.now())
            
            logger.info(f"Process completed: {success_count}/{total_count} tickets created successfully")
            
        except Exception as e:
            logger.error(f"Process failed: {e}")
            raise

if __name__ == "__main__":
    uploader = JiraUploader()
    uploader.run()