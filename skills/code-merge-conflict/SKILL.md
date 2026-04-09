---
name: code-merge-conflict
description: "Intelligent code merging and conflict resolution. Use when: (1) merging branches with conflicts, (2) resolving merge conflicts while preserving functionality, (3) implementing requested changes without breaking existing code, (4) reviewing PR changes for potential issues. NOT for: simple git operations without conflicts (use git directly), or when human review is absolutely required for critical systems."
metadata:
  {
    "openclaw":
      {
        "emoji": "🔀",
        "requires": { "bins": ["git", "python3"] },
        "install": [],
      },
  }
---

# Code Merge & Conflict Resolution Skill

Intelligent handling of code merges, conflict resolution, and change implementation while preserving functionality.

## When to Use

✅ **USE this skill when:**

- Git merge has conflicts that need resolution
- PR review requests specific changes
- Need to merge branches while keeping all functionality intact
- Implementing feature requests without breaking existing code
- Code review with suggested modifications

## When NOT to Use

❌ **DON'T use this skill when:**

- Simple git operations (merge without conflicts) → use `git` directly
- Critical production systems without human oversight
- Legal/compliance code changes requiring human review
- Complete rewrites or architectural changes

## Core Principles

1. **Preserve functionality** - Never break working code
2. **Understand context** - Read surrounding code to understand intent
3. **Test changes** - Verify changes don't introduce regressions
4. **Document decisions** - Explain why specific resolutions were chosen

## Workflow

### 1. Conflict Resolution Process

```bash
# Step 1: Identify conflicts
git status
git diff --name-only --diff-filter=U

# Step 2: Analyze each conflict file
for file in $(git diff --name-only --diff-filter=U); do
  echo "=== Analyzing $file ==="
  git diff HEAD:$file MERGE_HEAD:$file
done

# Step 3: Create resolution strategy
# - Keep both changes if complementary
# - Choose newer version if it supersedes old
# - Merge intelligently if both have value
```

### 2. Change Implementation Process

```bash
# Step 1: Understand requested changes
# Read PR comments, issue descriptions, requirements

# Step 2: Analyze current codebase
# - What functions/modules are affected
# - What dependencies exist
# - What tests need updating

# Step 3: Implement changes
# - Make minimal necessary changes
# - Preserve existing interfaces
# - Add/update tests

# Step 4: Verify no regressions
# Run existing tests
# Check for breaking changes
```

## Conflict Resolution Strategies

### Strategy 1: Keep Both (Complementary Changes)
```
<<<<<<< HEAD
function calculateTotal(items) {
    return items.reduce((sum, item) => sum + item.price, 0);
=======
function calculateTotal(items, taxRate = 0) {
    const subtotal = items.reduce((sum, item) => sum + item.price, 0);
    return subtotal + (subtotal * taxRate);
>>>>>>> feature/tax-calculation
}

RESOLUTION:
function calculateTotal(items, taxRate = 0) {
    const subtotal = items.reduce((sum, item) => sum + item.price, 0);
    return subtotal + (subtotal * taxRate);
}
```

### Strategy 2: Choose Newer (Supersedes Old)
```
<<<<<<< HEAD
const API_URL = "https://old-api.example.com";
=======
const API_URL = "https://new-api.example.com/v2";
>>>>>>> feature/api-upgrade

RESOLUTION:
const API_URL = "https://new-api.example.com/v2";
```

### Strategy 3: Intelligent Merge (Both Have Value)
```
<<<<<<< HEAD
function validateUser(user) {
    if (!user.email) return false;
    if (!user.password) return false;
    return true;
=======
function validateUser(user) {
    if (!user.email || !user.email.includes('@')) return false;
    if (!user.password || user.password.length < 8) return false;
    if (!user.username) return false;
    return true;
>>>>>>> feature/validation-improvements

RESOLUTION:
function validateUser(user) {
    if (!user.email || !user.email.includes('@')) return false;
    if (!user.password || user.password.length < 8) return false;
    if (!user.username) return false;
    return true;
}
```

## Implementation Templates

