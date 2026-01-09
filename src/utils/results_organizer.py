#!/usr/bin/env python3
"""
Results File Organizer for Project Cleanup

This module organizes result files into logical subdirectories and removes
outdated or redundant result files.
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Tuple
import json


class ResultsOrganizer:
    """
    Organizes result files into a logical directory structure.
    
    Target structure:
    results/
    ├── models/           # Trained models (.h5 files)
    ├── plots/            # Training plots and visualizations
    ├── samples/          # Sample outputs and test images
    ├── reports/          # Implementation summaries and reports
    └── archived/         # Outdated files (for review before deletion)
    """
    
    def __init__(self, project_root: str = "."):
        """Initialize the ResultsOrganizer."""
        self.project_root = Path(project_root).resolve()
        self.results_dir = self.project_root / "results"
        self.models_dir = self.project_root / "models"
        
        # Define target subdirectories
        self.target_subdirs = {
            "models": "Trained model files (.h5, .pkl, etc.)",
            "plots": "Training plots, accuracy curves, and visualizations", 
            "samples": "Sample outputs, test images, and predictions",
            "reports": "Implementation summaries and documentation",
            "archived": "Outdated files for review before deletion"
        }
        
        # Define file categorization rules
        self.file_categories = {
            "models": {
                "extensions": [".h5", ".pkl", ".joblib", ".model"],
                "patterns": ["model", "weights", "checkpoint"]
            },
            "plots": {
                "extensions": [".png", ".jpg", ".jpeg", ".svg", ".pdf"],
                "patterns": ["plot", "chart", "graph", "training", "accuracy", "loss"]
            },
            "samples": {
                "extensions": [".jpg", ".jpeg", ".png"],
                "patterns": ["test_", "sample_", "prediction_", "output_", "pipeline_"]
            },
            "reports": {
                "extensions": [".md", ".txt", ".pdf", ".doc", ".docx"],
                "patterns": ["summary", "report", "implementation", "analysis"]
            }
        }
        
        # Files to archive (outdated or redundant)
        self.files_to_archive = [
            "classifier_implementation_summary.md",  # Redundant with consolidated
            "detector_implementation_summary.md",   # Redundant with consolidated  
            "pipeline_implementation_summary.md"    # Redundant with consolidated
        ]
        
        # Operations log
        self.operations_log = []
    
    def create_results_structure(self) -> None:
        """Create the target results directory structure."""
        print("Creating results directory structure...")
        
        # Ensure results directory exists
        self.results_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        for subdir, description in self.target_subdirs.items():
            subdir_path = self.results_dir / subdir
            subdir_path.mkdir(exist_ok=True)
            self.operations_log.append(("create_dir", str(subdir_path)))
            print(f"  Created: {subdir}/ - {description}")
    
    def categorize_file(self, file_path: Path) -> str:
        """
        Categorize a file based on its extension and name patterns.
        
        Args:
            file_path: Path to the file to categorize
            
        Returns:
            Category name or 'unknown' if no match
        """
        file_name = file_path.name.lower()
        file_ext = file_path.suffix.lower()
        
        # Check if file should be archived
        if file_path.name in self.files_to_archive:
            return "archived"
        
        # Check each category
        for category, rules in self.file_categories.items():
            # Check extension match
            if file_ext in rules["extensions"]:
                # For plots, be more specific about image files
                if category == "plots":
                    if any(pattern in file_name for pattern in rules["patterns"]):
                        return category
                # For samples, check if it's a test/sample image
                elif category == "samples":
                    if any(pattern in file_name for pattern in rules["patterns"]):
                        return category
                # For other categories, extension match is sufficient
                else:
                    return category
            
            # Check pattern match
            if any(pattern in file_name for pattern in rules["patterns"]):
                return category
        
        return "unknown"
    
    def analyze_current_files(self) -> Dict[str, List[Path]]:
        """Analyze current files in results/ and models/ directories."""
        file_analysis = {category: [] for category in self.target_subdirs.keys()}
        file_analysis["unknown"] = []
        
        # Analyze files in results/
        if self.results_dir.exists():
            print(f"Analyzing files in {self.results_dir}...")
            for item in self.results_dir.iterdir():
                if item.is_file():
                    category = self.categorize_file(item)
                    file_analysis[category].append(item)
                    print(f"  {item.name} -> {category}")
                elif item.is_dir() and item.name not in self.target_subdirs:
                    # Handle existing subdirectories
                    print(f"  Found existing directory: {item.name}")
                    for subfile in item.rglob("*"):
                        if subfile.is_file():
                            category = self.categorize_file(subfile)
                            file_analysis[category].append(subfile)
                            print(f"    {subfile.relative_to(self.results_dir)} -> {category}")
        
        # Analyze model files
        if self.models_dir.exists():
            print(f"Analyzing files in {self.models_dir}...")
            for item in self.models_dir.iterdir():
                if item.is_file():
                    category = self.categorize_file(item)
                    if category == "unknown":
                        category = "models"  # Default for files in models/
                    file_analysis[category].append(item)
                    print(f"  {item.name} -> {category}")
        
        return file_analysis
    
    def move_files_to_structure(self, file_analysis: Dict[str, List[Path]], dry_run: bool = False) -> List[Tuple[str, str]]:
        """
        Move files to the organized structure.
        
        Args:
            file_analysis: Dictionary of categorized files
            dry_run: If True, only simulate the moves
            
        Returns:
            List of (source, destination) tuples
        """
        moves_performed = []
        
        print(f"{'Simulating' if dry_run else 'Performing'} file organization...")
        
        for category, files in file_analysis.items():
            if not files:
                continue
                
            if category == "unknown":
                print(f"  Warning: {len(files)} uncategorized files found")
                for file_path in files:
                    print(f"    Uncategorized: {file_path}")
                continue
            
            target_dir = self.results_dir / category
            print(f"\n  Moving {len(files)} files to {category}/:")
            
            for file_path in files:
                # Determine destination path
                if file_path.parent == target_dir:
                    print(f"    {file_path.name} (already in correct location)")
                    continue
                
                dest_path = target_dir / file_path.name
                
                # Handle name conflicts
                counter = 1
                original_dest = dest_path
                while dest_path.exists():
                    stem = original_dest.stem
                    suffix = original_dest.suffix
                    dest_path = target_dir / f"{stem}_{counter}{suffix}"
                    counter += 1
                
                print(f"    {file_path.relative_to(self.project_root)} -> {dest_path.relative_to(self.project_root)}")
                moves_performed.append((str(file_path), str(dest_path)))
                
                if not dry_run:
                    shutil.move(str(file_path), str(dest_path))
                    self.operations_log.append(("move_file", str(file_path), str(dest_path)))
        
        return moves_performed
    
    def clean_empty_directories(self, dry_run: bool = False) -> List[str]:
        """Remove empty directories after file moves."""
        removed_dirs = []
        
        # Check for empty directories in results/
        if self.results_dir.exists():
            for item in self.results_dir.iterdir():
                if item.is_dir() and item.name not in self.target_subdirs:
                    try:
                        # Check if directory is empty
                        if not any(item.iterdir()):
                            print(f"  {'Would remove' if dry_run else 'Removing'} empty directory: {item}")
                            removed_dirs.append(str(item))
                            if not dry_run:
                                item.rmdir()
                                self.operations_log.append(("remove_dir", str(item)))
                    except OSError:
                        print(f"    Directory not empty: {item}")
        
        return removed_dirs
    
    def create_results_readme(self) -> None:
        """Create a README file explaining the results directory structure."""
        readme_content = """# Results Directory

