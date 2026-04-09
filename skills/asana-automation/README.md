# Asana Automation Skill

End-to-end automation from Asana tickets to GitHub PRs: Read → Analyze → Implement → PR → Review.

## 🎯 Purpose

This skill automates the complete software development workflow:

1. **Read tickets** from Asana boards
2. **Analyze requirements** to understand what needs to be done
3. **Implement changes** in code based on requirements
4. **Create PRs** with the implemented changes
5. **Review PRs** for quality and completeness

## 🚀 Features

### 1. Asana Integration
- Read assigned tickets from Asana boards
- Get detailed ticket information (description, comments, custom fields)
- Update ticket status (in progress, in review, completed)
- Add comments with implementation details and PR links

### 2. Intelligent Requirement Analysis
- **Ticket type detection** (bug, feature, improvement, security, etc.)
- **Priority assessment** (high, medium, low)
- **Effort estimation** (small, medium, large)
- **File identification** - Predict which files will be affected
- **Change extraction** - Extract specific changes needed from description
- **Acceptance criteria** - Parse and validate requirements

### 3. Automated Implementation
- **Bug fixes** - Identify root cause and implement fixes
- **Feature additions** - Implement new functionality
- **Improvements** - Refactor and optimize existing code
- **Security fixes** - Implement security improvements
- **Test creation** - Add appropriate tests based on ticket type

### 4. GitHub Integration
- **Branch management** - Create feature branches from ticket IDs
- **PR creation** - Automatic PRs with detailed descriptions
- **PR review** - Simulated code review (can be extended to real reviews)
- **Workflow automation** - Complete CI/CD integration

### 5. Safety & Quality
- **Test execution** - Run existing tests before and after changes
- **Rollback capability** - Automatic rollback if tests fail
- **Validation** - Syntax checking, import validation
- **Documentation** - Automatic commit messages and PR descriptions

## 📁 Structure

```
asana-automation/
├── SKILL.md                    # Skill documentation
├── README.md                   # This file
├── scripts/
│   ├── asana_reader.py         # Asana API integration
│   ├── requirement_analyzer.py # Ticket analysis
│   └── asana_orchestrator.py   # Main orchestrator
└── examples/
    └── example_workflow.py     # Usage examples
```

## 🛠️ Installation & Setup

### 1. Asana Configuration
```bash
# Install Asana Python SDK
pip install asana

# Set environment variables
export ASANA_ACCESS_TOKEN="your_personal_access_token"
export ASANA_WORKSPACE="your_workspace_id"
export ASANA_PROJECT="your_project_id"  # Optional
```

### 2. GitHub Configuration
```bash
# Already configured via GitHub skill
gh auth status  # Should show authenticated
```

### 3. Get Asana Access Token
1. Go to https://app.asana.com/0/developer-console
2. Create a personal access token
3. Copy the token and set as environment variable

## 🔧 Usage

### Basic Workflow
```python
from scripts.asana_orchestrator import AsanaOrchestrator

# Initialize orchestrator
orchestrator = AsanaOrchestrator(
    repo_path="/path/to/your/repo",
    github_repo="owner/repo"
)

# Run complete workflow for a ticket
result = orchestrator.run_workflow("1202467984657890")
```

### Command Line Interface
```bash
# List assigned tickets
python scripts/asana_orchestrator.py --list

# Analyze a specific ticket
python scripts/asana_orchestrator.py --analyze 1202467984657890

# Run complete workflow
python scripts/asana_orchestrator.py --ticket 1202467984657890 --repo owner/repo

# Interactive mode
python scripts/asana_orchestrator.py
```

### Step-by-Step Execution
```python
# 1. Get ticket from Asana
ticket = orchestrator.get_ticket("1202467984657890")

# 2. Analyze requirements
analysis = orchestrator.analyze_requirements(ticket)

# 3. Create feature branch
branch = orchestrator.create_feature_branch(ticket, analysis)

# 4. Implement changes
implementation = orchestrator.implement_changes(ticket, analysis)

# 5. Run tests
tests = orchestrator.run_tests()

# 6. Commit changes
commit = orchestrator.commit_changes(ticket, analysis)

# 7. Create PR
pr = orchestrator.create_pull_request(ticket, analysis, branch)
```

## 📋 Ticket Types & Implementation

### Bug Fix Tickets
```yaml
Ticket: "Fix login error with special characters"
Analysis:
  - Type: bug
  - Priority: high
  - Files: auth.py, login.js
  - Changes: Input validation, character escaping
Implementation:
  - Add input sanitization
  - Update validation regex
  - Add test cases
```

### Feature Request Tickets
```yaml
Ticket: "Add dark mode toggle"
Analysis:
  - Type: feature
  - Priority: medium
  - Files: settings.html, styles.css, settings.js
  - Changes: UI toggle, CSS variables, state management
Implementation:
  - Add toggle button
  - Implement CSS variable switching
  - Add localStorage persistence
  - Add tests
```

### Improvement Tickets
```yaml
Ticket: "Refactor database queries"
Analysis:
  - Type: improvement
  - Priority: low
  - Files: models.py, database.py
  - Changes: Replace raw SQL with ORM
Implementation:
  - Install ORM library
  - Replace raw queries
  - Update model definitions
  - Run comparison tests
```

