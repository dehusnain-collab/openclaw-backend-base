#!/usr/bin/env python3
"""
Example demonstrating conflict resolution and change implementation.

This file simulates a git merge conflict and shows how the skill
would resolve it while preserving functionality.
"""

# ============================================
# EXAMPLE 1: SIMPLE CONFLICT
# ============================================

# Original file content (before conflict)
original_content = '''def calculate_total(items):
    """Calculate total price of items."""
    total = 0
    for item in items:
        total += item.price
    return total

def validate_user(user):
    """Validate user object."""
    if not user.email:
        return False
    if not user.password:
        return False
    return True
'''

# Conflict scenario: Two branches made different changes
conflict_content = '''def calculate_total(items):
    """Calculate total price of items."""
<<<<<<< HEAD
    total = 0
    for item in items:
        total += item.price
    return total
=======
    # More efficient implementation
    return sum(item.price for item in items)
>>>>>>> feature/optimize-calculations

def validate_user(user):
    """Validate user object."""
<<<<<<< HEAD
    if not user.email:
        return False
    if not user.password:
        return False
    return True
=======
    # Enhanced validation
    if not user.email or '@' not in user.email:
        return False
    if not user.password or len(user.password) < 8:
        return False
    if not user.username:
        return False
    return True
>>>>>>> feature/enhanced-validation
'''

# ============================================
# RESOLUTION STRATEGY
# ============================================

# The skill would analyze this conflict and determine:
# 1. For calculate_total: "theirs" is more efficient and supersedes "ours"
# 2. For validate_user: "theirs" adds enhanced validation (complementary)

resolved_content = '''def calculate_total(items):
    """Calculate total price of items."""
    # More efficient implementation
    return sum(item.price for item in items)

def validate_user(user):
    """Validate user object."""
    # Enhanced validation
    if not user.email or '@' not in user.email:
        return False
    if not user.password or len(user.password) < 8:
        return False
    if not user.username:
        return False
    return True
'''

# ============================================
# EXAMPLE 2: CHANGE IMPLEMENTATION
# ============================================

# Change request: "Add input validation to prevent SQL injection"
original_sql_code = '''def get_user_by_id(user_id):
    """Get user by ID from database."""
    query = f"SELECT * FROM users WHERE id = {user_id}"
    return execute_query(query)

def search_users(name):
    """Search users by name."""
    query = f"SELECT * FROM users WHERE name LIKE '%{name}%'"
    return execute_query(query)
'''

# After implementing the change request:
improved_sql_code = '''def get_user_by_id(user_id):
    """Get user by ID from database."""
    # Input validation added
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("Invalid user ID")
    
    # Parameterized query to prevent SQL injection
    query = "SELECT * FROM users WHERE id = %s"
    return execute_query(query, (user_id,))

def search_users(name):
    """Search users by name."""
    # Input validation added
    if not isinstance(name, str):
        raise ValueError("Name must be a string")
    
    # Parameterized query to prevent SQL injection
    query = "SELECT * FROM users WHERE name LIKE %s"
    return execute_query(query, (f"%{name}%",))
'''

# ============================================
# EXAMPLE 3: COMPLEX MERGE
# ============================================

# Scenario: Two features adding different functionality to same function
complex_conflict = '''def process_order(order):
    """Process customer order."""
<<<<<<< HEAD
    # Feature A: Add tax calculation
    subtotal = sum(item.price * item.quantity for item in order.items)
    tax = subtotal * 0.08  # 8% tax
    total = subtotal + tax
    return total
=======
    # Feature B: Add discount calculation
    subtotal = sum(item.price * item.quantity for item in order.items)
    if order.customer.is_premium:
        discount = subtotal * 0.10  # 10% discount for premium
        total = subtotal - discount
    else:
        total = subtotal
    return total
>>>>>>> feature/add-discounts
'''

# Intelligent merge: Combine both features
intelligent_resolution = '''def process_order(order):
    """Process customer order."""
    # Combined: Both tax and discount calculations
    subtotal = sum(item.price * item.quantity for item in order.items)
    
    # Feature B: Discount calculation
    if order.customer.is_premium:
        discount = subtotal * 0.10  # 10% discount for premium
        subtotal_after_discount = subtotal - discount
    else:
        subtotal_after_discount = subtotal
    
    # Feature A: Tax calculation
    tax = subtotal_after_discount * 0.08  # 8% tax on discounted amount
    total = subtotal_after_discount + tax
    
    return total
'''

# ============================================
# USAGE EXAMPLE
# ============================================

def demonstrate_skill():
    """Demonstrate the skill in action."""
    print("=== Code Merge & Conflict Resolution Skill ===")
    print("\n1. Detecting and analyzing conflicts...")
    print("2. Determining resolution strategy...")
    print("3. Implementing changes without breaking functionality...")
    print("4. Running safety checks...")
    
    print("\n=== Example Results ===")
    print("\nOriginal calculate_total:")
    print("  total = 0")
    print("  for item in items: total += item.price")
    
    print("\nOptimized calculate_total (after merge):")
    print("  return sum(item.price for item in items)")
    
    print("\nOriginal validate_user:")
    print("  Checks: email, password")
    
    print("\nEnhanced validate_user (after merge):")
    print("  Checks: valid email format, password length >= 8, username")
    
    print("\n=== Safety Features ===")
    print("• Preserves existing functionality")
    print("• Adds input validation")
    print("• Prevents SQL injection")
    print("• Runs syntax checks")
    print("• Creates backups before changes")
    print("• Rolls back if safety checks fail")

if __name__ == "__main__":
    demonstrate_skill()
    print("\n✅ Skill ready for use!")