### Template: Resolve Merge Conflict
```python
#!/usr/bin/env python3
"""
Intelligent conflict resolution for: {filename}
"""

def analyze_conflict(file_content):
    """Analyze conflict markers and propose resolution."""
    lines = file_content.split('\n')
    in_conflict = False
    ours = []
    theirs = []
    result = []
    
    for line in lines:
        if line.startswith('<<<<<<<'):
            in_conflict = True
            ours = []
        elif line.startswith('======='):
            in_conflict = True
            theirs = []
        elif line.startswith('>>>>>>>'):
            in_conflict = False
            # Analyze and resolve
            resolution = resolve_conflict(ours, theirs)
            result.extend(resolution)
        elif in_conflict:
            if ours is not None and theirs is None:
                ours.append(line)
            else:
                theirs.append(line)
        else:
            result.append(line)
    
    return '\n'.join(result)

def resolve_conflict(ours, theirs):
    """Intelligently resolve conflict between two code blocks."""
    # Strategy selection logic
    if is_complementary(ours, theirs):
        return merge_complementary(ours, theirs)
    elif is_superseding(theirs, ours):
        return theirs
    elif is_superseding(ours, theirs):
        return ours
    else:
        return intelligent_merge(ours, theirs)
```

### Template: Implement Requested Changes
```python
#!/usr/bin/env python3
"""
Implement requested changes for: {feature/issue}
"""

class ChangeImplementer:
    def __init__(self, codebase_path):
        self.codebase_path = codebase_path
        
    def implement_change(self, change_request):
        """Implement requested change without breaking existing functionality."""
        # 1. Understand the request
        requirements = self.analyze_requirements(change_request)
        
        # 2. Find affected code
        affected_files = self.find_affected_code(requirements)
        
        # 3. Make changes
        for file in affected_files:
            self.apply_change(file, requirements)
            
        # 4. Verify no regressions
        self.run_tests()
        self.check_for_breaking_changes()
        
    def apply_change(self, filepath, requirements):
        """Apply change to a single file."""
        with open(filepath, 'r') as f:
            content = f.read()
            
        # Apply change based on type
        if requirements['type'] == 'bug_fix':
            new_content = self.apply_bug_fix(content, requirements)
        elif requirements['type'] == 'feature_add':
            new_content = self.add_feature(content, requirements)
        elif requirements['type'] == 'refactor':
            new_content = self.refactor_code(content, requirements)
            
        # Write back
        with open(filepath, 'w') as f:
            f.write(new_content)
```

## Safety Checks

### Pre-Merge Checklist
```bash
# 1. Run tests
npm test  # or pytest, go test, etc.

# 2. Check for type errors
tsc --noEmit  # for TypeScript
mypy .        # for Python

# 3. Lint code
eslint .      # for JavaScript
flake8 .      # for Python

# 4. Build verification
npm run build
go build ./...
```

### Post-Merge Verification
```bash
# 1. Verify merge succeeded
git status

# 2. Run comprehensive tests
./run_all_tests.sh

# 3. Check critical functionality
./verify_critical_paths.sh

# 4. Document resolution
echo "Merge resolved: $(date)" >> MERGE_LOG.md
echo "Conflicts: $(git diff --name-only --diff-filter=U | wc -l)" >> MERGE_LOG.md
echo "Strategy used: Intelligent merge preserving both functionalities" >> MERGE_LOG.md
```

## Examples

### Example 1: Resolving API Conflict
```bash
# Conflict in API endpoint definition
<<<<<<< HEAD
app.get('/api/users', getUsers);
=======
app.get('/api/v2/users', getUsersV2);
>>>>>>> feature/api-v2

# Resolution: Support both during transition
app.get('/api/users', getUsers);      # Legacy support
app.get('/api/v2/users', getUsersV2); # New version
```

### Example 2: Implementing Code Review Changes
```bash
# Review comment: "Add input validation to prevent SQL injection"
# Current code:
def get_user(user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return execute_query(query)

# Implementation:
def get_user(user_id):
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("Invalid user ID")
    query = "SELECT * FROM users WHERE id = %s"
    return execute_query(query, (user_id,))
```

## Notes

- Always create backup before major merges: `git branch backup-before-merge`
- Use `git merge --abort` if resolution goes wrong
- Document reasoning for complex resolutions
- When in doubt, ask for human review
- Test, test, test!