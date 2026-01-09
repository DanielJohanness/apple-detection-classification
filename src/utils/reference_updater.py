"""
================================================================================
REFERENCE UPDATER - File Reference Scanner and Updater
================================================================================

This module provides functionality to scan and update file references throughout
the project after reorganization. It handles:
1. Python import statements
2. File path references in scripts
3. Documentation links and cross-references
4. Batch file path references

Author: Project Cleanup System
Date: December 2025
================================================================================
"""

import os
import re
import glob
from typing import List, Dict, Tuple, Set
from pathlib import Path


class ReferenceUpdater:
    """
    Scanner and updater for file references throughout the project
    """
    
    def __init__(self, project_root: str):
        """
        Initialize the reference updater
        
        Args:
            project_root: Path to the project root directory
        """
        self.project_root = Path(project_root).resolve()
        self.reference_map = {}  # Old path -> New path mapping
        self.scan_results = {}   # File -> List of references found
        
        # Define file patterns to scan
        self.python_patterns = ['**/*.py']
        self.batch_patterns = ['**/*.bat', '**/*.cmd']
        self.doc_patterns = ['**/*.md', '**/*.txt', '**/*.rst']
        
        # Common import patterns to look for
        self.import_patterns = [
            r'from\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)\s+import',
            r'import\s+([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)*)',
            r'sys\.path\.(?:insert|append)\([^,]*,\s*[\'"]([^\'"]*)[\'"]',
        ]
        
        # File path patterns (for scripts, documentation, etc.)
        self.path_patterns = [
            r'[\'"]([^\'\"]*(?:scripts|src|tests|docs|models|results)[^\'"]*)[\'"]',
            r'python\s+([^\s]+\.py)',
            r'cd\s+[\'"]?([^\'\"]*)[\'"]?',
            r'os\.path\.join\([^)]*[\'"]([^\'"]*)[\'"][^)]*\)',
        ]
    
    def add_reference_mapping(self, old_path: str, new_path: str):
        """
        Add a mapping from old path to new path
        
        Args:
            old_path: Original file/directory path (relative to project root)
            new_path: New file/directory path (relative to project root)
        """
        self.reference_map[old_path] = new_path
        print(f"Added mapping: {old_path} -> {new_path}")
    
    def scan_all_references(self) -> Dict[str, List[Dict]]:
        """
        Scan all files for references that need updating
        
        Returns:
            Dictionary mapping file paths to lists of found references
        """
        print("🔍 Scanning all files for references...")
        
        all_files = []
        
        # Collect all files to scan
        for pattern in self.python_patterns + self.batch_patterns + self.doc_patterns:
            files = list(self.project_root.glob(pattern))
            all_files.extend(files)
        
        # Remove duplicates and filter out certain directories
        exclude_dirs = {'.git', '__pycache__', '.kiro', 'node_modules', '.venv', 'venv'}
        unique_files = []
        for file_path in set(all_files):
            if file_path.is_file() and not any(part in exclude_dirs for part in file_path.parts):
                unique_files.append(file_path)
        
        print(f"Found {len(unique_files)} files to scan")
        
        # Scan each file
        for file_path in unique_files:
            try:
                references = self._scan_file_references(file_path)
                if references:
                    rel_path = str(file_path.relative_to(self.project_root))
                    self.scan_results[rel_path] = references
                    print(f"  {rel_path}: {len(references)} references found")
            except Exception as e:
                print(f"  Warning: Could not scan {file_path}: {e}")
        
        return self.scan_results
    
    def _scan_file_references(self, file_path: Path) -> List[Dict]:
        """
        Scan a single file for references
        
        Args:
            file_path: Path to the file to scan
            
        Returns:
            List of reference dictionaries with 'type', 'line', 'content', 'match'
        """
        references = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception:
            return references
        
        file_ext = file_path.suffix.lower()
        
        for line_num, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Skip empty lines and comments
            if not line_stripped or line_stripped.startswith('#'):
                continue
            
            # Scan for different types of references based on file type
            if file_ext == '.py':
                references.extend(self._scan_python_references(line, line_num))
            elif file_ext in ['.bat', '.cmd']:
                references.extend(self._scan_batch_references(line, line_num))
            elif file_ext in ['.md', '.txt', '.rst']:
                references.extend(self._scan_doc_references(line, line_num))
        
        return references
    
    def _scan_python_references(self, line: str, line_num: int) -> List[Dict]:
        """Scan Python file line for import and path references"""
        references = []
        
        # Check import patterns
        for pattern in self.import_patterns:
            matches = re.finditer(pattern, line)
            for match in matches:
                references.append({
                    'type': 'import',
                    'line': line_num,
                    'content': line.strip(),
                    'match': match.group(1),
                    'start': match.start(),
                    'end': match.end()
                })
        
        # Check path patterns
        for pattern in self.path_patterns:
            matches = re.finditer(pattern, line)
            for match in matches:
                references.append({
                    'type': 'path',
                    'line': line_num,
                    'content': line.strip(),
                    'match': match.group(1),
                    'start': match.start(),
                    'end': match.end()
                })
        
        return references
    
    def _scan_batch_references(self, line: str, line_num: int) -> List[Dict]:
        """Scan batch file line for path references"""
        references = []
        
        # Look for python script calls
        python_pattern = r'python\s+([^\s]+\.py)'
        matches = re.finditer(python_pattern, line, re.IGNORECASE)
        for match in matches:
            references.append({
                'type': 'python_call',
                'line': line_num,
                'content': line.strip(),
                'match': match.group(1),
                'start': match.start(),
                'end': match.end()
            })
        
        # Look for directory references
        dir_patterns = [
            r'cd\s+[/\\]?d?\s*[\'"]?([^\'\"]*)[\'"]?',
            r'[\'"]([^\'\"]*(?:scripts|src|tests|docs|models|results)[^\'"]*)[\'"]'
        ]
        
        for pattern in dir_patterns:
            matches = re.finditer(pattern, line, re.IGNORECASE)
            for match in matches:
                references.append({
                    'type': 'directory',
                    'line': line_num,
                    'content': line.strip(),
                    'match': match.group(1),
                    'start': match.start(),
                    'end': match.end()
                })
        
        return references
    
    def _scan_doc_references(self, line: str, line_num: int) -> List[Dict]:
        """Scan documentation file line for file/path references"""
        references = []
        
        # Look for file references in markdown
        patterns = [
            r'`([^`]*(?:scripts|src|tests|docs|models|results)[^`]*)`',
            r'\[([^\]]*)\]\(([^)]*)\)',  # Markdown links
            r'[\'"]([^\'\"]*(?:scripts|src|tests|docs|models|results)[^\'"]*)[\'"]'
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, line)
            for match in matches:
                # For markdown links, we want the URL part
                if len(match.groups()) > 1:
                    ref_match = match.group(2)
                else:
                    ref_match = match.group(1)
                
                references.append({
                    'type': 'doc_reference',
                    'line': line_num,
                    'content': line.strip(),
                    'match': ref_match,
                    'start': match.start(),
                    'end': match.end()
                })
        
        return references
    
    def update_references(self, dry_run: bool = True) -> Dict[str, int]:
        """
        Update all found references based on the reference mapping
        
        Args:
            dry_run: If True, only show what would be changed without making changes
            
        Returns:
            Dictionary with update statistics
        """
        stats = {
            'files_processed': 0,
            'references_updated': 0,
            'files_modified': 0
        }
        
        print(f"🔧 {'Simulating' if dry_run else 'Applying'} reference updates...")
        
        for file_path, references in self.scan_results.items():
            full_path = self.project_root / file_path
            
            if not full_path.exists():
                continue
            
            # Read file content
            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    lines = content.splitlines()
            except Exception as e:
                print(f"  Warning: Could not read {file_path}: {e}")
                continue
            
            modified = False
            updates_in_file = 0
            
            # Process references in reverse order to maintain line positions
            for ref in sorted(references, key=lambda x: (x['line'], x.get('start', 0)), reverse=True):
                old_ref = ref['match']
                new_ref = self._find_replacement(old_ref)
                
                if new_ref and new_ref != old_ref:
                    line_idx = ref['line'] - 1
                    if 0 <= line_idx < len(lines):
                        old_line = lines[line_idx]
                        new_line = old_line.replace(old_ref, new_ref)
                        
                        if new_line != old_line:
                            lines[line_idx] = new_line
                            modified = True
                            updates_in_file += 1
                            
                            print(f"  {file_path}:{ref['line']}: {old_ref} -> {new_ref}")
            
            # Write back if modified and not dry run
            if modified:
                stats['files_modified'] += 1
                stats['references_updated'] += updates_in_file
                
                if not dry_run:
                    try:
                        with open(full_path, 'w', encoding='utf-8') as f:
                            f.write('\n'.join(lines))
                        print(f"  ✅ Updated {file_path} ({updates_in_file} references)")
                    except Exception as e:
                        print(f"  ❌ Failed to update {file_path}: {e}")
                else:
                    print(f"  📝 Would update {file_path} ({updates_in_file} references)")
            
            stats['files_processed'] += 1
        
        return stats
    
    def _find_replacement(self, old_ref: str) -> str:
        """
        Find replacement for an old reference based on the mapping
        
        Args:
            old_ref: Original reference string
            
        Returns:
            New reference string, or original if no mapping found
        """
        # Direct mapping
        if old_ref in self.reference_map:
            return self.reference_map[old_ref]
        
        # Check for partial matches (e.g., scripts/demo_gui.py -> src/gui/demo_gui.py)
        for old_path, new_path in self.reference_map.items():
            if old_ref.endswith(old_path) or old_path in old_ref:
                return old_ref.replace(old_path, new_path)
        
        # Check for directory-based replacements
        if old_ref.startswith('src/') or old_ref.startswith('src/\'):
            # Map scripts/ to appropriate src/ subdirectory
            script_name = old_ref.replace('src/', '').replace('src/\', '')
            
            # Determine target directory based on file name
            if any(name in script_name for name in ['demo_gui', 'gui']):
                return f"src/gui/{script_name}"
            elif any(name in script_name for name in ['detector', 'classifier', 'pipeline']):
                return f"src/core/{script_name}"
            elif any(name in script_name for name in ['train', 'training']):
                return f"src/training/{script_name}"
            elif any(name in script_name for name in ['predict', 'split', 'util']):
                return f"src/utils/{script_name}"
            else:
                return f"src/{script_name}"
        
        return old_ref
    
    def generate_report(self) -> str:
        """
        Generate a report of all found references and their mappings
        
        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append("REFERENCE SCAN REPORT")
        report.append("=" * 80)
        report.append("")
        
        # Summary
        total_files = len(self.scan_results)
        total_refs = sum(len(refs) for refs in self.scan_results.values())
        report.append(f"Files scanned: {total_files}")
        report.append(f"References found: {total_refs}")
        report.append("")
        
        # Reference mappings
        report.append("REFERENCE MAPPINGS:")
        report.append("-" * 40)
        for old_path, new_path in self.reference_map.items():
            report.append(f"  {old_path} -> {new_path}")
        report.append("")
        
        # Detailed findings
        report.append("DETAILED FINDINGS:")
        report.append("-" * 40)
        
        for file_path, references in self.scan_results.items():
            if references:
                report.append(f"\n{file_path}:")
                for ref in references:
                    report.append(f"  Line {ref['line']:3d}: {ref['type']:12s} | {ref['match']}")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)


def setup_project_mappings(updater: ReferenceUpdater):
    """
    Set up the standard project reorganization mappings
    
    Args:
        updater: ReferenceUpdater instance to configure
    """
    # Directory mappings
    updater.add_reference_mapping("src/", "src/")
    
    # Specific file mappings based on reorganization
    file_mappings = {
        # GUI files
        "src/gui/demo_gui.py": "src/gui/demo_gui.py",
        
        # Core files
        "src/core/detector.py": "src/core/detector.py",
        "src/core/classifier.py": "src/core/classifier.py",
        "src/core/pipeline.py": "src/core/pipeline.py",
        
        # Training files
        "src/training/train_cnn.py": "src/training/train_cnn.py",
        "src/training/train_cnn.py": "src/training/train_cnn.py",  # Consolidated
        
        # Utility files
        "src/utils/predict.py": "src/utils/predict.py",
        "src/utils/predict_image.py": "src/utils/predict_image.py",
        "src/utils/split_dataset.py": "src/utils/split_dataset.py",
        
        # Test files (consolidated)
        "tests/test_core.py": "tests/test_core.py",
        "tests/test_core.py": "tests/test_core.py",
        "tests/test_gui.py": "tests/test_gui.py",
        "tests/test_integration.py": "tests/test_integration.py",
        "tests/test_integration.py": "tests/test_integration.py",
        "tests/test_integration.py": "tests/test_integration.py",
    }
    
    for old_path, new_path in file_mappings.items():
        updater.add_reference_mapping(old_path, new_path)


def main():
    """
    Main function for testing the reference updater
    """
    # Get project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = script_dir
    
    # Initialize updater
    updater = ReferenceUpdater(project_root)
    
    # Set up mappings
    setup_project_mappings(updater)
    
    # Scan for references
    print("Starting reference scan...")
    scan_results = updater.scan_all_references()
    
    # Generate report
    report = updater.generate_report()
    
    # Save report
    report_path = os.path.join(project_root, 'reference_scan_report.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n📄 Report saved to: {report_path}")
    
    # Show summary
    total_files = len(scan_results)
    total_refs = sum(len(refs) for refs in scan_results.values())
    print(f"\n📊 Summary:")
    print(f"   Files with references: {total_files}")
    print(f"   Total references found: {total_refs}")
    
    # Simulate updates
    print("\n🔍 Simulating reference updates...")
    stats = updater.update_references(dry_run=True)
    
    print(f"\n📈 Update simulation results:")
    print(f"   Files that would be modified: {stats['files_modified']}")
    print(f"   References that would be updated: {stats['references_updated']}")
    
    return updater


if __name__ == "__main__":
    main()