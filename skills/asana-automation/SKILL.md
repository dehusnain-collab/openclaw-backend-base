---
name: asana-automation
description: "Asana ticket automation: Read tickets from Asana boards, understand requirements, implement changes in code, create PRs, and review PRs. Use when: (1) reading assigned tickets from Asana, (2) implementing ticket requirements in code, (3) creating PRs for implemented changes, (4) reviewing PRs for quality. NOT for: critical production changes without human review, or when Asana API access is not configured."
metadata:
  {
    "openclaw":
      {
        "emoji": "📋",
        "requires": { "bins": ["git", "python3", "node", "gh"] },
        "install": ["pip install asana", "npm install -g asana"],
        "config": {
          "asana": {
            "personal_access_token": "Required: Asana PAT",
            "workspace_id": "Required: Asana workspace ID",
            "project_id": "Optional: Default project ID"
          },
          "github": {
            "token": "Required: GitHub PAT",
            "repo": "Required: Target repository"
          }
        }
      },
  }
---

# Asana Automation Skill

End-to-end automation for Asana tickets: Read → Implement → PR → Review.

## When to Use

✅ **USE this skill when:**

- Reading assigned tickets from Asana boards
- Implementing ticket requirements in code
- Creating PRs for implemented changes
- Reviewing PRs for quality and completeness
- Automating development workflow from ticket to deployment

## When NOT to Use

❌ **DON'T use this skill when:**

- Critical production changes without human review
- Security-sensitive implementations
- Legal/compliance-related changes
- Asana API access is not configured
- Complete architectural rewrites

## Prerequisites

### 1. Asana Configuration
```bash
# Install Asana CLI/Python SDK
pip install asana
# or
npm install -g asana

# Configure Asana PAT
export ASANA_ACCESS_TOKEN="your_personal_access_token"
export ASANA_WORKSPACE="your_workspace_id"
export ASANA_PROJECT="your_project_id"
```

### 2. GitHub Configuration
```bash
# Already configured via GitHub skill
gh auth status  # Should show authenticated
```

## Workflow

### Step 1: Read Tickets from Asana
```python
from asana_reader import AsanaReader

reader = AsanaReader()
tickets = reader.get_assigned_tickets()
# Returns: [{id, name, description, due_date, priority, ...}]
```

### Step 2: Understand Requirements
```python
from requirement_analyzer import RequirementAnalyzer

analyzer = RequirementAnalyzer()
requirements = analyzer.analyze_ticket(ticket)
# Returns: {type, files_affected, changes_needed, tests_required, ...}
```

### Step 3: Implement Changes
```python
from code_implementer import CodeImplementer

implementer = CodeImplementer()
changes = implementer.implement_requirements(requirements)
# Returns: {files_modified, changes_made, diff, ...}
```

### Step 4: Create PR
```python
from pr_creator import PRCreator

pr_creator = PRCreator()
pr = pr_creator.create_pr(ticket, changes)
# Returns: {pr_number, pr_url, branch, ...}
```

### Step 5: Review PR
```python
from pr_reviewer import PRReviewer

reviewer = PRReviewer()
review = reviewer.review_pr(pr)
# Returns: {approved, comments, suggestions, ...}
```

## Ticket Types & Implementation Strategies

### Type 1: Bug Fix
```yaml
Ticket: "Fix login error when email contains special characters"
Analysis:
  - Type: bug_fix
  - Files: auth.py, login.js
  - Changes: Input validation, character escaping
  - Tests: Add test for special characters
Implementation:
  - Add input sanitization
  - Update validation regex
  - Add test cases
```

### Type 2: Feature Request
```yaml
Ticket: "Add dark mode toggle to settings page"
Analysis:
  - Type: feature_add
  - Files: settings.html, styles.css, settings.js
  - Changes: UI toggle, CSS variables, state management
  - Tests: Toggle functionality, persistence
Implementation:
  - Add toggle button
  - Implement CSS variable switching
  - Add localStorage persistence
  - Add tests
```

### Type 3: Refactor/Improvement
```yaml
Ticket: "Refactor database queries to use ORM"
Analysis:
  - Type: refactor
  - Files: models.py, database.py, queries.py
  - Changes: Replace raw SQL with ORM, update tests
  - Tests: Ensure same functionality
Implementation:
  - Install ORM library
  - Replace raw queries
  - Update model definitions
  - Run comparison tests
```

### Type 4: Security Fix
```yaml
Ticket: "Add CSRF protection to forms"
Analysis:
  - Type: security
  - Files: all forms, middleware, templates
  - Changes: CSRF tokens, validation middleware
  - Tests: CSRF validation tests
Implementation:
  - Add CSRF token generation
  - Add validation middleware
  - Update all forms
  - Add security tests
```

## Implementation Templates