### Security Tickets
```yaml
Ticket: "Add CSRF protection"
Analysis:
  - Type: security
  - Priority: high
  - Files: all forms, middleware
  - Changes: CSRF tokens, validation middleware
Implementation:
  - Add CSRF token generation
  - Add validation middleware
  - Update all forms
  - Add security tests
```

## 🧪 Safety Features

### Pre-Implementation Checks
1. **Ticket validation** - Ensure ticket is valid and not completed
2. **Requirement analysis** - Understand what needs to be done
3. **Scope assessment** - Estimate effort and complexity
4. **Dependency check** - Identify blocking dependencies

### During Implementation
1. **Branch isolation** - Work in feature branch
2. **Incremental changes** - Make small, testable changes
3. **Backup creation** - Automatic backups before changes
4. **Status updates** - Update Asana ticket status

### Post-Implementation Validation
1. **Test execution** - Run all existing tests
2. **Syntax validation** - Check for syntax errors
3. **Import validation** - Ensure imports work
4. **Rollback capability** - Automatic rollback if validation fails

### PR Creation
1. **Detailed description** - Include ticket info, changes, tests
2. **Acceptance criteria** - Link to ticket requirements
3. **Automatic labeling** - Based on ticket type and priority
4. **Reviewer assignment** - Based on project and file patterns

## ⚡ Example Workflows

### Example 1: Bug Fix Automation
```bash
# Ticket: "Fix SQL injection vulnerability in user search"
python scripts/asana_orchestrator.py --ticket 1202467984657893 --repo company/webapp

# Result:
# 1. Creates branch: bug/12024679-fix-sql-injection
# 2. Implements parameterized queries
# 3. Adds input validation
# 4. Runs security tests
# 5. Creates PR with security label
```

### Example 2: Feature Implementation
```bash
# Ticket: "Implement user profile picture upload"
python scripts/asana_orchestrator.py --ticket 1202467984657894 --repo company/webapp

# Result:
# 1. Creates branch: feature/12024679-profile-picture-upload
# 2. Implements file upload endpoint
# 3. Adds image processing
# 4. Creates UI components
# 5. Adds tests for upload functionality
```

### Example 3: Security Enhancement
```bash
# Ticket: "Add rate limiting to API endpoints"
python scripts/asana_orchestrator.py --ticket 1202467984657895 --repo company/api

# Result:
# 1. Creates branch: security/12024679-rate-limiting
# 2. Implements rate limiting middleware
# 3. Adds configuration options
# 4. Creates load tests
# 5. Updates API documentation
```

## 🔮 Future Enhancements

### Planned Features
1. **Real code generation** - Actual implementation based on requirements
2. **AI-powered analysis** - Better understanding of complex requirements
3. **Multi-repo support** - Handle tickets affecting multiple repositories
4. **CI/CD integration** - Automatic deployment after PR merge
5. **Team collaboration** - Assign reviewers, schedule meetings

### Integration Points
1. **Jira/Trello** - Support other project management tools
2. **Slack/Teams** - Notifications and updates
3. **Code review tools** - Integration with Reviewable, Gerrit, etc.
4. **Monitoring** - Track implementation metrics and success rates

## ⚠️ Limitations & Considerations

### Current Limitations
1. **Simulated implementation** - Currently shows what would be done
2. **Language support** - Primarily Python/JavaScript focused
3. **Complex requirements** - May not handle very complex tickets
4. **Human review required** - Critical changes still need human oversight

### When to Use Human Review
- Production database schema changes
- Security-critical authentication systems
- Financial transaction logic
- Legal/compliance-related code
- Major architectural refactors
- When the system reports uncertainty

## 📈 Benefits

### For Developers
1. **Time savings** - Automates repetitive tasks
2. **Consistency** - Standardized implementation approach
3. **Quality** - Automatic testing and validation
4. **Documentation** - Automatic commit messages and PR descriptions

### For Teams
1. **Visibility** - Clear link between tickets and code changes
2. **Accountability** - Automatic status updates and tracking
3. **Efficiency** - Reduced context switching
4. **Quality control** - Standardized review process

### For Organizations
1. **Faster delivery** - Reduced cycle time from ticket to deployment
2. **Better tracking** - Complete audit trail
3. **Improved quality** - Consistent implementation standards
4. **Scalability** - Handle more tickets with same resources

## 🚨 Getting Started

### Quick Start
1. **Configure Asana** - Set up access token and workspace
2. **Configure GitHub** - Ensure gh CLI is authenticated
3. **Test with mock data** - Run with simulated tickets first
4. **Start with simple tickets** - Begin with bug fixes and small features
5. **Monitor and adjust** - Review results and adjust as needed

### Best Practices
1. **Start small** - Begin with non-critical tickets
2. **Review everything** - Always review automated changes
3. **Provide feedback** - Help improve the automation
4. **Document exceptions** - Note when manual intervention was needed
5. **Iterate and improve** - Continuously enhance the automation

---

*Created by OpenClaw AI Assistant - Demonstrating end-to-end development automation*