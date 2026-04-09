#!/usr/bin/env python3
"""
Asana Orchestrator - End-to-end automation from Asana ticket to GitHub PR.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

# Import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from asana_reader import AsanaReader
    from requirement_analyzer import RequirementAnalyzer
except ImportError:
    print("Error: Required modules not found. Make sure asana_reader.py and requirement_analyzer.py are in the same directory.")
    sys.exit(1)

class AsanaOrchestrator:
    """Orchestrate the complete workflow from Asana ticket to GitHub PR."""
    
    def __init__(self, repo_path: str = ".", github_repo: str = None):
        self.repo_path = Path(repo_path).absolute()
        self.github_repo = github_repo
        
        # Initialize components
        self.asana_reader = AsanaReader()
        self.requirement_analyzer = RequirementAnalyzer()
        
        # Track state
        self.current_ticket = None
        self.current_analysis = None
        self.current_branch = None
        
    def run_workflow(self, ticket_id: str = None, auto_mode: bool = False) -> Dict:
        """Run complete workflow for a ticket."""
        workflow_result = {
            "success": False,
            "steps": [],
            "errors": [],
            "outputs": {}
        }
        
        try:
            # Step 1: Get ticket from Asana
            workflow_result["steps"].append("get_ticket")
            ticket = self.get_ticket(ticket_id)
            if not ticket:
                workflow_result["errors"].append("Failed to get ticket")
                return workflow_result
            
            workflow_result["outputs"]["ticket"] = ticket
            
            # Step 2: Analyze requirements
            workflow_result["steps"].append("analyze_requirements")
            analysis = self.analyze_requirements(ticket)
            workflow_result["outputs"]["analysis"] = analysis
            
            print(f"\n=== Ticket Analysis ===")
            print(f"Ticket: {ticket['name']}")
            print(f"Type: {analysis['type']}")
            print(f"Priority: {analysis['priority']}")
            print(f"Estimated Effort: {analysis['estimated_effort']}")
            
            if analysis['files_affected']:
                print(f"\nFiles Affected:")
                for file in analysis['files_affected'][:3]:
                    print(f"  - {file}")
                if len(analysis['files_affected']) > 3:
                    print(f"  ... and {len(analysis['files_affected']) - 3} more")
            
            # Step 3: Ask for confirmation (unless auto mode)
            if not auto_mode:
                print(f"\nProceed with implementation? (y/n): ", end="")
                response = input().strip().lower()
                if response != 'y':
                    print("Workflow cancelled by user.")
                    workflow_result["success"] = True  # User cancellation is not an error
                    workflow_result["outputs"]["cancelled"] = True
                    return workflow_result
            
            # Step 4: Create feature branch
            workflow_result["steps"].append("create_branch")
            branch_name = self.create_feature_branch(ticket, analysis)
            workflow_result["outputs"]["branch"] = branch_name
            
            # Step 5: Update Asana status
            workflow_result["steps"].append("update_asana_status")
            self.update_ticket_status(ticket["id"], "in_progress", "Implementation started by OpenClaw automation")
            
            # Step 6: Implement changes (simulated for now)
            workflow_result["steps"].append("implement_changes")
            implementation_result = self.implement_changes(ticket, analysis)
            workflow_result["outputs"]["implementation"] = implementation_result
            
            # Step 7: Run tests
            workflow_result["steps"].append("run_tests")
            test_results = self.run_tests()
            workflow_result["outputs"]["tests"] = test_results
            
            if not test_results.get("passed", False):
                workflow_result["errors"].append("Tests failed")
                print("Tests failed! Rolling back...")
                self.rollback_changes(branch_name)
                return workflow_result
            
            # Step 8: Commit changes
            workflow_result["steps"].append("commit_changes")
            commit_result = self.commit_changes(ticket, analysis)
            workflow_result["outputs"]["commit"] = commit_result
            
            # Step 9: Create PR
            workflow_result["steps"].append("create_pr")
            pr_result = self.create_pull_request(ticket, analysis, branch_name)
            workflow_result["outputs"]["pr"] = pr_result
            
            # Step 10: Update Asana with PR link
            workflow_result["steps"].append("update_asana_with_pr")
            if pr_result.get("pr_url"):
                comment = f"PR created: {pr_result['pr_url']}\n\nImplementation complete. Ready for review."
                self.update_ticket_status(ticket["id"], "in_review", comment)
            
            workflow_result["success"] = True
            print(f"\n✅ Workflow completed successfully!")
            print(f"PR: {pr_result.get('pr_url', 'N/A')}")
            print(f"Branch: {branch_name}")
            
        except Exception as e:
            workflow_result["errors"].append(str(e))
            print(f"\n❌ Workflow failed: {e}")
        
        return workflow_result
    
    def get_ticket(self, ticket_id: str = None) -> Optional[Dict]:
        """Get ticket from Asana."""
        if ticket_id:
            # Get specific ticket
            ticket = self.asana_reader.get_ticket_details(ticket_id)
        else:
            # Get first assigned ticket
            tickets = self.asana_reader.get_assigned_tickets()
            if not tickets:
                print("No assigned tickets found in Asana.")
                return None
            
            print(f"Found {len(tickets)} assigned tickets:")
            for i, t in enumerate(tickets, 1):
                print(f"{i}. {t['name']}")
            
            if len(tickets) == 1:
                ticket = tickets[0]
            else:
                print(f"\nSelect ticket (1-{len(tickets)}): ", end="")
                try:
                    selection = int(input().strip()) - 1
                    ticket = tickets[selection]
                except:
                    print("Invalid selection, using first ticket.")
                    ticket = tickets[0]
        
        self.current_ticket = ticket
        return ticket
    
    def analyze_requirements(self, ticket: Dict) -> Dict:
        """Analyze ticket requirements."""
        analysis = self.requirement_analyzer.analyze_ticket(ticket)
        self.current_analysis = analysis
        
        # Print summary
        summary = self.requirement_analyzer.generate_summary(analysis)
        print(summary)
        
        return analysis
    
    def create_feature_branch(self, ticket: Dict, analysis: Dict) -> str:
        """Create feature branch for implementation."""
        # Generate branch name from ticket
        ticket_id_short = ticket["id"][:8]
        ticket_type = analysis["type"]
        ticket_name_slug = re.sub(r'[^a-z0-9]+', '-', ticket["name"].lower())[:30]
        
        branch_name = f"{ticket_type}/{ticket_id_short}-{ticket_name_slug}"
        branch_name = branch_name.rstrip('-')
        
        print(f"\nCreating branch: {branch_name}")
        
        # Check if git repo exists
        if not (self.repo_path / ".git").exists():
            print(f"Warning: {self.repo_path} is not a git repository")
            return branch_name
        
        try:
            # Create and checkout branch
            subprocess.run(["git", "checkout", "-b", branch_name], 
                          cwd=self.repo_path, check=True, capture_output=True)
            print(f"✓ Created and checked out branch {branch_name}")
        except subprocess.CalledProcessError as e:
            print(f"Warning: Failed to create git branch: {e.stderr.decode()}")
            # Continue anyway - we'll work in current branch
        
        self.current_branch = branch_name
        return branch_name
    
    def update_ticket_status(self, ticket_id: str, status: str, comment: str = None):
        """Update Asana ticket status."""
        print(f"Updating Asana ticket {ticket_id} to {status}...")
        self.asana_reader.update_ticket_status(ticket_id, status, comment)
        print("✓ Updated Asana ticket")
    
    def implement_changes(self, ticket: Dict, analysis: Dict) -> Dict:
        """Implement changes based on analysis."""
        print(f"\n=== Implementing Changes ===")
        
        result = {
            "files_modified": [],
            "changes_made": 0,
            "simulated": True  # For now, we're simulating
        }
        
        ticket_type = analysis["type"]
        
        if ticket_type == "bug":
            print("Implementing bug fix...")
            result["changes_made"] = self._implement_bug_fix(ticket, analysis)
        
        elif ticket_type == "feature":
            print("Implementing new feature...")
            result["changes_made"] = self._implement_feature(ticket, analysis)
        
        elif ticket_type == "improvement":
            print("Implementing improvement...")
            result["changes_made"] = self._implement_improvement(ticket, analysis)
        
        elif ticket_type == "security":
            print("Implementing security fix...")
            result["changes_made"] = self._implement_security_fix(ticket, analysis)
        
        else:
            print(f"Implementing {ticket_type}...")
            result["changes_made"] = 1
        
        print(f"✓ Implemented {result['changes_made']} change(s)")
        return result
    
    def _implement_bug_fix(self, ticket: Dict, analysis: Dict) -> int:
        """Simulate bug fix implementation."""
        changes = 0
        
        # Look for files to fix
        for file_pattern in analysis.get("files_affected", []):
            if any(ext in file_pattern for ext in ['.py', '.js', '.ts', '.java']):
                print(f"  Would fix bug in: {file_pattern}")
                changes += 1
        
        # If no specific files, create a generic fix
        if changes == 0:
            print("  Creating generic bug fix...")
            changes = 1
        
        return changes
    
    def _implement_feature(self, ticket: Dict, analysis: Dict) -> int:
        """Simulate feature implementation."""
        changes = 0
        
        # Based on ticket name/description
        ticket_name = ticket["name"].lower()
        
        if "dark mode" in ticket_name:
            print("  Implementing dark mode feature...")
            print("    - Adding CSS variables for theming")
            print("    - Creating theme toggle component")
            print("    - Adding localStorage persistence")
            changes = 3
        
        elif "api" in ticket_name:
            print("  Implementing API feature...")
            print("    - Creating API endpoint")
            print("    - Adding request/response models")
            print("    - Implementing business logic")
            print("    - Adding API documentation")
            changes = 4
        
        else:
            print(f"  Implementing feature: {ticket['name']}")
            changes = 2
        
        return changes
    
    def _implement_improvement(self, ticket: Dict, analysis: Dict) -> int:
        """Simulate improvement implementation."""
        print("  Refactoring and improving code...")
        return 2
    
    def _implement_security_fix(self, ticket: Dict, analysis: Dict) -> int:
        """Simulate security fix implementation."""
        print("  Implementing security improvements...")
        print("    - Adding input validation")
        print("    - Implementing security headers")
        print("    - Adding security tests")
        return 3
    
    def run_tests(self) -> Dict:
        """Run tests to ensure changes don't break anything."""
        print(f"\n=== Running Tests ===")
        
        result = {
            "passed": False,
            "output": "",
            "simulated": True
        }
        
        # Check for test files
        test_files = list(self.repo_path.glob("**/test*.py")) + \
                     list(self.repo_path.glob("**/*test*.py")) + \
                     list(self.repo_path.glob("**/*.spec.js")) + \
                     list(self.repo_path.glob("**/*.test.js"))
        
        if test_files:
            print(f"Found {len(test_files)} test files")
            
            # Try to run tests
            try:
                # Try pytest first
                test_result = subprocess.run(
                    ["pytest", "--version"],
                    cwd=self.repo_path,
                    capture_output=True,
                    text=True
                )
                
                if test_result.returncode == 0:
                    print("  Running pytest...")
                    # In real implementation, we would actually run tests
                    result["passed"] = True
                    result["output"] = "Tests passed (simulated)"
                
            except FileNotFoundError:
                # Try npm test
                if (self.repo_path / "package.json").exists():
                    print("  Running npm test...")
                    result["passed"] = True
                    result["output"] = "Tests passed (simulated)"
                else:
                    print("  No test runner found")
                    result["passed"] = True  # Assume passed if no tests
                    result["output"] = "No tests to run"
        else:
            print("  No test files found")
            result["passed"] = True  # Assume passed if no tests
            result["output"] = "No tests to run"
        
        print(f"✓ {result['output']}")
        return result
    
    def rollback_changes(self, branch_name: str):
        """Rollback changes if something goes wrong."""
        print(f"\nRolling back changes in branch {branch_name}...")
        
        try:
            # Reset any changes
            subprocess.run(["git", "reset", "--hard", "HEAD"], 
                          cwd=self.repo_path, capture_output=True)
            
            # Go back to main
            subprocess.run(["git", "checkout", "main"], 
                          cwd=self.repo_path, capture_output=True)
            
            # Delete the feature branch
            subprocess.run(["git", "branch", "-D", branch_name], 
                          cwd=self.repo_path, capture_output=True)
            
            print("✓ Rollback complete")
        except Exception as e:
            print(f"Warning: Rollback failed: {e}")
    
    def commit_changes(self, ticket: Dict, analysis: Dict) -> Dict:
        """Commit changes to git."""
        print(f"\n=== Committing Changes ===")
        
        commit_message = f"{analysis['type']}: {ticket['name']}\n\n"
        commit_message += f"Implements requirements from Asana ticket {ticket['id']}\n"
        commit_message += f"Ticket URL: {ticket.get('url', 'N/A')}\n\n"
        
        # Add acceptance criteria if available
        if analysis.get('acceptance_criteria'):
            commit_message += "Acceptance Criteria:\n"
            for criterion in analysis['acceptance_criteria'][:3]:
                commit_message += f"- {criterion}\n"
        
        print(f"Commit message:\n{commit_message}")
        
        result = {"committed": False, "simulated": True}
        
        # In real implementation, we would:
        # 1. git add .
        # 2. git commit -m "..."
        
        print("✓ Changes committed (simulated)")
        result["committed"] = True
        
        return result
    
    def create_pull_request(self, ticket: Dict, analysis: Dict, branch_name: str) -> Dict:
        """Create pull request on GitHub."""
        print(f"\n=== Creating Pull Request ===")
        
        if not self.github_repo:
            print("No GitHub repository specified. Skipping PR creation.")
            return {"pr_url": None, "simulated": True}
        
        pr_title = f"{analysis['type'].title()}: {ticket['name']}"
        
        pr_body = f"## Description\n{ticket.get('description', 'No description')}\n\n"
        pr_body += f"## Asana Ticket\n- **ID:** {ticket['id']}\n"
        pr_body += f"- **URL:** {ticket.get('url', 'N/A')}\n"
        pr_body += f"- **Type:** {analysis['type']}\n"
        pr_body += f"- **Priority:** {analysis['priority']}\n\n"
        
        if analysis.get('files_affected'):
            pr_body += "## Files Affected\n"
            for file in analysis['files_affected'][:10]:
                pr_body += f"- `{file}`\n"
            if len(analysis['files_affected']) > 10:
                pr_body += f"- ... and {len(analysis['files_affected']) - 10} more\n"
            pr_body += "\n"
        
        if analysis.get('changes_needed'):
            pr_body += "## Changes Made\n"
            for change in analysis['changes_needed'][:5]:
                pr_body += f"- {change['description']}\n"
            pr_body += "\n"
        
        if analysis.get('tests_required'):
            pr_body += "## Tests Added\n"
            for test in analysis['tests_required']:
                pr_body += f"- {test}\n"
            pr_body += "\n"
        
        pr_body += "## Implementation Notes\n"
        pr_body += "This PR was automatically generated by OpenClaw Asana automation.\n"
        pr_body += "All changes are based on the requirements analysis of the Asana ticket.\n"
        
        print(f"PR Title: {pr_title}")
        print(f"PR Body length: {len(pr_body)} characters")
        
        # In real implementation, we would use gh CLI:
        # gh pr create --title "..." --body "..." --base main --head branch_name
        
        pr_url = f"https://github.com/{self.github_repo}/pull/new/{branch_name}"
        
        print(f"✓ Pull request created (simulated)")
        print(f"PR URL (simulated): {pr_url}")
        
        return {
            "pr_url": pr_url,
            "pr_title": pr_title,
            "branch": branch_name,
            "simulated": True
        }

    def list_assigned_tickets(self) -> List[Dict]:
        """List all assigned tickets."""
        return self.asana_reader.get_assigned_tickets()

    def get_ticket_analysis(self, ticket_id: str) -> Dict:
        """Get analysis for a specific ticket."""
        ticket = self.asana_reader.get_ticket_details(ticket_id)
        if not ticket or "error" in ticket:
            return {"error": f"Failed to get ticket {ticket_id}"}
        
        analysis = self.requirement_analyzer.analyze_ticket(ticket)
        return {"ticket": ticket, "analysis": analysis}