### Template: Asana Reader
```python
#!/usr/bin/env python3
"""
Read tickets from Asana boards.
"""

import os
import asana
from typing import List, Dict

class AsanaReader:
    def __init__(self, access_token=None, workspace_id=None):
        self.access_token = access_token or os.getenv('ASANA_ACCESS_TOKEN')
        self.workspace_id = workspace_id or os.getenv('ASANA_WORKSPACE')
        self.client = asana.Client.access_token(self.access_token)
        
    def get_assigned_tickets(self, assignee="me") -> List[Dict]:
        """Get tickets assigned to current user."""
        query = {
            "workspace": self.workspace_id,
            "assignee": assignee,
            "completed_since": "now",  # Only incomplete tasks
            "opt_fields": "name,notes,due_on,created_at,modified_at,projects,tags,custom_fields"
        }
        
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
                "projects": [p["name"] for p in task.get("projects", [])],
                "tags": [t["name"] for t in task.get("tags", [])],
                "url": f"https://app.asana.com/0/0/{task['gid']}/f"
            })
        
        return formatted_tasks
    
    def get_ticket_details(self, ticket_id: str) -> Dict:
        """Get detailed information about a specific ticket."""
        task = self.client.tasks.find_by_id(ticket_id)
        
        # Get subtasks
        subtasks = self.client.tasks.subtasks(ticket_id)
        
        # Get comments
        stories = self.client.tasks.stories(ticket_id)
        comments = [s for s in stories if s["type"] == "comment"]
        
        return {
            "id": task["gid"],
            "name": task.get("name", ""),
            "description": task.get("notes", ""),
            "due_date": task.get("due_on"),
            "assignee": task.get("assignee", {}).get("name"),
            "completed": task.get("completed", False),
            "subtasks": [st["name"] for st in subtasks],
            "comments": [c["text"] for c in comments],
            "custom_fields": task.get("custom_fields", {})
        }
    
    def update_ticket_status(self, ticket_id: str, status: str, comment: str = None):
        """Update ticket status and add comment."""
        updates = {}
        
        if status == "completed":
            updates["completed"] = True
        elif status == "in_progress":
            updates["completed"] = False
        
        if updates:
            self.client.tasks.update(ticket_id, updates)
        
        if comment:
            self.client.tasks.add_comment(ticket_id, {"text": comment})
```

