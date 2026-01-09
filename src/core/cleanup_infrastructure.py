"""
Project Cleanup Infrastructure
Provides backup, safety mechanisms, and file analysis utilities for safe project cleanup operations.
"""

import os
import shutil
import json
import hashlib
import datetime
from typing import List, Dict, Set, Optional, Tuple
from pathlib import Path
import ast
import re


class BackupManager:
    """Manages backup creation and rollback functionality for safe cleanup operations."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.backup_dir = self.project_root / ".cleanup_backups"
        self.backup_metadata_file = self.backup_dir / "backup_metadata.json"
        self.backup_metadata = self._load_backup_metadata()
    
    def _load_backup_metadata(self) -> Dict:
        """Load existing backup metadata or create new structure."""
        if self.backup_metadata_file.exists():
            with open(self.backup_metadata_file, 'r') as f:
                return json.load(f)
        return {"backups": [], "current_backup_id": None}
    
    def _save_backup_metadata(self):
        """Save backup metadata to file."""
        self.backup_dir.mkdir(exist_ok=True)
        with open(self.backup_metadata_file, 'w') as f:
            json.dump(self.backup_metadata, f, indent=2, default=str)
    
    def create_backup(self, description: str = "Pre-cleanup backup") -> str:
        """
        Create a complete backup of the project before cleanup operations.
        
        Args:
            description: Description of what this backup is for
            
        Returns:
            backup_id: Unique identifier for this backup
        """
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_id = f"backup_{timestamp}"
        backup_path = self.backup_dir / backup_id
        
        print(f"Creating backup: {backup_id}")
        
        # Create backup directory
        backup_path.mkdir(parents=True, exist_ok=True)
        
        # Copy all files except the backup directory itself
        for item in self.project_root.iterdir():
            if item.name == ".cleanup_backups":
                continue
                
            dest_path = backup_path / item.name
            if item.is_dir():
                shutil.copytree(item, dest_path, ignore=shutil.ignore_patterns('__pycache__'))
            else:
                shutil.copy2(item, dest_path)
        
        # Record backup metadata
        backup_info = {
            "id": backup_id,
            "timestamp": timestamp,
            "description": description,
            "path": str(backup_path),
            "files_count": sum(1 for _ in backup_path.rglob('*') if _.is_file())
        }
        
        self.backup_metadata["backups"].append(backup_info)
        self.backup_metadata["current_backup_id"] = backup_id
        self._save_backup_metadata()
        
        print(f"Backup created successfully: {backup_info['files_count']} files backed up")
        return backup_id
    
    def rollback_to_backup(self, backup_id: str) -> bool:
        """
        Rollback project to a specific backup state.
        
        Args:
            backup_id: ID of the backup to restore
            
        Returns:
            bool: True if rollback successful, False otherwise
        """
        backup_info = None
        for backup in self.backup_metadata["backups"]:
            if backup["id"] == backup_id:
                backup_info = backup
                break
        
        if not backup_info:
            print(f"Backup {backup_id} not found")
            return False
        
        backup_path = Path(backup_info["path"])
        if not backup_path.exists():
            print(f"Backup directory {backup_path} not found")
            return False
        
        print(f"Rolling back to backup: {backup_id}")
        
        # Remove current files (except backup directory)
        for item in self.project_root.iterdir():
            if item.name == ".cleanup_backups":
                continue
            
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
        
        # Restore from backup
        for item in backup_path.iterdir():
            dest_path = self.project_root / item.name
            if item.is_dir():
                shutil.copytree(item, dest_path)
            else:
                shutil.copy2(item, dest_path)
        
        print(f"Rollback completed successfully")
        return True
    
    def list_backups(self) -> List[Dict]:
        """List all available backups."""
        return self.backup_metadata["backups"]
    
    def cleanup_old_backups(self, keep_count: int = 5):
        """Remove old backups, keeping only the most recent ones."""
        backups = sorted(self.backup_metadata["backups"], 
                        key=lambda x: x["timestamp"], reverse=True)
        
        if len(backups) <= keep_count:
            return
        
        backups_to_remove = backups[keep_count:]
        for backup in backups_to_remove:
            backup_path = Path(backup["path"])
            if backup_path.exists():
                shutil.rmtree(backup_path)
            self.backup_metadata["backups"].remove(backup)
        
        self._save_backup_metadata()
        print(f"Cleaned up {len(backups_to_remove)} old backups")


class DependencyAnalyzer:
    """Analyzes file dependencies to prevent breaking references during cleanup."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.dependencies = {}
        self.reverse_dependencies = {}
    
    def analyze_python_dependencies(self) -> Dict[str, Set[str]]:
        """
        Analyze Python import dependencies in the project.
        
        Returns:
            Dict mapping file paths to sets of files they depend on
        """
        dependencies = {}
        
        for py_file in self.project_root.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue
                
            deps = set()
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse AST to find imports
                try:
                    tree = ast.parse(content)
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                deps.add(alias.name)
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                deps.add(node.module)
                except SyntaxError:
                    # If AST parsing fails, use regex fallback
                    import_pattern = r'(?:from\s+(\S+)\s+import|import\s+(\S+))'
                    matches = re.findall(import_pattern, content)
                    for match in matches:
                        module = match[0] or match[1]
                        if module:
                            deps.add(module.split('.')[0])
                
            except Exception as e:
                print(f"Warning: Could not analyze {py_file}: {e}")
            
            rel_path = str(py_file.relative_to(self.project_root))
            dependencies[rel_path] = deps
        
        self.dependencies = dependencies
        return dependencies
    
    def analyze_file_references(self) -> Dict[str, Set[str]]:
        """
        Analyze file path references in various file types.
        
        Returns:
            Dict mapping files to sets of files they reference
        """
        references = {}
        
        # Patterns to look for file references
        file_patterns = [
            r'["\']([^"\']*\.(?:py|md|txt|bat|h5|png|jpg|jpeg))["\']',  # Quoted file paths
            r'(?:open|read|load|import)\s*\(\s*["\']([^"\']+)["\']',     # Function calls with file paths
            r'(?:src|href|action)=["\']([^"\']+)["\']',                  # HTML attributes
        ]
        
        for file_path in self.project_root.rglob("*"):
            if file_path.is_file() and not any(skip in str(file_path) for skip in ['__pycache__', '.git', '.cleanup_backups']):
                refs = set()
                
                try:
                    # Only analyze text files
                    if file_path.suffix in ['.py', '.md', '.txt', '.bat', '.html', '.js', '.css']:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        for pattern in file_patterns:
                            matches = re.findall(pattern, content, re.IGNORECASE)
                            for match in matches:
                                # Convert to relative path if it exists
                                ref_path = Path(match)
                                if not ref_path.is_absolute():
                                    full_ref_path = file_path.parent / ref_path
                                    if full_ref_path.exists():
                                        refs.add(str(full_ref_path.relative_to(self.project_root)))
                                    else:
                                        # Check if it's a relative path from project root
                                        root_ref_path = self.project_root / ref_path
                                        if root_ref_path.exists():
                                            refs.add(str(root_ref_path.relative_to(self.project_root)))
                
                except Exception as e:
                    print(f"Warning: Could not analyze references in {file_path}: {e}")
                
                if refs:
                    rel_path = str(file_path.relative_to(self.project_root))
                    references[rel_path] = refs
        
        return references
    
    def build_reverse_dependencies(self, dependencies: Dict[str, Set[str]]) -> Dict[str, Set[str]]:
        """
        Build reverse dependency mapping (which files depend on each file).
        
        Args:
            dependencies: Forward dependency mapping
            
        Returns:
            Dict mapping files to sets of files that depend on them
        """
        reverse_deps = {}
        
        for file_path, deps in dependencies.items():
            for dep in deps:
                if dep not in reverse_deps:
                    reverse_deps[dep] = set()
                reverse_deps[dep].add(file_path)
        
        self.reverse_dependencies = reverse_deps
        return reverse_deps
    
    def get_files_depending_on(self, file_path: str) -> Set[str]:
        """
        Get all files that depend on the given file.
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            Set of file paths that depend on the given file
        """
        if not self.reverse_dependencies:
            # Build reverse dependencies if not already done
            all_deps = {}
            all_deps.update(self.analyze_python_dependencies())
            all_deps.update(self.analyze_file_references())
            self.build_reverse_dependencies(all_deps)
        
        return self.reverse_dependencies.get(file_path, set())
    
    def is_safe_to_remove(self, file_path: str) -> Tuple[bool, List[str]]:
        """
        Check if it's safe to remove a file (no other files depend on it).
        
        Args:
            file_path: Path to the file to check
            
        Returns:
            Tuple of (is_safe, list_of_dependent_files)
        """
        dependents = self.get_files_depending_on(file_path)
        return len(dependents) == 0, list(dependents)


