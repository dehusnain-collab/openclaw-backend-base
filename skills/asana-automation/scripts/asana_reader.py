#!/usr/bin/env python3
"""
Asana Reader - Read tickets from Asana boards.
"""

import os
import sys
import json
from typing import List, Dict, Optional
from datetime import datetime

try:
    import asana
    ASANA_AVAILABLE = True
except ImportError:
    ASANA_AVAILABLE = False
    print("Warning: asana package not installed. Install with: pip install asana")

class AsanaReader:
    """Read and manage Asana tickets."""
    
    def __init__(self, access_token=None, workspace_id=None, project_id=None):
        self.access_token = access_token or os.getenv('ASANA_ACCESS_TOKEN')
        self.workspace_id = workspace_id or os.getenv('ASANA_WORKSPACE')
        self.project_id = project_id or os.getenv('ASANA_PROJECT')
        
        if not self.access_token:
            raise ValueError("Asana access token required. Set ASANA_ACCESS_TOKEN env var.")
        
        if ASANA_AVAILABLE:
            self.client = asana.Client.access_token(self.access_token)
        else:
            self.client = None
        
        # Mock data for testing when Asana is not available
        self.mock_tickets = [
            {
                "id": "1202467984657890",
                "name": "Fix login error with special characters in email",
                "description": "Users are experiencing login errors when their email contains special characters like + or .\n\nAcceptance Criteria:\n- Email validation should allow standard special characters\n- Login should work for emails like user+tag@example.com\n- Add test cases for special character emails",
                "due_date": "2026-04-15",
                "assignee": "me",
                "completed": False,
                "projects": ["Web App"],
                "tags": ["bug", "auth"],
                "url": "https://app.asana.com/0/0/1202467984657890/f"
            },
            {
                "id": "1202467984657891",
                "name": "Add dark mode toggle to settings",
                "description": "Users have requested a dark mode option for the application.\n\nRequirements:\n- Add toggle button in settings page\n- Implement CSS variables for theming\n- Save user preference in localStorage\n- Ensure all UI components support dark mode",
                "due_date": "2026-04-20",
                "assignee": "me",
                "completed": False,
                "projects": ["Web App", "UI/UX"],
                "tags": ["feature", "ui"],
                "url": "https://app.asana.com/0/0/1202467984657891/f"
            },
            {
                "id": "1202467984657892",
                "name": "Refactor database queries to use ORM",
                "description": "Current raw SQL queries are hard to maintain. Refactor to use SQLAlchemy ORM.\n\nChanges needed:\n- Install SQLAlchemy dependency\n- Replace raw SQL in models.py\n- Update database.py to use ORM sessions\n- Ensure all tests pass after refactor",
                "due_date": "2026-04-25",
                "assignee": "me",
                "completed": False,
                "projects": ["Backend", "Refactor"],
                "tags": ["refactor", "database"],
                "url": "https://app.asana.com/0/0/1202467984657892/f"
            }
        ]
    
    def get_assigned_tickets(self, assignee="me", include_completed=False) -> List[Dict]:
        """Get tickets assigned to current user."""
        if self.client and ASANA_AVAILABLE:
            return self._get_real_tickets(assignee, include_completed)
        else:
            print("Using mock Asana data (install asana package for real integration)")
            return self.mock_tickets
    
    def _get_real_tickets(self, assignee: str, include_completed: bool) -> List[Dict]:
        """Get real tickets from Asana API."""
        query = {
            "workspace": self.workspace_id,
            "assignee": assignee,
            "opt_fields": "name,notes,due_on,created_at,modified_at,projects,tags,custom_fields,completed"
        }
        
        if not include_completed:
            query["completed_since"] = "now"
        
        if self.project_id:
            query["project"] = self.project_id
        
        try:
            tasks = self.client.tasks.find_all(**query)
            
            formatted_tasks = []
            for task in tasks:
                formatted_tasks.append({
                    "id": task["gid"],
                    "name": task.get("name", ""),
                    "description": task.get("notes", ""),
                    "due_date": task.get("due_on"),
                    "created_at": task.get("created_at"),
                    "modified_at": task.get("modified_at"),
                    "assignee": assignee,
                    "completed": task.get("completed", False),
                    "projects": [p["name"] for p in task.get("projects", [])],
                    "tags": [t["name"] for t in task.get("tags", [])],
                    "url": f"https://app.asana.com/0/0/{task['gid']}/f"
                })
            
            return formatted_tasks
        except Exception as e:
            print(f"Error fetching Asana tickets: {e}")
            return []
    
    def get_ticket_details(self, ticket_id: str) -> Dict:
        """Get detailed information about a specific ticket."""
        if self.client and ASANA_AVAILABLE:
            return self._get_real_ticket_details(ticket_id)
        else:
            # Return mock ticket
            for ticket in self.mock_tickets:
                if ticket["id"] == ticket_id:
                    return ticket
            return {"error": f"Ticket {ticket_id} not found"}
    
    def _get_real_ticket_details(self, ticket_id: str) -> Dict:
        """Get real ticket details from Asana API."""
        try:
            task = self.client.tasks.find_by_id(ticket_id)
            
            # Get subtasks
            subtasks = self.client.tasks.subtasks(ticket_id)
            
            # Get comments
            stories = self.client.tasks.stories(ticket_id)
            comments = [s for s in stories if s.get("type") == "comment"]
            
            # Get custom fields
            custom_fields = {}
            for field in task.get("custom_fields", []):
                if field.get("name"):
                    custom_fields[field["name"]] = field.get("display_value")
            
            return {
                "id": task["gid"],
                "name": task.get("name", ""),
                "description": task.get("notes", ""),
                "due_date": task.get("due_on"),
                "assignee": task.get("assignee", {}).get("name", "Unassigned"),
                "completed": task.get("completed", False),
                "subtasks": [st["name"] for st in subtasks],
                "comments": [c.get("text", "") for c in comments],
                "custom_fields": custom_fields,
                "url": f"https://app.asana.com/0/0/{task['gid']}/f"
            }
        except Exception as e:
            print(f"Error fetching ticket details: {e}")
            return {"error": str(e)}
    
    def update_ticket_status(self, ticket_id: str, status: str, comment: str = None):
        """Update ticket status and add comment."""
        if not self.client or not ASANA_AVAILABLE:
            print(f"Mock: Would update ticket {ticket_id} to {status}")
            if comment:
                print(f"Mock: Would add comment: {comment}")
            return
        
        updates = {}
        
        if status == "completed":
            updates["completed"] = True
        elif status == "in_progress":
            updates["completed"] = False
        
        try:
            if updates:
                self.client.tasks.update(ticket_id, updates)
                print(f"Updated ticket {ticket_id} status to {status}")
            
            if comment:
                self.client.tasks.add_comment(ticket_id, {"text": comment})
                print(f"Added comment to ticket {ticket_id}")
        except Exception as e:
            print(f"Error updating ticket: {e}")
    
    def create_ticket(self, name: str, description: str, project_id: str = None) -> Optional[Dict]:
        """Create a new ticket in Asana."""
        if not self.client or not ASANA_AVAILABLE:
            print(f"Mock: Would create ticket: {name}")
            return {"id": "mock_new_id", "name": name, "description": description}
        
        project_to_use = project_id or self.project_id
        if not project_to_use:
            print("Error: Project ID required to create ticket")
            return None
        
        try:
            task = self.client.tasks.create({
                "name": name,
                "notes": description,
                "projects": [project_to_use],
                "workspace": self.workspace_id
            })
            
            print(f"Created ticket: {task['gid']} - {task['name']}")
            return {
                "id": task["gid"],
                "name": task.get("name", ""),
                "description": task.get("notes", ""),
                "url": f"https://app.asana.com/0/0/{task['gid']}/f"
            }
        except Exception as e:
            print(f"Error creating ticket: {e}")
            return None