This directory contains organized outputs from the apple classification project.

## Directory Structure

### models/
Contains trained model files:
- `.h5` files: Keras/TensorFlow models
- `.pkl` files: Scikit-learn models
- Other model formats

### plots/
Contains training visualizations:
- Training/validation accuracy curves
- Loss curves
- Performance plots
- Other visualizations

### samples/
Contains sample outputs and test images:
- Test predictions
- Sample classifications
- Pipeline outputs
- Processed images

### reports/
Contains implementation summaries and documentation:
- Implementation summaries
- Analysis reports
- Performance evaluations
- Technical documentation

### archived/
Contains outdated files for review:
- Redundant summaries
- Old reports
- Files marked for potential deletion

## Usage

- **models/**: Use these files to load trained models for prediction
- **plots/**: Reference these for understanding model performance
- **samples/**: Examples of model outputs and test cases
- **reports/**: Technical documentation and analysis
- **archived/**: Review before deleting, may contain useful historical information

## Maintenance

- Regularly review archived/ directory and remove truly obsolete files
- Keep only the most recent and relevant files in each category
- Update this README when adding new types of results
"""
        
        readme_path = self.results_dir / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        self.operations_log.append(("create_file", str(readme_path)))
        print(f"Created: {readme_path}")
    
    def validate_results_organization(self) -> Dict[str, bool]:
        """Validate the results organization."""
        validation_results = {
            "results_dir_exists": self.results_dir.exists(),
            "all_subdirs_exist": True,
            "readme_exists": (self.results_dir / "README.md").exists(),
            "no_files_in_root": True
        }
        
        # Check if all target subdirectories exist
        for subdir in self.target_subdirs.keys():
            subdir_path = self.results_dir / subdir
            if not subdir_path.exists():
                validation_results["all_subdirs_exist"] = False
                print(f"Missing subdirectory: {subdir_path}")
        
        # Check if there are still files in results root (should be organized)
        if self.results_dir.exists():
            root_files = [f for f in self.results_dir.iterdir() 
                         if f.is_file() and f.name != "README.md"]
            if root_files:
                validation_results["no_files_in_root"] = False
                print(f"Files still in results root: {[f.name for f in root_files]}")
        
        return validation_results
    
    def execute_results_organization(self, dry_run: bool = False) -> bool:
        """Execute the complete results organization process."""
        try:
            print("=== Results File Organization ===")
            
            # Step 1: Create directory structure
            if not dry_run:
                self.create_results_structure()
            else:
                print("Would create results directory structure")
            
            # Step 2: Analyze current files
            print("\nAnalyzing current files...")
            file_analysis = self.analyze_current_files()
            
            # Step 3: Move files to organized structure
            print(f"\n{'Simulating' if dry_run else 'Executing'} file organization...")
            moves = self.move_files_to_structure(file_analysis, dry_run=dry_run)
            print(f"{'Would move' if dry_run else 'Moved'} {len(moves)} files")
            
            # Step 4: Clean empty directories
            print(f"\n{'Checking for' if dry_run else 'Removing'} empty directories...")
            removed_dirs = self.clean_empty_directories(dry_run=dry_run)
            if removed_dirs:
                print(f"{'Would remove' if dry_run else 'Removed'} {len(removed_dirs)} empty directories")
            
            # Step 5: Create README
            if not dry_run:
                print("\nCreating results README...")
                self.create_results_readme()
            else:
                print("Would create results README")
            
            # Step 6: Validate organization
            if not dry_run:
                print("\nValidating results organization...")
                validation = self.validate_results_organization()
                
                print("\nValidation results:")
                for check, result in validation.items():
                    status = "✓" if result else "✗"
                    print(f"  {status} {check}: {result}")
                
                return all(validation.values())
            else:
                print("\nDry run completed successfully")
                return True
                
        except Exception as e:
            print(f"Error during results organization: {e}")
            return False


def main():
    """Main function to execute results organization."""
    organizer = ResultsOrganizer()
    
    success = organizer.execute_results_organization(dry_run=False)
    
    if success:
        print("\n✓ Results organization completed successfully!")
    else:
        print("\n✗ Results organization failed!")
    
    return success


if __name__ == "__main__":
    main()