# Code Merge & Conflict Resolution Skill

Intelligent code merging, conflict resolution, and change implementation while preserving functionality.

## 🎯 Purpose

This skill enables intelligent handling of:
- **Git merge conflicts** - Resolving conflicts while keeping all functionality intact
- **Code change requests** - Implementing requested changes without breaking existing code
- **PR reviews** - Making suggested modifications safely
- **Refactoring** - Improving code while maintaining behavior

## 🚀 Features

### 1. Intelligent Conflict Resolution
- **Complementary changes** - Merge both when they don't conflict
- **Superseding changes** - Choose newer/better version when appropriate
- **Intelligent merging** - Combine functionality when both have value
- **Context-aware** - Understands code structure and relationships

### 2. Safe Change Implementation
- **Input validation** - Add validation without breaking existing calls
- **Security fixes** - Implement security improvements safely
- **Bug fixes** - Apply fixes while preserving functionality
- **Feature additions** - Add features without breaking existing code

### 3. Safety Mechanisms
- **Backup creation** - Automatic backups before changes
- **Syntax validation** - Verify code syntax after changes
- **Import validation** - Check that imports still work
- **Test execution** - Run existing tests to prevent regressions
- **Rollback capability** - Automatic rollback if safety checks fail

## 📁 Structure

```
code-merge-conflict/
├── SKILL.md                    # Skill documentation
├── README.md                   # This file
├── scripts/
│   ├── merge_resolver.py       # Conflict resolution logic
│   └── change_implementer.py   # Change implementation logic
└── examples/
    └── example_conflict.py     # Usage examples
```

## 🛠️ Usage

### Basic Conflict Resolution
```python
from scripts.merge_resolver import MergeConflictResolver

resolver = MergeConflictResolver("path/to/repo")
conflicts = resolver.detect_conflicts()

if conflicts:
    analysis = resolver.analyze_conflict(conflicts[0])
    print(f"Strategy: {analysis['recommended_strategy']}")
    resolver.resolve_conflicts()
```

### Implementing Changes
```python
from scripts.change_implementer import ChangeImplementer

implementer = ChangeImplementer("path/to/repo")
result = implementer.implement_change(
    "Add input validation to prevent SQL injection",
    ["database.py", "models.py"]
)

print(f"Modified {result['files_modified']} files")
print(f"Made {result['total_changes']} changes")
```

## 🔍 Resolution Strategies

### Strategy 1: Keep Both (Complementary)
```
<<<<<<< HEAD
function calculate(items) { return sum(items); }
=======
function calculate(items) { return items.reduce((a,b) => a+b, 0); }
>>>>>>> branch

RESOLUTION:
function calculate(items) { 
    // Both implementations preserved
    console.log("Using optimized version");
    return items.reduce((a,b) => a+b, 0);
}
```

### Strategy 2: Choose Newer (Supersedes)
```
<<<<<<< HEAD
const API_URL = "https://old.example.com";
=======
const API_URL = "https://new.example.com/v2";
>>>>>>> feature/upgrade

RESOLUTION:
const API_URL = "https://new.example.com/v2";
```

### Strategy 3: Intelligent Merge
```
<<<<<<< HEAD
function validate(user) {
    if (!user.email) return false;
    return true;
}
=======
function validate(user) {
    if (!user.email.includes('@')) return false;
    if (!user.username) return false;
    return true;
}
>>>>>>> feature/enhance

RESOLUTION:
function validate(user) {
    if (!user.email || !user.email.includes('@')) return false;
    if (!user.username) return false;
    return true;
}
```

## 🧪 Safety Checks

### Pre-Change Checks
1. **Syntax validation** - All files must have valid syntax
2. **Import validation** - All imports must be resolvable
3. **Backup creation** - Automatic backups of all modified files

### Post-Change Checks
1. **Test execution** - Run existing tests (if available)
2. **Diff review** - Show what changes were made
3. **Rollback capability** - Automatic rollback if checks fail

## 📋 Examples

### Example 1: Resolving API Conflict
```python
# Request: "Merge API v1 and v2 changes"
# Result: Supports both during transition
app.get('/api/users', get_users_v1)      # Legacy
app.get('/api/v2/users', get_users_v2)   # New
```

### Example 2: Implementing Security Fix
```python
# Request: "Add input validation to prevent SQL injection"
# Before:
query = f"SELECT * FROM users WHERE id = {user_id}"

# After:
if not isinstance(user_id, int):
    raise ValueError("Invalid user ID")
query = "SELECT * FROM users WHERE id = %s"
execute_query(query, (user_id,))
```

### Example 3: Complex Feature Merge
```python
# Feature A: Add tax calculation
# Feature B: Add discount calculation
# Result: Combined calculation with proper order
subtotal = calculate_subtotal(order)
discounted = apply_discount(subtotal, order.customer)
total = add_tax(discounted)
```

## ⚠️ Limitations

1. **Not for critical systems** - Always human review for production
2. **Language specific** - Currently optimized for Python/JavaScript
3. **Complex refactors** - Major architectural changes need manual review
4. **Legal/compliance** - Never use for compliance-critical changes

## 🚨 When to Use Human Review

- Production database schema changes
- Security-critical authentication systems
- Financial transaction logic
- Legal/compliance-related code
- Major architectural refactors
- When the skill reports uncertainty

## 📈 Benefits

1. **Time savings** - Automates tedious merge conflicts
2. **Quality improvement** - Consistent, intelligent resolutions
3. **Risk reduction** - Safety checks prevent breaking changes
4. **Knowledge retention** - Documents resolution reasoning
5. **Team efficiency** - Reduces back-and-forth on PR reviews

## 🔮 Future Enhancements

1. **Multi-language support** - More programming languages
2. **AI-powered analysis** - Deeper understanding of code intent
3. **Integration with CI/CD** - Automated merge conflict resolution
4. **Learning from patterns** - Improve based on past resolutions
5. **Team customization** - Adapt to team's coding standards

---

*Created by OpenClaw AI Assistant - Demonstrating intelligent code management capabilities*