#!/usr/bin/env python3
"""
Intelligent Merge Conflict Resolver

This script provides intelligent conflict resolution during git merges,
preserving functionality while resolving conflicts.
"""

import os
import sys
import re
import subprocess
from pathlib import Path
from typing import List, Tuple, Dict, Optional

class MergeConflictResolver:
    """Intelligent resolver for git merge conflicts."""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).absolute()
        self.conflicts = []
        
    def detect_conflicts(self) -> List[str]:
        """Detect files with merge conflicts."""
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only", "--diff-filter=U"],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            self.conflicts = result.stdout.strip().split('\n')
            return [c for c in self.conflicts if c]
        except subprocess.CalledProcessError as e:
            print(f"Error detecting conflicts: {e}")
            return []
    
    def analyze_conflict(self, filepath: str) -> Dict:
        """Analyze a single conflict file."""
        full_path = self.repo_path / filepath
        
        if not full_path.exists():
            return {"error": f"File not found: {filepath}"}
        
        with open(full_path, 'r') as f:
            content = f.read()
        
        # Find all conflict markers
        conflicts = self.extract_conflicts(content)
        
        analysis = {
            "file": filepath,
            "total_conflicts": len(conflicts),
            "conflicts": [],
            "recommended_strategy": None
        }
        
        for i, conflict in enumerate(conflicts):
            conflict_analysis = self.analyze_single_conflict(conflict)
            analysis["conflicts"].append({
                "index": i,
                "ours": conflict["ours"],
                "theirs": conflict["theirs"],
                "analysis": conflict_analysis,
                "recommended_resolution": self.recommend_resolution(conflict, conflict_analysis)
            })
        
        # Determine overall strategy
        analysis["recommended_strategy"] = self.determine_overall_strategy(analysis["conflicts"])
        
        return analysis
    
    def extract_conflicts(self, content: str) -> List[Dict]:
        """Extract conflict sections from file content."""
        conflicts = []
        lines = content.split('\n')
        
        i = 0
        while i < len(lines):
            if lines[i].startswith('<<<<<<<'):
                conflict_start = i
                ours_start = i + 1
                
                # Find separator
                while i < len(lines) and not lines[i].startswith('======='):
                    i += 1
                if i >= len(lines):
                    break
                separator = i
                theirs_start = i + 1
                
                # Find end
                while i < len(lines) and not lines[i].startswith('>>>>>>>'):
                    i += 1
                if i >= len(lines):
                    break
                conflict_end = i
                
                ours_lines = lines[ours_start:separator]
                theirs_lines = lines[theirs_start:conflict_end]
                
                conflicts.append({
                    "ours": '\n'.join(ours_lines),
                    "theirs": '\n'.join(theirs_lines),
                    "start": conflict_start,
                    "end": conflict_end
                })
            
            i += 1
        
        return conflicts
    
    def analyze_single_conflict(self, conflict: Dict) -> Dict:
        """Analyze a single conflict to understand its nature."""
        ours = conflict["ours"]
        theirs = conflict["theirs"]
        
        analysis = {
            "type": "unknown",
            "is_complementary": False,
            "is_superseding": False,
            "is_conflicting": True,
            "similarity_score": self.calculate_similarity(ours, theirs)
        }
        
        # Check if they're complementary (additive changes)
        if self.are_complementary(ours, theirs):
            analysis["type"] = "complementary"
            analysis["is_complementary"] = True
            analysis["is_conflicting"] = False
        
        # Check if one supersedes the other
        elif self.is_superseding(theirs, ours):
            analysis["type"] = "superseding"
            analysis["is_superseding"] = True
            analysis["superseding_version"] = "theirs"
        
        elif self.is_superseding(ours, theirs):
            analysis["type"] = "superseding"
            analysis["is_superseding"] = True
            analysis["superseding_version"] = "ours"
        
        # Check for simple additions/removals
        elif self.is_addition_only(ours, theirs):
            analysis["type"] = "addition"
        
        elif self.is_removal_only(ours, theirs):
            analysis["type"] = "removal"
        
        return analysis
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text blocks (0-1)."""
        if not text1 and not text2:
            return 1.0
        if not text1 or not text2:
            return 0.0
        
        # Simple line-based similarity
        lines1 = set(text1.strip().split('\n'))
        lines2 = set(text2.strip().split('\n'))
        
        if not lines1 and not lines2:
            return 1.0
        
        intersection = lines1.intersection(lines2)
        union = lines1.union(lines2)
        
        return len(intersection) / len(union) if union else 0
    
    def are_complementary(self, ours: str, theirs: str) -> bool:
        """Check if changes are complementary (can be merged)."""
        # Example: Adding different functions, different imports, etc.
        ours_lines = ours.strip().split('\n')
        theirs_lines = theirs.strip().split('\n')
        
        # If they don't modify the same lines/areas
        if not ours_lines or not theirs_lines:
            return True
        
        # Check for imports (usually complementary)
        if all(l.strip().startswith(('import ', 'from ', '#', '//')) for l in ours_lines + theirs_lines):
            return True
        
        # Check for function/method definitions (different names = complementary)
        our_funcs = self.extract_function_names(ours)
        their_funcs = self.extract_function_names(theirs)
        
        if our_funcs and their_funcs and not set(our_funcs).intersection(set(their_funcs)):
            return True
        
        return False
    
    def is_superseding(self, new_version: str, old_version: str) -> bool:
        """Check if new_version supersedes old_version."""
        # Simple check: if new version contains all meaningful content of old version
        if not old_version:
            return True
        
        # Check if new version is clearly an update/improvement
        update_indicators = [
            'fix', 'bug', 'error', 'improve', 'better', 'optimize',
            'update', 'upgrade', 'enhance', 'refactor', 'rewrite'
        ]
        
        new_lower = new_version.lower()
        old_lower = old_version.lower()
        
        # If new version mentions fixes/improvements
        if any(indicator in new_lower for indicator in update_indicators):
            return True
        
        # If new version is significantly longer (likely more complete)
        if len(new_version) > len(old_version) * 1.5:
            return True
        
        return False
    
    def is_addition_only(self, ours: str, theirs: str) -> bool:
        """Check if conflict is just addition vs no change."""
        return bool(ours.strip()) and not theirs.strip()
    
    def is_removal_only(self, ours: str, theirs: str) -> bool:
        """Check if conflict is just removal vs no change."""
        return not ours.strip() and bool(theirs.strip())
    
    def extract_function_names(self, code: str) -> List[str]:
        """Extract function/method names from code."""
        # Simple regex for common patterns
        patterns = [
            r'def\s+(\w+)\s*\(',
            r'function\s+(\w+)\s*\(',
            r'const\s+(\w+)\s*=\s*\([^)]*\)\s*=>',
            r'let\s+(\w+)\s*=\s*\([^)]*\)\s*=>',
            r'var\s+(\w+)\s*=\s*\([^)]*\)\s*=>',
            r'class\s+(\w+)',
        ]
        
        names = []
        for pattern in patterns:
            matches = re.findall(pattern, code)
            names.extend(matches)
        
        return names
    
    def recommend_resolution(self, conflict: Dict, analysis: Dict) -> str:
        """Recommend resolution based on analysis."""
        ours = conflict["ours"]
        theirs = conflict["theirs"]
        
        if analysis["is_complementary"]:
            # Merge both
            return f"{ours}\n{theirs}"
        
        elif analysis["type"] == "superseding":
            # Use the superseding version
            if analysis.get("superseding_version") == "theirs":
                return theirs
            else:
                return ours
        
        elif analysis["type"] == "addition":
            return ours  # Keep the addition
        
        elif analysis["type"] == "removal":
            return theirs  # Keep the removal (or empty)
        
        else:
            # Default: try intelligent merge
            return self.intelligent_merge(ours, theirs)
    
    def intelligent_merge(self, ours: str, theirs: str) -> str:
        """Attempt intelligent merging of two code blocks."""
        ours_lines = ours.split('\n')
        theirs_lines = theirs.split('\n')
        
        # Simple strategy: keep unique lines from both
        merged_lines = []
        seen_lines = set()
        
        for line in ours_lines + theirs_lines:
            line_stripped = line.strip()
            if line_stripped and line_stripped not in seen_lines:
                merged_lines.append(line)
                seen_lines.add(line_stripped)
        
        return '\n'.join(merged_lines)
    
    def determine_overall_strategy(self, conflicts: List[Dict]) -> str:
        """Determine overall merge strategy based on all conflicts."""
        types = [c["analysis"]["type"] for c in conflicts]
        
        if all(t == "complementary" for t in types):
            return "merge_all"
        elif any(t == "superseding" for t in types):
            return "use_newer"
        elif len(conflicts) <= 3:
            return "manual_review"
        else:
            return "intelligent_merge"
    
    def resolve_conflicts(self, strategy: str = "auto") -> bool:
        """Resolve all conflicts using specified strategy."""
        if not self.conflicts:
            print("No conflicts detected.")
            return True
        
        print(f"Resolving {len(self.conflicts)} conflict(s)...")
        
        for filepath in self.conflicts:
            if not filepath:
                continue
            
            print(f"\n=== Resolving: {filepath} ===")
            
            analysis = self.analyze_conflict(filepath)
            
            if "error" in analysis:
                print(f"  Error: {analysis['error']}")
                continue
            
            # Read file
            full_path = self.repo_path / filepath
            with open(full_path, 'r') as f:
                content = f.read()
            
            # Apply resolutions
            new_content = content
            for i, conflict_info in enumerate(analysis["conflicts"]):
                conflict_start = None
                conflict_end = None
                
                # Find this conflict in the file
                lines = new_content.split('\n')
                for idx, line in enumerate(lines):
                    if line.startswith('<<<<<<<'):
                        # This is a conflict start
                        # We need to find the matching >>>>>
                        end_idx = idx
                        while end_idx < len(lines) and not lines[end_idx].startswith('>>>>>>>'):
                            end_idx += 1
                        
                        if end_idx < len(lines):
                            # Replace this conflict
                            resolution = conflict_info["recommended_resolution"]
                            lines = lines[:idx] + [resolution] + lines[end_idx+1:]
                            new_content = '\n'.join(lines)
                            break
            
            # Write resolved file
            with open(full_path, 'w') as f:
                f.write(new_content)
            
            print(f"  Resolved {analysis['total_conflicts']} conflict(s)")
            print(f"  Strategy: {analysis['recommended_strategy']}")
        
        print("\n=== Resolution Complete ===")
        print("Run 'git add .' to stage resolved files")
        print("Then 'git commit' to complete the merge")
        
        return True

def main():
    """Main function for command-line usage."""
    if len(sys.argv) > 1:
        repo_path = sys.argv[1]
    else:
        repo_path = "."
    
    resolver = MergeConflictResolver(repo_path)
    
    # Detect conflicts
    conflicts = resolver.detect_conflicts()
    
    if not conflicts:
        print("No merge conflicts detected.")
        return 0
    
    print(f"Detected {len(conflicts)} file(s) with conflicts:")
    for cf in conflicts:
        print(f"  - {cf}")
    
    # Analyze first conflict as example
    if conflicts:
        print("\n=== Analysis of first conflict ===")
        analysis = resolver.analyze_conflict(conflicts[0])
        
        if "error" not in analysis:
            print(f"File: {analysis['file']}")
            print(f"Total conflicts: {analysis['total_conflicts']}")
            print(f"Recommended strategy: {analysis['recommended_strategy']}")
            
            for i, conflict in enumerate(analysis['conflicts']):
                print(f"\nConflict #{i+1}:")
                print(f"  Type: {conflict['analysis']['type']}")
                print(f"  Similarity: {conflict['analysis']['similarity_score']:.2f}")
                print(f"  Resolution: {conflict['recommended_resolution'][:100]}...")
    
    # Ask if user wants to resolve
    print("\nDo you want to attempt automatic resolution? (y/n): ", end="")
    response = input().strip().lower()
    
    if response == 'y':
        resolver.resolve_conflicts()
        return 0
    else:
        print("Manual resolution required.")
        return 1

if __name__ == "__main__":
    sys.exit(main())