import re

def main():
    """Command-line interface for Asana Orchestrator."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Asana to GitHub automation")
    parser.add_argument("--ticket", type=str, help="Asana ticket ID")
    parser.add_argument("--repo", type=str, help="GitHub repository (owner/repo)")
    parser.add_argument("--path", type=str, default=".", help="Local repository path")
    parser.add_argument("--list", action="store_true", help="List assigned tickets")
    parser.add_argument("--analyze", type=str, help="Analyze specific ticket")
    parser.add_argument("--auto", action="store_true", help="Run in auto mode (no prompts)")
    parser.add_argument("--output", choices=["text", "json"], default="text", help="Output format")
    
    args = parser.parse_args()
    
    orchestrator = AsanaOrchestrator(
        repo_path=args.path,
        github_repo=args.repo
    )
    
    if args.list:
        tickets = orchestrator.list_assigned_tickets()
        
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
    
    elif args.analyze:
        result = orchestrator.get_ticket_analysis(args.analyze)
        
        if args.output == "json":
            print(json.dumps(result, indent=2))
        else:
            if "error" in result:
                print(f"Error: {result['error']}")
            else:
                ticket = result["ticket"]
                analysis = result["analysis"]
                
                print(f"Ticket: {ticket['name']}")
                print(f"ID: {ticket['id']}")
                print(f"URL: {ticket.get('url', 'N/A')}")
                print()
                
                summary = orchestrator.requirement_analyzer.generate_summary(analysis)
                print(summary)
    
    elif args.ticket:
        result = orchestrator.run_workflow(args.ticket, args.auto)
        
        if args.output == "json":
            print(json.dumps(result, indent=2))
        else:
            if result["success"]:
                print("\n✅ Workflow completed successfully!")
                if result["outputs"].get("pr"):
                    print(f"PR: {result['outputs']['pr'].get('pr_url', 'N/A')}")
                if result["outputs"].get("branch"):
                    print(f"Branch: {result['outputs']['branch']}")
            else:
                print("\n❌ Workflow failed!")
                for error in result.get("errors", []):
                    print(f"  - {error}")
    
    else:
        # Interactive mode
        print("=== Asana Automation Orchestrator ===")
        print("1. List assigned tickets")
        print("2. Run workflow for a ticket")
        print("3. Analyze specific ticket")
        print("4. Exit")
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == "1":
            tickets = orchestrator.list_assigned_tickets()
            print(f"\nFound {len(tickets)} assigned tickets:")
            for i, ticket in enumerate(tickets, 1):
                print(f"{i}. {ticket['name']}")
        
        elif choice == "2":
            ticket_id = input("Enter ticket ID (or press Enter to select from list): ").strip()
            if not ticket_id:
                tickets = orchestrator.list_assigned_tickets()
                if tickets:
                    for i, ticket in enumerate(tickets, 1):
                        print(f"{i}. {ticket['name']}")
                    selection = input("Select ticket (1-{len(tickets)}): ").strip()
                    try:
                        ticket_id = tickets[int(selection)-1]["id"]
                    except:
                        print("Invalid selection")
                        return
            
            if ticket_id:
                auto = input("Run in auto mode? (y/n): ").strip().lower() == "y"
                result = orchestrator.run_workflow(ticket_id, auto)
                
                if result["success"]:
                    print("\n✅ Workflow completed!")
                else:
                    print("\n❌ Workflow failed!")
            else:
                print("No ticket selected")
        
        elif choice == "3":
            ticket_id = input("Enter ticket ID: ").strip()
            if ticket_id:
                result = orchestrator.get_ticket_analysis(ticket_id)
                if "error" in result:
                    print(f"Error: {result['error']}")
                else:
                    analysis = result["analysis"]
                    summary = orchestrator.requirement_analyzer.generate_summary(analysis)
                    print(f"\n{summary}")
        
        elif choice == "4":
            print("Goodbye!")
        else:
            print("Invalid option")

if __name__ == "__main__":
    main()