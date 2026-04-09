#!/usr/bin/env python3
"""
Requirement Analyzer - Analyze Asana ticket requirements.
"""

import re
import json
from typing import Dict, List, Tuple
from datetime import datetime

class RequirementAnalyzer:
    """Analyze ticket requirements to extract actionable tasks."""
    
    def __init__(self):
        # Common patterns for different ticket types
        self.patterns = {
            "bug": [
                r'bug', r'error', r'fix', r'issue', r'broken', r'crash',
                r'doesn\'t work', r'not working', r'fails', r'problem'
            ],
            "feature": [
                r'add', r'new', r'implement', r'create', r'feature',
                r'enhancement', r'capability', r'functionality'
            ],
            "improvement": [
                r'improve', r'enhance', r'optimize', r'refactor', r'clean',
                r'better', r'faster', r'simplify', r'rewrite'
            ],
            "security": [
                r'security', r'vulnerability', r'safe', r'protect',
                r'csrf', r'xss', r'injection', r'auth', r'authentication'
            ],
            "documentation": [
                r'doc', r'readme', r'comment', r'document', r'guide',
                r'tutorial', r'example', r'api docs'
            ],
            "test": [
                r'test', r'coverage', r'unit test', r'integration',
                r'validation', r'verify', r'assert'
            ]
        }
        
        # File extension patterns
        self.file_patterns = {
            'python': r'[\w/-]+\.py\b',
            'javascript': r'[\w/-]+\.js\b',
            'typescript': r'[\w/-]+\.ts\b',
            'html': r'[\w/-]+\.html?\b',
            'css': r'[\w/-]+\.css\b',
            'java': r'[\w/-]+\.java\b',
            'go': r'[\w/-]+\.go\b',
            'rust': r'[\w/-]+\.rs\b',
            'sql': r'[\w/-]+\.sql\b',
            'config': r'[\w/-]+\.(json|yaml|yml|toml|ini)\b'
        }
        
        # Action patterns for extracting changes
        self.action_patterns = [
            (r'add\s+([^.,;]+)', 'add'),
            (r'remove\s+([^.,;]+)', 'remove'),
            (r'update\s+([^.,;]+)', 'update'),
            (r'fix\s+([^.,;]+)', 'fix'),
            (r'change\s+([^.,;]+)', 'change'),
            (r'implement\s+([^.,;]+)', 'implement'),
            (r'create\s+([^.,;]+)', 'create'),
            (r'refactor\s+([^.,;]+)', 'refactor'),
            (r'replace\s+([^.,;]+)', 'replace'),
            (r'move\s+([^.,;]+)', 'move'),
            (r'rename\s+([^.,;]+)', 'rename'),
            (r'delete\s+([^.,;]+)', 'delete')
        ]
    
    def analyze_ticket(self, ticket: Dict) -> Dict:
        """Analyze ticket to extract requirements."""
        name = ticket.get("name", "")
        description = ticket.get("description", "")
        full_text = f"{name} {description}".lower()
        
        analysis = {
            "ticket_id": ticket.get("id", ""),
            "ticket_name": name,
            "ticket_url": ticket.get("url", ""),
            "type": self._determine_type(full_text),
            "priority": self._determine_priority(full_text),
            "estimated_effort": self._estimate_effort(full_text),
            "complexity": self._estimate_complexity(full_text),
            "files_affected": self._extract_files(full_text),
            "changes_needed": self._extract_changes(full_text),
            "dependencies": self._extract_dependencies(full_text),
            "tests_required": self._extract_tests(full_text),
            "acceptance_criteria": self._extract_acceptance_criteria(description),
            "implementation_steps": self._generate_implementation_steps(full_text),
            "estimated_time": self._estimate_time(full_text)
        }
        
        return analysis
    
    def _determine_type(self, text: str) -> str:
        """Determine ticket type based on keywords."""
        scores = {}
        
        for ticket_type, keywords in self.patterns.items():
            score = 0
            for keyword in keywords:
                if re.search(r'\b' + keyword + r'\b', text):
                    score += 1
            scores[ticket_type] = score
        
        # Return type with highest score
        if scores:
            return max(scores.items(), key=lambda x: x[1])[0]
        return "task"
    
    def _determine_priority(self, text: str) -> str:
        """Determine ticket priority."""
        high_priority = ['urgent', 'critical', 'blocker', 'asap', 'immediately', 'production down']
        medium_priority = ['important', 'priority', 'soon', 'high priority']
        
        for word in high_priority:
            if re.search(r'\b' + word + r'\b', text):
                return "high"
        
        for word in medium_priority:
            if re.search(r'\b' + word + r'\b', text):
                return "medium"
        
        return "low"
    
    def _estimate_effort(self, text: str) -> str:
        """Estimate effort required (small/medium/large)."""
        word_count = len(text.split())
        
        # Keywords indicating larger effort
        large_effort = ['refactor', 'rewrite', 'migrate', 'redesign', 'architecture']
        medium_effort = ['implement', 'add', 'create', 'update', 'enhance']
        
        for word in large_effort:
            if re.search(r'\b' + word + r'\b', text):
                return "large"
        
        for word in medium_effort:
            if re.search(r'\b' + word + r'\b', text):
                return "medium"
        
        if word_count > 200:
            return "medium"
        elif word_count > 50:
            return "small"
        else:
            return "very small"
    
    def _estimate_complexity(self, text: str) -> str:
        """Estimate complexity (low/medium/high)."""
        high_complexity = ['security', 'auth', 'database', 'migration', 'integration', 'api']
        medium_complexity = ['ui', 'interface', 'form', 'validation', 'test']
        
        for word in high_complexity:
            if re.search(r'\b' + word + r'\b', text):
                return "high"
        
        for word in medium_complexity:
            if re.search(r'\b' + word + r'\b', text):
                return "medium"
        
        return "low"
    
    def _extract_files(self, text: str) -> List[str]:
        """Extract likely affected files."""
        files = []
        
        # Look for file extensions
        for lang, pattern in self.file_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            files.extend(matches)
        
        # Look for directory references
        dir_patterns = [
            r'in\s+([\w/-]+/)[\w/-]*',
            r'from\s+([\w/-]+/)[\w/-]*',
            r'to\s+([\w/-]+/)[\w/-]*',
            r'file\s+([\w/-]+\.\w+)',
            r'folder\s+([\w/-]+/)'
        ]
        
        for pattern in dir_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            files.extend(matches)
        
        # Deduplicate and clean
        files = list(set(files))
        files = [f.strip() for f in files if f.strip()]
        
        return files
    
    def _extract_changes(self, text: str) -> List[Dict]:
        """Extract specific changes needed."""
        changes = []
        
        for pattern, action in self.action_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                changes.append({
                    "action": action,
                    "target": match.strip(),
                    "description": f"{action} {match.strip()}"
                })
        
        return changes
    
    def _extract_dependencies(self, text: str) -> List[str]:
        """Extract dependencies mentioned."""
        dependencies = []
        
        dep_patterns = [
            r'depend[s|ent]*\s+on\s+([^.,;]+)',
            r'requires?\s+([^.,;]+)',
            r'needs?\s+([^.,;]+)',
            r'after\s+([^.,;]+)',
            r'before\s+([^.,;]+)',
            r'prerequisite\s+([^.,;]+)',
            r'blocked by\s+([^.,;]+)'
        ]
        
        for pattern in dep_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dependencies.extend([m.strip() for m in matches])
        
        return list(set(dependencies))
    
    def _extract_tests(self, text: str) -> List[str]:
        """Extract test requirements."""
        tests = []
        
        test_keywords = {
            "unit": ["unit test", "unit tests", "test function", "test method"],
            "integration": ["integration test", "integration tests", "end-to-end", "e2e"],
            "ui": ["ui test", "ui tests", "browser test", "selenium", "cypress"],
            "performance": ["performance test", "load test", "stress test", "benchmark"],
            "security": ["security test", "pen test", "vulnerability scan"]
        }
        
        for test_type, keywords in test_keywords.items():
            for keyword in keywords:
                if re.search(r'\b' + keyword + r'\b', text, re.IGNORECASE):
                    tests.append(f"Add {test_type} tests")
                    break
        
        # If "test" mentioned but no specific type, add generic test
        if "test" in text.lower() and not tests:
            tests.append("Add appropriate tests")
        
        return tests
    
    def _extract_acceptance_criteria(self, description: str) -> List[str]:
        """Extract acceptance criteria from description."""
        criteria = []
        
        if not description:
            return criteria
        
        lines = description.split('\n')
        in_criteria_section = False
        
        for line in lines:
            line = line.strip()
            
            # Look for section headers
            if any(header in line.lower() for header in [
                'acceptance criteria', 'requirements', 'must have',
                'should have', 'deliverables', 'success criteria'
            ]):
                in_criteria_section = True
                continue
            
            if in_criteria_section:
                # Stop at next section
                if line and line[0].isupper() and ':' in line and len(line.split()) < 10:
                    break
                
                # Extract criteria from bullet points or numbered lists
                if line.startswith(('-', '*', '•', '✓', '☐', '[]', '[ ]', '[x]')):
                    criteria.append(line[1:].strip())
                elif re.match(r'^\d+[\.\)]', line):
                    criteria.append(line[2:].strip())
                elif line and not line.startswith('#') and len(line) > 10:
                    # Assume it's a criterion if it's a substantial line
                    criteria.append(line)
        
        # If no structured criteria found, look for sentences that sound like requirements
        if not criteria:
            sentences = re.split(r'[.!?]+', description)
            requirement_indicators = ['must', 'should', 'will', 'needs to', 'requires', 'ensure']
            
            for sentence in sentences:
                sentence = sentence.strip()
                if any(indicator in sentence.lower() for indicator in requirement_indicators):
                    criteria.append(sentence)
        
        return criteria
    
    def _generate_implementation_steps(self, text: str) -> List[str]:
        """Generate implementation steps based on ticket type and content."""
        steps = []
        ticket_type = self._determine_type(text)
        
        # Generic steps for all tickets
        steps.append("1. Analyze requirements and understand scope")
        steps.append("2. Check for existing similar implementations")
        steps.append("3. Create feature branch")
        
        # Type-specific steps
        if ticket_type == "bug":
            steps.append("4. Reproduce the bug locally")
            steps.append("5. Identify root cause")
            steps.append("6. Implement fix")
            steps.append("7. Add test to prevent regression")
            steps.append("8. Test fix thoroughly")
        
        elif ticket_type == "feature":
            steps.append("4. Design solution architecture")
            steps.append("5. Implement core functionality")
            steps.append("6. Add UI/components if needed")
            steps.append("7. Write comprehensive tests")
            steps.append("8. Update documentation")
        
        elif ticket_type == "improvement":
            steps.append("4. Analyze current implementation")
            steps.append("5. Design improved solution")
            steps.append("6. Implement improvements")
            steps.append("7. Ensure backward compatibility")
            steps.append("8. Update tests")
        
        elif ticket_type == "security":
            steps.append("4. Research security best practices")
            steps.append("5. Implement security measures")
            steps.append("6. Add security tests")
            steps.append("7. Perform security review")
            steps.append("8. Update security documentation")
        
        # Common final steps
        steps.append("9. Run all existing tests")
        steps.append("10. Create pull request")
        steps.append("11. Request code review")
        steps.append("12. Merge after approval")
        
        return steps
    
    def _estimate_time(self, text: str) -> Dict[str, int]:
        """Estimate time required in hours."""
        effort = self._estimate_effort(text)
        complexity = self._estimate_complexity(text)
        
        # Base estimates in hours
        base_times = {
            "very small": {"low": 1, "medium": 2, "high": 4},
            "small": {"low": 4, "medium": 8, "high": 16},
            "medium": {"low": 8, "medium": 16, "high": 32},
            "large": {"low": 16, "medium": 32, "high": 64}
        }
        
        base_hours = base_times.get(effort, {}).get(complexity, 8)
        
        return {
            "minimum_hours": max(1, base_hours // 2),
            "estimated_hours": base_hours,
            "maximum_hours": base_hours * 2
        }
    
    def generate_summary(self, analysis: Dict) -> str:
        """Generate human-readable summary of analysis."""
        summary = []
        
        summary.append(f"Ticket: {analysis['ticket_name']}")
        summary.append(f"Type: {analysis['type'].title()}")
        summary.append(f"Priority: {analysis['priority'].title()}")
        summary.append(f"Effort: {analysis['estimated_effort'].title()}")
        summary.append(f"Complexity: {analysis['complexity'].title()}")
        
        time_est = analysis['estimated_time']
        summary.append(f"Time Estimate: {time_est['estimated_hours']}h (range: {time_est['minimum_hours']}-{time_est['maximum_hours']}h)")
        
        if analysis['files_affected']:
            summary.append(f"\nFiles Affected ({len(analysis['files_affected'])}):")
            for file in analysis['files_affected'][:5]:  # Show first 5
                summary.append(f"  - {file}")
            if len(analysis['files_affected']) > 5:
                summary.append(f"  ... and {len(analysis['files_affected']) - 5} more")
        
        if analysis['changes_needed']:
            summary.append(f"\nChanges Needed ({len(analysis['changes_needed'])}):")
            for change in analysis['changes_needed'][:5]:
                summary.append(f"  - {change['description']}")
        
        if analysis['tests_required']:
            summary.append(f"\nTests Required:")
            for test in analysis['tests_required']:
                summary.append(f"  - {test}")
        
        if analysis['acceptance_criteria']:
            summary.append(f"\nAcceptance Criteria ({len(analysis['acceptance_criteria'])}):")
            for i, criterion in enumerate(analysis['acceptance_criteria'][:3], 1):
                summary.append(f"  {i}. {criterion[:80]}{'...' if len(criterion) > 80 else ''}")
            if len(analysis['acceptance_criteria']) > 3:
                summary.append(f"  ... and {len(analysis['acceptance_criteria']) - 3} more")
        
        return '\n'.join(summary)

def main():
    """Command-line interface for Requirement Analyzer."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze ticket requirements")
    parser.add_argument("--ticket", type=str, help="Ticket JSON or 'name:description'")
    parser.add_argument("--file", type=str, help="JSON file containing ticket")
    parser.add_argument("--summary", action="store_true", help="Generate human-readable summary")
    
    args = parser.parse_args()
    
    analyzer = RequirementAnalyzer()
    
