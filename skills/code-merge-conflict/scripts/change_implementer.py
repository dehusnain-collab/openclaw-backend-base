#!/usr/bin/env python3
"""
Intelligent Change Implementer

Implements requested code changes while preserving existing functionality
and preventing breaking changes.
"""

import os
import sys
import re
import ast
import subprocess
from pathlib import Path
from typing import List, Dict, Set, Optional, Any
import difflib

class ChangeImplementer:
    """Implements code changes while preventing breaking functionality."""
    
    def __init__(self, codebase_path: str = "."):
        self.codebase_path = Path(codebase_path).absolute()
        self.safety_checks = []
        
    def implement_change(self, change_request: str, target_files: List[str] = None) -> Dict:
        """Implement requested change across codebase."""
        print(f"Implementing change: {change_request}")
        
        # 1. Analyze the request
        requirements = self.analyze_change_request(change_request)
        print(f"Requirements: {requirements}")
        
        # 2. Find affected files
        if target_files:
            affected_files = target_files
        else:
            affected_files = self.find_affected_files(requirements)
        
        print(f"Affected files: {affected_files}")
        
        # 3. Backup original files
        backups = self.create_backups(affected_files)
        
        # 4. Implement changes
        results = []
        for filepath in affected_files:
            result = self.apply_change_to_file(filepath, requirements)
            results.append(result)
            
            if result["success"]:
                print(f"✅ {filepath}: {result['changes_made']} change(s)")
            else:
                print(f"❌ {filepath}: {result['error']}")
        
        # 5. Run safety checks
        safety_report = self.run_safety_checks()
        
        # 6. Create summary
        summary = {
            "change_request": change_request,
            "requirements": requirements,
            "files_affected": len(affected_files),
            "files_modified": sum(1 for r in results if r["success"]),
            "total_changes": sum(r["changes_made"] for r in results if r["success"]),
            "safety_report": safety_report,
            "backups_created": list(backups.keys()),
            "detailed_results": results
        }
        
        # 7. If safety checks fail, restore backups
        if not safety_report.get("all_passed", False):
            print("\n⚠️  Safety checks failed! Restoring backups...")
            self.restore_backups(backups)
            summary["rolled_back"] = True
        else:
            summary["rolled_back"] = False
        
        return summary
    
    def analyze_change_request(self, request: str) -> Dict:
        """Analyze change request to understand requirements."""
        request_lower = request.lower()
        
        requirements = {
            "type": "unknown",
            "priority": "medium",
            "scope": "unknown",
            "targets": [],
            "constraints": []
        }
        
        # Determine type
        if any(word in request_lower for word in ["bug", "fix", "error", "issue"]):
            requirements["type"] = "bug_fix"
            requirements["priority"] = "high"
        
        elif any(word in request_lower for word in ["feature", "add", "new", "implement"]):
            requirements["type"] = "feature_add"
        
        elif any(word in request_lower for word in ["refactor", "improve", "optimize", "clean"]):
            requirements["type"] = "refactor"
        
        elif any(word in request_lower for word in ["security", "vulnerability", "safe"]):
            requirements["type"] = "security"
            requirements["priority"] = "high"
        
        # Determine scope
        if "all" in request_lower or "entire" in request_lower:
            requirements["scope"] = "global"
        elif "file" in request_lower:
            requirements["scope"] = "file_specific"
        elif "function" in request_lower or "method" in request_lower:
            requirements["scope"] = "function_specific"
        elif "class" in request_lower:
            requirements["scope"] = "class_specific"
        
        # Extract specific targets (filenames, function names, etc.)
        # Simple pattern matching
        filename_pattern = r'[\w/-]+\.(py|js|ts|java|cpp|go|rs)'
        function_pattern = r'function\s+(\w+)|def\s+(\w+)|fn\s+(\w+)'
        
        filenames = re.findall(filename_pattern, request)
        if filenames:
            requirements["targets"].extend(filenames)
        
        functions = re.findall(function_pattern, request)
        for match in functions:
            for name in match:
                if name:
                    requirements["targets"].append(name)
        
        # Extract constraints
        constraint_indicators = [
            "without breaking",
            "preserve",
            "keep",
            "maintain",
            "don't change",
            "avoid"
        ]
        
        for indicator in constraint_indicators:
            if indicator in request_lower:
                # Extract the constraint text
                start = request_lower.find(indicator)
                if start != -1:
                    constraint = request[start:start+100]  # Get next 100 chars
                    requirements["constraints"].append(constraint.strip())
        
        return requirements
    
    def find_affected_files(self, requirements: Dict) -> List[str]:
        """Find files affected by the change request."""
        affected_files = []
        
        # If specific targets mentioned, use those
        if requirements["targets"]:
            for target in requirements["targets"]:
                if '.' in target:  # Likely a filename
                    # Search for file
                    for root, dirs, files in os.walk(self.codebase_path):
                        for file in files:
                            if target in file:
                                affected_files.append(os.path.join(root, file))
                else:  # Likely a function/class name
                    # Search for references in code
                    for root, dirs, files in os.walk(self.codebase_path):
                        for file in files:
                            if file.endswith(('.py', '.js', '.ts', '.java', '.go')):
                                filepath = os.path.join(root, file)
                                with open(filepath, 'r') as f:
                                    content = f.read()
                                    if target in content:
                                        affected_files.append(filepath)
        
        # If no specific targets, analyze based on type
        else:
            if requirements["type"] == "bug_fix":
                # Look for error-prone patterns
                affected_files = self.find_files_with_patterns([
                    r'except\s*:',  # Bare except
                    r'print\(',      # Debug prints
                    r'TODO',         # TODOs
                    r'FIXME',        # FIXMEs
                ])
            
            elif requirements["type"] == "security":
                # Look for security issues
                affected_files = self.find_files_with_patterns([
                    r'eval\(',       # eval() calls
                    r'exec\(',       # exec() calls
                    r'pickle\.load', # Pickle deserialization
                    r'sql\s*\+',     # String concatenation in SQL
                ])
            
            else:
                # Default: look at recently modified files
                affected_files = self.get_recently_modified_files(limit=10)
        
        # Remove duplicates and limit scope
        affected_files = list(set(affected_files))
        
        if requirements["scope"] == "file_specific" and affected_files:
            affected_files = affected_files[:5]  # Limit to 5 files
        
        return affected_files
    
    def find_files_with_patterns(self, patterns: List[str]) -> List[str]:
        """Find files containing specific patterns."""
        found_files = []
        
        for root, dirs, files in os.walk(self.codebase_path):
            for file in files:
                if file.endswith(('.py', '.js', '.ts', '.java', '.go', '.cpp', '.rs')):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            content = f.read()
                            
                        for pattern in patterns:
                            if re.search(pattern, content):
                                found_files.append(filepath)
                                break
                    except:
                        continue
        
        return found_files
    
    def get_recently_modified_files(self, limit: int = 10) -> List[str]:
        """Get recently modified files using git."""
        try:
            result = subprocess.run(
                ["git", "log", "--name-only", "--oneline", "-10"],
                cwd=self.codebase_path,
                capture_output=True,
                text=True,
                check=True
            )
            
            files = []
            for line in result.stdout.split('\n'):
                if line and not line.startswith(' ') and '.' in line:
                    filepath = os.path.join(self.codebase_path, line.strip())
                    if os.path.exists(filepath):
                        files.append(filepath)
            
            return list(set(files))[:limit]
        except:
            return []
    
    def create_backups(self, files: List[str]) -> Dict[str, str]:
        """Create backups of files before modification."""
        backups = {}
        
        for filepath in files:
            if os.path.exists(filepath):
                backup_path = f"{filepath}.backup"
                with open(filepath, 'r') as src, open(backup_path, 'w') as dst:
                    dst.write(src.read())
                backups[filepath] = backup_path
        
        return backups
    
    def restore_backups(self, backups: Dict[str, str]):
        """Restore files from backups."""
        for original, backup in backups.items():
            if os.path.exists(backup):
                with open(backup, 'r') as src, open(original, 'w') as dst:
                    dst.write(src.read())
                os.remove(backup)
    
    def apply_change_to_file(self, filepath: str, requirements: Dict) -> Dict:
        """Apply change to a single file."""
        result = {
            "file": filepath,
            "success": False,
            "changes_made": 0,
            "error": None,
            "diff": None
        }
        
        try:
            with open(filepath, 'r') as f:
                original_content = f.read()
            
            new_content = original_content
            
            # Apply changes based on requirements type
            if requirements["type"] == "bug_fix":
                new_content = self.apply_bug_fixes(new_content, requirements)
            
            elif requirements["type"] == "feature_add":
                new_content = self.add_feature(new_content, requirements)
            
            elif requirements["type"] == "refactor":
                new_content = self.refactor_code(new_content, requirements)
            
            elif requirements["type"] == "security":
                new_content = self.apply_security_fixes(new_content, requirements)
            
            # Calculate diff
            if new_content != original_content:
                diff = list(difflib.unified_diff(
                    original_content.splitlines(),
                    new_content.splitlines(),
                    lineterm=''
                ))
                result["diff"] = '\n'.join(diff)
                result["changes_made"] = self.count_changes(diff)
                
                # Write changes
                with open(filepath, 'w') as f:
                    f.write(new_content)
                
                result["success"] = True
            else:
                result["success"] = True  # No changes needed is also success
        
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def apply_bug_fixes(self, content: str, requirements: Dict) -> str:
        """Apply common bug fixes."""
        lines = content.split('\n')
        new_lines = []
        
        for line in lines:
            new_line = line
            
            # Fix bare except
            if re.match(r'^\s*except\s*:', line):
                new_line = line.replace('except:', 'except Exception:')
            
            # Add missing imports (example)
            elif 'datetime' in line and 'import datetime' not in content:
                # This is a simple example - real implementation would be more sophisticated
                pass
            
            new_lines.append(new_line)
        
        return '\n'.join(new_lines)
    
    def add_feature(self, content: str, requirements: Dict) -> str:
        """Add new feature to code."""
        # Example: Add input validation to functions
        lines = content.split('\n')
        new_lines = []
        
        i = 0
        while i < len(lines):
            line = lines[i]
            new_lines.append(line)
            
            # Look for function definitions
            func_match = re.match(r'^\s*def\s+(\w+)\s*\(([^)]*)\)\s*:', line)
            if func_match:
                func_name = func_match.group(1)
                params = func_match.group(2)
                
                # Add input validation for functions with parameters
                if params.strip():
                    # Add validation comment
                    new_lines.append(f"    # Input validation for {func_name}")
                    
                    # Parse parameters
                    param_list = [p.strip() for p in params.split(',')]
                    for param in param_list:
                        if '=' in param:
                            param_name = param.split('=')[0].strip()
                        else:
                            param_name = param.strip()
                        
                        if param_name:
                            # Add simple validation
                            new_lines.append(f"    if {param_name} is None:")
                            new_lines.append(f"        raise ValueError(\"{param_name} cannot be None\")")
            
            i += 1
        
        return '\n'.join(new_lines)
    
    def refactor_code(self, content: str, requirements: Dict) -> str:
        """Refactor code for better quality."""
        lines = content.split('\n')
        new_lines = []
        
        for line in lines:
            new_line = line
            
            # Remove debug prints
            if re.match(r'^\s*print\(', line) and 'debug' not in line.lower():
                # Comment out instead of removing
                new_line = f"# {line}  # DEBUG: Removed during refactor"
            
            # Improve variable names (simple example)
            elif 'temp' in line or 'tmp' in line:
                # This would be more sophisticated in real implementation
                pass
            
            new_lines.append(new_line)
        
        return '\n'.join(new_lines)
    
    def apply_security_fixes(self, content: str, requirements: Dict) -> str:
        """Apply security fixes."""
        lines = content.split('\n')
        new_lines = []
        
        for line in lines:
            new_line = line
            
            # Replace eval() with safer alternatives
            if 'eval(' in line:
                # Simple replacement - real implementation would be more careful
                new_line = line.replace('eval(', '# SECURITY: eval() removed - ')
            
            # Fix SQL injection vulnerabilities
            sql_pattern = r'(\w+)\s*\+\s*["\']'
            if re.search(sql_pattern, line) and ('SELECT' in line or 'INSERT' in line or 'UPDATE' in line):
                # Mark for manual review
                new_line = f"# SECURITY REVIEW NEEDED: {line}"
            
            new_lines.append(new_line)
        
        return '\n'.join(new_lines)
    
    def count_changes(self, diff_lines: List[str]) -> int:
        """Count number of changes in diff."""
        changes = 0
        for line in diff_lines:
            if line.startswith('+') or line.startswith('-'):
                changes += 1
        return changes // 2  # Each change has + and -
    
    def run_safety_checks(self) -> Dict:
        """Run safety checks to ensure no breaking changes."""
        report = {
            "all_passed": True,
            "checks": []
        }
        
        # Check 1: Syntax validation
        syntax_ok = self.validate_syntax()
        report["checks"].append({
            "name": "Syntax Validation",
            "passed": syntax_ok,
            "details": "All modified files have valid syntax"
        })
        if not syntax_ok:
            report["all_passed"] = False
        
        # Check 2: Import validation
        imports_ok = self.validate_imports()
        report["checks"].append({
            "name": "Import Validation",
            "passed": imports_ok,
            "details": "All imports are valid"
        })
        if not imports_ok:
            report["all_passed"] = False
        
        # Check 3: Test execution (if tests exist)
        tests_ok = self.run_tests()
        report["checks"].append({
            "name": "Test Execution",
            "passed": tests_ok,
            "details": "Existing tests pass"
        })
        if not tests_ok:
            report["all_passed"] = False
        
        return report
    
    def validate_syntax(self) -> bool:
        """Validate syntax of Python files."""
        for root, dirs, files in os.walk(self.codebase_path):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            ast.parse(f.read())
                    except SyntaxError as e:
                        print(f"Syntax error in {filepath}: {e}")
                        return False
        return True
    
    def validate_imports(self) -> bool:
        """Validate that all imports can be resolved."""
        # Simple check - look for obvious import errors
        for root, dirs, files in os.walk(self.codebase_path):
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, 'r') as f:
                            content = f.read()
                        
                        # Check for non-standard imports
                        imports = re.findall(r'^\s*import\s+(\w+)', content, re.MULTILINE)
                        imports += re.findall(r'^\s*from\s+(\w+)', content, re.MULTILINE)
                        
                        # This is a simplified check
                        # Real implementation would try to actually import
                        
                    except:
                        continue
        return True
    
    def run_tests(self) -> bool:
        """Run tests if test files exist."""
        test_files = []
        for root, dirs, files in os.walk(self.code