def main():
    """Command-line interface for Asana Reader."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Read tickets from Asana")
    parser.add_argument("--list", action="store_true", help="List assigned tickets")
    parser.add_argument("--details", type=str, help="Get details for specific ticket ID")
    parser.add_argument("--update", type=str, help="Update ticket status (format: ticket_id:status)")
    parser.add_argument("--comment", type=str, help="Add comment to ticket (format: ticket_id:comment)")
    parser.add_argument("--create", type=str, help="Create new ticket (format: name:description)")
    parser.add_argument("--project", type=str, help="Project ID for creating tickets")
    parser.add_argument("--output", choices=["text", "json"], default="text", help="Output format")
    
    args = parser.parse_args()
    
    try:
        reader = AsanaReader()
        
        if args.list:
            tickets = reader.get_assigned_tickets()
            
            if args.output == "json":
                print(json.dumps(tickets, indent=2))
            else:
                print(f"Found {len(tickets)} assigned tickets:")
                for i, ticket in enumerate(tickets, 1):
                    status = "✓" if ticket.get("completed") else "○"
                    due = ticket.get("due_date", "No due date")
                    print(f"{i}. [{status}] {ticket['name']}")
                    print(f"   ID: {ticket['id']} | Due: {due}")
                    print(f"   URL: {ticket.get('url', 'N/A')}")
                    print()
        
        elif args.details:
            details = reader.get_ticket_details(args.details)
            
            if args.output == "json":
                print(json.dumps(details, indent=2))
            else:
                if "error" in details:
                    print(f"Error: {details['error']}")
                else:
                    print(f"Ticket: {details['name']}")
                    print(f"ID: {details['id']}")
                    print(f"Status: {'Completed' if details.get('completed') else 'Incomplete'}")
                    print(f"Assignee: {details.get('assignee', 'Unassigned')}")
                    print(f"Due: {details.get('due_date', 'No due date')}")
                    print(f"URL: {details.get('url', 'N/A')}")
                    print("\nDescription:")
                    print(details.get('description', 'No description'))
                    
                    if details.get('comments'):
                        print("\nComments:")
                        for comment in details['comments']:
                            print(f"  - {comment}")
        
        elif args.update:
            ticket_id, status = args.update.split(":", 1)
            reader.update_ticket_status(ticket_id, status.strip())
            print(f"Updated ticket {ticket_id} to {status}")
        
        elif args.comment:
            ticket_id, comment = args.comment.split(":", 1)
            reader.update_ticket_status(ticket_id, "in_progress", comment.strip())
            print(f"Added comment to ticket {ticket_id}")
        
        elif args.create:
            name, description = args.create.split(":", 1)
            ticket = reader.create_ticket(name.strip(), description.strip(), args.project)
            if ticket:
                print(f"Created ticket: {ticket['id']} - {ticket['name']}")
                print(f"URL: {ticket.get('url', 'N/A')}")
        
        else:
            parser.print_help()
    
    except ValueError as e:
        print(f"Error: {e}")
        print("Please set ASANA_ACCESS_TOKEN and ASANA_WORKSPACE environment variables")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()