class SafetyValidator:
    """Validates cleanup operations for safety before execution."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.dependency_analyzer = DependencyAnalyzer(project_root)
        
    def validate_file_removal(self, file_paths: List[str]) -> Dict[str, Dict]:
        """
        Validate that removing files won't break dependencies.
        
        Args:
            file_paths: List of file paths to validate for removal
            
        Returns:
            Dict with validation results for each file
        """
        results = {}
        
        for file_path in file_paths:
            is_safe, dependents = self.dependency_analyzer.is_safe_to_remove(file_path)
            
            results[file_path] = {
                "safe_to_remove": is_safe,
                "dependent_files": dependents,
                "exists": (self.project_root / file_path).exists()
            }
        
        return results
    
    def validate_file_move(self, old_path: str, new_path: str) -> Dict:
        """
        Validate that moving a file won't break dependencies.
        
        Args:
            old_path: Current file path
            new_path: Target file path
            
        Returns:
            Dict with validation results
        """
        dependents = self.dependency_analyzer.get_files_depending_on(old_path)
        
        return {
            "safe_to_move": True,  # Moving is generally safer than removal
            "dependent_files": list(dependents),
            "requires_reference_updates": len(dependents) > 0,
            "old_exists": (self.project_root / old_path).exists(),
            "new_path_available": not (self.project_root / new_path).exists()
        }


# Convenience function for creating backups
def create_project_backup(description: str = "Pre-cleanup backup") -> str:
    """Create a backup of the current project state."""
    backup_manager = BackupManager()
    return backup_manager.create_backup(description)


# Convenience function for safety validation
def validate_cleanup_safety(files_to_remove: List[str] = None, 
                          files_to_move: List[Tuple[str, str]] = None) -> Dict:
    """Validate the safety of planned cleanup operations."""
    validator = SafetyValidator()
    results = {"removal_validation": {}, "move_validation": {}}
    
    if files_to_remove:
        results["removal_validation"] = validator.validate_file_removal(files_to_remove)
    
    if files_to_move:
        for old_path, new_path in files_to_move:
            results["move_validation"][f"{old_path} -> {new_path}"] = validator.validate_file_move(old_path, new_path)
    
    return results