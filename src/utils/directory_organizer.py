#!/usr/bin/env python3
"""
Directory Organizer for Project Cleanup

This module provides utilities to reorganize the project structure according to
the cleanup specification. It creates the new src/ directory structure and
moves files to appropriate locations based on their functionality.
"""

import os
import shutil
import json
from typing import Dict, List, Tuple
from pathlib import Path


class DirectoryOrganizer:
    """
    Manages the reorganization of project files into a logical directory structure.
    
    Target structure:
    src/
    ├── core/          # Core modules (detector.py, classifier.py, pipeline.py)
    ├── gui/           # GUI application (demo_gui.py)
    ├── training/      # Training related (train_cnn.py, train_model.py, split_dataset.py)
    └── utils/         # Utilities (predict.py, predict_image.py, validation scripts)
    """
    
    def __init__(self, project_root: str = "."):
        """
        Initialize the DirectoryOrganizer.
        
        Args:
            project_root: Root directory of the project
        """
        self.project_root = Path(project_root).resolve()
        self.src_dir = self.project_root / "src"
        
        # Define the target directory structure
        self.target_structure = {
            "src": {
                "core": [],
                "gui": [],
                "training": [],
                "utils": []
            }
        }
        
        # Define file categorization based on functionality
        self.file_categories = {
            "core": [
                "detector.py",
                "classifier.py", 
                "pipeline.py"
            ],
            "gui": [
                "demo_gui.py"
            ],
            "training": [
                "train_cnn.py",
                "train_model.py",
                "split_dataset.py",
                "ganarator_image.py"  # Image generation utility for training
            ],
            "utils": [
                "predict.py",
                "predict_image.py",
                "final_validation.py",
                "verify_detector_tests.py",
                "verify_pipeline.py"
            ]
        }
        
        # Track operations for potential rollback
        self.operations_log = []
    
    def create_directory_structure(self) -> None:
        """Create the new src/ directory structure."""
        print("Creating new directory structure...")
        
        # Create main src directory
        self.src_dir.mkdir(exist_ok=True)
        self.operations_log.append(("create_dir", str(self.src_dir)))
        
        # Create subdirectories
        for subdir in ["core", "gui", "training", "utils"]:
            subdir_path = self.src_dir / subdir
            subdir_path.mkdir(exist_ok=True)
            self.operations_log.append(("create_dir", str(subdir_path)))
            print(f"  Created: {subdir_path}")
    
    def analyze_current_files(self) -> Dict[str, List[str]]:
        """
        Analyze current files in scripts/ directory and categorize them.
        
        Returns:
            Dictionary mapping categories to lists of files
        """
        scripts_dir = self.project_root / "scripts"
        current_files = {}
        
        if not scripts_dir.exists():
            print(f"Warning: {scripts_dir} does not exist")
            return current_files
        
        # Get all Python files in scripts directory
        python_files = [f.name for f in scripts_dir.glob("*.py")]
        
        # Categorize files
        for category, files in self.file_categories.items():
            current_files[category] = []
            for file_name in files:
                if file_name in python_files:
                    current_files[category].append(file_name)
        
        # Find uncategorized files
        categorized_files = set()
        for files in self.file_categories.values():
            categorized_files.update(files)
        
        uncategorized = [f for f in python_files if f not in categorized_files]
        if uncategorized:
            current_files["uncategorized"] = uncategorized
            print(f"Warning: Uncategorized files found: {uncategorized}")
        
        return current_files
    
    def move_files_to_structure(self, dry_run: bool = False) -> List[Tuple[str, str]]:
        """
        Move files from scripts/ to the new src/ structure.
        
        Args:
            dry_run: If True, only simulate the moves without actually moving files
            
        Returns:
            List of (source, destination) tuples for moved files
        """
        scripts_dir = self.project_root / "scripts"
        moves_performed = []
        
        if not scripts_dir.exists():
            print(f"Error: {scripts_dir} does not exist")
            return moves_performed
        
        current_files = self.analyze_current_files()
        
        print(f"{'Simulating' if dry_run else 'Performing'} file moves...")
        
        for category, files in current_files.items():
            if category == "uncategorized":
                # Move uncategorized files to utils by default
                target_dir = self.src_dir / "utils"
                print(f"  Moving uncategorized files to utils/")
            else:
                target_dir = self.src_dir / category
            
            for file_name in files:
                source_path = scripts_dir / file_name
                dest_path = target_dir / file_name
                
                if source_path.exists():
                    print(f"    {source_path} -> {dest_path}")
                    moves_performed.append((str(source_path), str(dest_path)))
                    
                    if not dry_run:
                        shutil.move(str(source_path), str(dest_path))
                        self.operations_log.append(("move_file", str(source_path), str(dest_path)))
                else:
                    print(f"    Warning: {source_path} not found")
        
        return moves_performed
    
    def validate_organization(self) -> Dict[str, bool]:
        """
        Validate that the directory organization follows logical structure.
        
        Returns:
            Dictionary with validation results
        """
        validation_results = {
            "src_exists": False,
            "subdirs_exist": False,
            "core_files_present": False,
            "gui_files_present": False,
            "training_files_present": False,
            "utils_files_present": False,
            "no_empty_dirs": True
        }
        
        # Check if src directory exists
        validation_results["src_exists"] = self.src_dir.exists()
        
        if not validation_results["src_exists"]:
            return validation_results
        
        # Check if all subdirectories exist
        required_subdirs = ["core", "gui", "training", "utils"]
        subdirs_exist = all((self.src_dir / subdir).exists() for subdir in required_subdirs)
        validation_results["subdirs_exist"] = subdirs_exist
        
        # Check if files are in correct locations
        for category in ["core", "gui", "training", "utils"]:
            category_dir = self.src_dir / category
            if category_dir.exists():
                files_in_category = list(category_dir.glob("*.py"))
                validation_results[f"{category}_files_present"] = len(files_in_category) > 0
                
                # Check if directory is empty (which might indicate a problem)
                if len(files_in_category) == 0:
                    validation_results["no_empty_dirs"] = False
        
        return validation_results
    
    def create_init_files(self) -> None:
        """Create __init__.py files to make directories proper Python packages."""
        print("Creating __init__.py files...")
        
        # Create __init__.py in src/
        init_content = '"""Project source code package."""\n'
        src_init = self.src_dir / "__init__.py"
        src_init.write_text(init_content)
        self.operations_log.append(("create_file", str(src_init)))
        
        # Create __init__.py in each subdirectory
        subdirs = ["core", "gui", "training", "utils"]
        subdir_descriptions = {
            "core": "Core functionality modules (detector, classifier, pipeline)",
            "gui": "Graphical user interface components",
            "training": "Model training and dataset preparation utilities",
            "utils": "Utility functions and helper scripts"
        }
        
        for subdir in subdirs:
            subdir_path = self.src_dir / subdir
            if subdir_path.exists():
                init_file = subdir_path / "__init__.py"
                init_content = f'"""{subdir_descriptions[subdir]}."""\n'
                init_file.write_text(init_content)
                self.operations_log.append(("create_file", str(init_file)))
                print(f"  Created: {init_file}")
    
    def save_operations_log(self, log_file: str = "directory_operations.json") -> None:
        """Save the operations log for potential rollback."""
        log_path = self.project_root / log_file
        with open(log_path, 'w') as f:
            json.dump(self.operations_log, f, indent=2)
        print(f"Operations log saved to: {log_path}")
    
    def execute_reorganization(self, dry_run: bool = False) -> bool:
        """
        Execute the complete directory reorganization.
        
        Args:
            dry_run: If True, simulate the reorganization without making changes
            
        Returns:
            True if successful, False otherwise
        """
        try:
            print(f"Starting directory reorganization ({'dry run' if dry_run else 'live run'})...")
            
            # Step 1: Create directory structure
            if not dry_run:
                self.create_directory_structure()
            else:
                print("Would create directory structure:")
                print(f"  {self.src_dir}/")
                for subdir in ["core", "gui", "training", "utils"]:
                    print(f"    {subdir}/")
            
            # Step 2: Analyze and move files
            moves = self.move_files_to_structure(dry_run=dry_run)
            print(f"{'Would move' if dry_run else 'Moved'} {len(moves)} files")
            
            # Step 3: Create __init__.py files
            if not dry_run:
                self.create_init_files()
            else:
                print("Would create __init__.py files in all directories")
            
            # Step 4: Validate organization
            if not dry_run:
                validation = self.validate_organization()
                print("\nValidation results:")
                for check, result in validation.items():
                    status = "✓" if result else "✗"
                    print(f"  {status} {check}: {result}")
                
                # Save operations log
                self.save_operations_log()
                
                return all(validation.values())
            else:
                print("\nDry run completed successfully")
                return True
                
        except Exception as e:
            print(f"Error during reorganization: {e}")
            return False


def main():
    """Main function to execute directory reorganization."""
    organizer = DirectoryOrganizer()
    
    print("=== Project Directory Reorganization ===")
    print("\nAnalyzing current structure...")
    current_files = organizer.analyze_current_files()
    
    print("\nCurrent file categorization:")
    for category, files in current_files.items():
        print(f"  {category}: {files}")
    
    print("\n" + "="*50)
    print("Executing reorganization...")
    
    # Execute the reorganization
    success = organizer.execute_reorganization(dry_run=False)
    
    if success:
        print("\n✓ Directory reorganization completed successfully!")
    else:
        print("\n✗ Directory reorganization failed!")
    
    return success


if __name__ == "__main__":
    main()