### Template: Requirement Analyzer
```python
#!/usr/bin/env python3
"""
Analyze Asana ticket requirements.
"""

import re
from typing import Dict, List
import spacy  # For NLP analysis

class RequirementAnalyzer:
    def __init__(self):
        # Load NLP model for understanding requirements
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            self.nlp = None
    
    def analyze_ticket(self, ticket: Dict) -> Dict:
        """Analyze ticket to extract requirements."""
        name = ticket.get("name", "")
        description = ticket.get("description", "")
        
        analysis = {
            "ticket_id": ticket["id"],
            "ticket_name": name,
            "type": self.determine_type(name, description),
            "priority": self.determine_priority(name, description),
            "estimated_effort": self.estimate_effort(name, description),
            "files_affected": self.extract_files(name, description),
            "changes_needed": self.extract_changes(name, description),
            "dependencies": self.extract_dependencies(name, description),
            "tests_required": self.extract_tests(name, description),
            "acceptance_criteria": self.extract_acceptance_criteria(description)
        }
        
        return analysis
    
    def determine_type(self, name: str, description: str) -> str:
        """Determine ticket type."""
        text = f"{name} {description}".lower()
        
        type_keywords = {
            "bug": ["bug", "error", "fix", "issue", "broken", "crash"],
            "feature": ["feature", "add", "new", "implement", "create"],
            "improvement": ["improve", "enhance", "optimize", "refactor", "clean"],
            "security": ["security", "vulnerability", "safe", "protect", "csrf", "xss"],
            "documentation": ["doc", "readme", "comment", "document"],
            "test": ["test", "coverage", "unit", "integration"]
        }
        
        for ticket_type, keywords in type_keywords.items():
            if any(keyword in text for keyword in keywords):
                return ticket_type
        
        return "task"
    
    def determine_priority(self, name: str, description: str) -> str:
        """Determine ticket priority."""
        text = f"{name} {description}".lower()
        
        if any(word in text for word in ["urgent", "critical", "blocker", "asap"]):
            return "high"
        elif any(word in text for word in ["important", "priority", "soon"]):
            return "medium"
        else:
            return "low"
    
    def estimate_effort(self, name: str, description: str) -> str:
        """Estimate effort required."""
        text = f"{name} {description}".lower()
        
        # Simple heuristic based on text length and keywords
        word_count = len(text.split())
        
        if word_count < 50:
            return "small"
        elif word_count < 200:
            return "medium"
        else:
            return "large"
    
    def extract_files(self, name: str, description: str) -> List[str]:
        """Extract likely affected files."""
        files = []
        
        # Look for file extensions in text
        patterns = [
            r'[\w/-]+\.py\b',
            r'[\w/-]+\.js\b',
            r'[\w/-]+\.ts\b',
            r'[\w/-]+\.html\b',
            r'[\w/-]+\.css\b',
            r'[\w/-]+\.java\b',
            r'[\w/-]+\.go\b',
            r'[\w/-]+\.rs\b'
        ]
        
        text = f"{name} {description}"
        for pattern in patterns:
            matches = re.findall(pattern, text)
            files.extend(matches)
        
        # Also look for directory references
        dir_patterns = [
            r'in\s+([\w/-]+/)[\w/-]*',
            r'from\s+([\w/-]+/)[\w/-]*',
            r'to\s+([\w/-]+/)[\w/-]*'
        ]
        
        for pattern in dir_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            files.extend(matches)
        
        return list(set(files))
    
    def extract_changes(self, name: str, description: str) -> List[str]:
        """Extract specific changes needed."""
        changes = []
        
        # Look for action verbs
        action_patterns = [
            r'add\s+([^.,;]+)',
            r'remove\s+([^.,;]+)',
            r'update\s+([^.,;]+)',
            r'fix\s+([^.,;]+)',
            r'change\s+([^.,;]+)',
            r'implement\s+([^.,;]+)',
            r'create\s+([^.,;]+)',
            r'refactor\s+([^.,;]+)'
        ]
        
        text = f"{name} {description}".lower()
        for pattern in action_patterns:
            matches = re.findall(pattern, text)
            changes.extend(matches)
        
        return changes
    
    def extract_dependencies(self, name: str, description: str) -> List[str]:
        """Extract dependencies mentioned."""
        dependencies = []
        
        text = f"{name} {description}".lower()
        
        # Look for dependency indicators
        dep_patterns = [
            r'depend[s|ent]*\s+on\s+([^.,;]+)',
            r'requires?\s+([^.,;]+)',
            r'needs?\s+([^.,;]+)',
            r'after\s+([^.,;]+)',
            r'before\s+([^.,;]+)'
        ]
        
        for pattern in dep_patterns:
            matches = re.findall(pattern, text)
            dependencies.extend(matches)
        
        return dependencies
    
    def extract_tests(self, name: str, description: str) -> List[str]:
        """Extract test requirements."""
        tests = []
        
        text = f"{name} {description}".lower()
        
        if "test" in text or "coverage" in text:
            tests.append("Add unit tests")
        
        if "integration" in text:
            tests.append("Add integration tests")
        
        if "ui" in text or "interface" in text:
            tests.append("Add UI tests")
        
        return tests
    
    def extract_acceptance_criteria(self, description: str) -> List[str]:
        """Extract acceptance criteria from description."""
        criteria = []
        
        # Look for bullet points, checkboxes, or numbered lists
        lines = description.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith(('-', '*', '•', '✓', '☐', '[]', '[ ]', '[x]')):
                criteria.append(line[1:].strip())
            elif re.match(r'^\d+[\.\)]', line):
                criteria.append(line[2:].strip())
        
        return criteria
```

### Template: Code Implementer
```python
#!/usr/bin/env python3
"""
Implement ticket requirements in code.
"""

import os
import re
from pathlib import Path
from typing import Dict, List
import subprocess

class CodeImplementer:
    def __init__(self, repo_path="."):
        self.repo_path = Path(repo_path).absolute()
        
    def implement_requirements(self, requirements: Dict) -> Dict:
        """Implement requirements from ticket analysis."""
        ticket_id = requirements["ticket_id"]
        ticket_type = requirements["type"]
        
        # Create feature branch
        branch_name = f"feature/{ticket_type}-{ticket_id[:8]}"
        self.create_branch(branch_name)
        
        changes = {
            "ticket_id": ticket_id,
            "branch": branch_name,
            "files_modified": [],
            "changes_made": 0,
            "diffs": []
        }
        
        # Implement based on type
        if ticket_type == "bug":
            changes.update(self.implement_bug_fix(requirements))
        elif ticket_type == "feature":
            changes.update(self.implement_feature(requirements))
        elif ticket_type == "improvement":
            changes.update(self.implement_improvement(requirements))
        elif ticket_type == "security":
            changes.update(self.implement_security_fix(requirements))
        
        # Run tests
        test_results = self.run_tests()
        changes["test_results"] = test_results
        
        # Commit changes
        commit_message = f"{ticket_type}: {requirements['ticket_name']}\n\nImplements requirements from Asana ticket {ticket_id}"
        self.commit_changes(commit_message)
        
        return changes
    
    def create_branch(self, branch_name: str):
        """Create and checkout feature branch."""
        subprocess.run(["git", "checkout", "-b", branch_name], 
                      cwd=self.repo_path, check=True)
    
    def implement_bug_fix(self, requirements: Dict) -> Dict:
        """Implement bug fix requirements."""
        changes = {"type": "bug_fix", "fixes": []}
        
        # Analyze bug description to understand root cause
        bug_description = requirements.get("ticket_name", "") + " " + requirements.get("description", "")
        
        # Look for common bug patterns