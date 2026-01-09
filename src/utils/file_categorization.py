#!/usr/bin/env python3
"""
File Categorization Analysis for Project Cleanup
Analyzes and categorizes all project files for cleanup planning.
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class FileInfo:
    """Information about a file for categorization."""
    path: str
    size_bytes: int
    category: str
    purpose: str
    importance: str  # essential, consolidatable, removable
    merge_group: str = None
    notes: str = ""

class FileAnalyzer:
    """Analyzes project files and categorizes them for cleanup."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root)
        self.files_analyzed = []
        
    def analyze_all_files(self) -> Dict[str, List[FileInfo]]:
        """Analyze all files in the project and categorize them."""
        print("[ANALYZING] Starting comprehensive file analysis...")
        
        categories = {
            "documentation": [],
            "scripts": [],
            "batch_files": [],
            "models": [],
            "results": [],
            "dataset": [],
            "config": [],
            "temp_cache": [],
            "other": []
        }
        
        # Analyze documentation files
        print("\n[DOCS] Analyzing documentation files...")
        doc_files = self._analyze_documentation_files()
        categories["documentation"].extend(doc_files)
        
        # Analyze script files
        print("\n[PYTHON] Analyzing Python script files...")
        script_files = self._analyze_script_files()
        categories["scripts"].extend(script_files)
        
        # Analyze batch files
        print("\n[BATCH] Analyzing batch files...")
        batch_files = self._analyze_batch_files()
        categories["batch_files"].extend(batch_files)
        
        # Analyze other file types
        print("\n[FILES] Analyzing other files...")
        other_files = self._analyze_other_files()
        for category, files in other_files.items():
            categories[category].extend(files)
            
        return categories
    
    def _analyze_documentation_files(self) -> List[FileInfo]:
        """Analyze all markdown documentation files."""
        doc_files = []
        
        # Find all .md files
        md_files = list(self.project_root.rglob("*.md"))
        
        for md_file in md_files:
            if self._should_skip_file(md_file):
                continue
                
            size = md_file.stat().st_size
            rel_path = str(md_file.relative_to(self.project_root))
            
            # Categorize based on file name and location
            importance, purpose, merge_group, notes = self._categorize_documentation(md_file)
            
            doc_files.append(FileInfo(
                path=rel_path,
                size_bytes=size,
                category="documentation",
                purpose=purpose,
                importance=importance,
                merge_group=merge_group,
                notes=notes
            ))
            
        return doc_files
    
    def _analyze_script_files(self) -> List[FileInfo]:
        """Analyze all Python script files."""
        script_files = []
        
        # Find all .py files
        py_files = list(self.project_root.rglob("*.py"))
        
        for py_file in py_files:
            if self._should_skip_file(py_file):
                continue
                
            size = py_file.stat().st_size
            rel_path = str(py_file.relative_to(self.project_root))
            
            # Categorize based on file name and content
            importance, purpose, merge_group, notes = self._categorize_script(py_file)
            
            script_files.append(FileInfo(
                path=rel_path,
                size_bytes=size,
                category="scripts",
                purpose=purpose,
                importance=importance,
                merge_group=merge_group,
                notes=notes
            ))
            
        return script_files
    
    def _analyze_batch_files(self) -> List[FileInfo]:
        """Analyze all batch files."""
        batch_files = []
        
        # Find all .bat files
        bat_files = list(self.project_root.rglob("*.bat"))
        
        for bat_file in bat_files:
            if self._should_skip_file(bat_file):
                continue
                
            size = bat_file.stat().st_size
            rel_path = str(bat_file.relative_to(self.project_root))
            
            # Categorize batch files
            importance, purpose, merge_group, notes = self._categorize_batch_file(bat_file)
            
            batch_files.append(FileInfo(
                path=rel_path,
                size_bytes=size,
                category="batch_files",
                purpose=purpose,
                importance=importance,
                merge_group=merge_group,
                notes=notes
            ))
            
        return batch_files
    
    def _analyze_other_files(self) -> Dict[str, List[FileInfo]]:
        """Analyze other file types (models, results, etc.)."""
        categories = {
            "models": [],
            "results": [],
            "dataset": [],
            "config": [],
            "temp_cache": [],
            "other": []
        }
        
        # Define patterns for different file types
        patterns = {
            "models": ["*.h5", "*.pkl", "*.joblib", "*.model"],
            "results": ["results/**/*"],
            "dataset": ["dataset/**/*", "dataset_split/**/*"],
            "config": ["*.txt", "*.json", "*.yaml", "*.yml", "*.cfg"],
            "temp_cache": ["__pycache__/**/*", "*.pyc", "*.pyo", ".DS_Store", "Thumbs.db"]
        }
        
        for category, pattern_list in patterns.items():
            for pattern in pattern_list:
                files = list(self.project_root.glob(pattern))
                for file_path in files:
                    if file_path.is_file() and not self._should_skip_file(file_path):
                        size = file_path.stat().st_size
                        rel_path = str(file_path.relative_to(self.project_root))
                        
                        importance, purpose, notes = self._categorize_other_file(file_path, category)
                        
                        categories[category].append(FileInfo(
                            path=rel_path,
                            size_bytes=size,
                            category=category,
                            purpose=purpose,
                            importance=importance,
                            notes=notes
                        ))
        
        return categories
    
    def _categorize_documentation(self, file_path: Path) -> Tuple[str, str, str, str]:
        """Categorize a documentation file."""
        name = file_path.name.lower()
        parent = file_path.parent.name.lower()
        
        # Essential documentation
        if name == "readme.md":
            return "essential", "Main project documentation", None, "Primary entry point"
        
        # Spec files are essential
        if "spec" in str(file_path).lower():
            return "essential", "Project specification", None, "Development planning"
            
        # Current comprehensive documentation
        if name in ["project_completion_summary.md", "quick_reference.md"]:
            return "essential", "Project summary/reference", None, "Current comprehensive docs"
            
        # Documentation in docs/ folder
        if parent == "docs":
            if name == "jurnal_ringkas.md":
                return "essential", "Academic journal draft", None, "UAS deliverable"
            elif name == "presentasi.md":
                return "essential", "Presentation guide", None, "UAS deliverable"
            elif name == "cara_menjalankan.md":
                return "consolidatable", "Usage instructions", "usage_guides", "Can merge with README"
            else:
                return "consolidatable", "Documentation", "docs_misc", "Review for consolidation"
        
        # Result summaries
        if "summary" in name and "results" in str(file_path):
            return "consolidatable", "Implementation summary", "result_summaries", "Can consolidate into single report"
            
        # BAT file documentation
        if "bat" in name:
            return "consolidatable", "Batch file documentation", "bat_docs", "Can merge with main docs"
            
        # Default for other markdown files
        return "removable", "Miscellaneous documentation", None, "Review for removal or consolidation"
    
    def _categorize_script(self, file_path: Path) -> Tuple[str, str, str, str]:
        """Categorize a Python script file."""
        name = file_path.name.lower()
        parent = file_path.parent.name.lower()
        
        # Core application scripts
        core_scripts = ["demo_gui.py", "detector.py", "classifier.py", "pipeline.py"]
        if name in core_scripts:
            return "essential", "Core application module", None, "Main functionality"
            
        # Training scripts
        if "train" in name:
            if name == "train_cnn.py":
                return "essential", "CNN training script", None, "Primary training script"
            else:
                return "consolidatable", "Training script", "training_scripts", "Multiple training scripts exist"
        
        # Test scripts
        if name.startswith("test_") or "test" in name:
            return "consolidatable", "Test script", "test_scripts", "Can consolidate into unified test suite"
            
        # Utility scripts
        utility_scripts = ["split_dataset.py", "predict.py", "predict_image.py"]
        if name in utility_scripts:
            return "essential", "Utility script", None, "Supporting functionality"
            
        # Verification scripts
        if "verify" in name or "validation" in name:
            return "consolidatable", "Verification script", "verification_scripts", "Can consolidate verification logic"
            
        # Analysis and cleanup scripts
        if name in ["file_categorization.py", "cleanup_infrastructure.py", "demo_cleanup_analysis.py"]:
            return "essential", "Analysis/cleanup script", None, "Project maintenance"
            
        # Cache files
        if parent == "__pycache__":
            return "removable", "Python cache", None, "Generated files, can be removed"
            
        # Default
        return "consolidatable", "Script file", "misc_scripts", "Review for consolidation"
    
    def _categorize_batch_file(self, file_path: Path) -> Tuple[str, str, str, str]:
        """Categorize a batch file."""
        name = file_path.name.lower()
        
        # Essential entry points
        if name == "start_here.bat":
            return "essential", "Main entry point", None, "Primary user interface"
            
        # Core functionality
        essential_bats = ["setup.bat", "run_demo.bat"]
        if name in essential_bats:
            return "essential", "Core batch script", None, "Essential functionality"
            
        # Testing and training
        if name in ["run_tests.bat", "run_training.bat"]:
            return "consolidatable", "Utility batch script", "utility_bats", "Can consolidate into main menu"
            
        # Default
        return "consolidatable", "Batch script", "misc_bats", "Review for consolidation"
    
    def _categorize_other_file(self, file_path: Path, category: str) -> Tuple[str, str, str]:
        """Categorize other file types."""
        name = file_path.name.lower()
        
        if category == "models":
            if "freshapple_model.h5" in name:
                return "essential", "Trained CNN model", "Primary model file"
            return "consolidatable", "Model file", "Review if needed"
            
        elif category == "results":
            if name.endswith(('.png', '.jpg', '.jpeg')):
                return "consolidatable", "Result visualization", "Can organize by type"
            elif name.endswith('.md'):
                return "consolidatable", "Result documentation", "Can consolidate summaries"
            return "consolidatable", "Result file", "Review and organize"
            
        elif category == "dataset":
            return "essential", "Dataset file", "Core data for training/testing"
            
        elif category == "config":
            if name == "requirements.txt":
                return "essential", "Dependencies", "Required for setup"
            return "consolidatable", "Configuration", "Review necessity"
            
        elif category == "temp_cache":
            return "removable", "Temporary/cache file", "Generated files, safe to remove"
            
        return "consolidatable", "Other file", "Review classification"
    
    def _should_skip_file(self, file_path: Path) -> bool:
        """Check if file should be skipped in analysis."""
        # Skip hidden files and directories
        if any(part.startswith('.') for part in file_path.parts):
            return True
            
        # Skip very large files (> 100MB) - likely datasets
        try:
            if file_path.stat().st_size > 100 * 1024 * 1024:
                return True
        except (OSError, FileNotFoundError):
            return True
            
        return False
    
    def generate_cleanup_plan(self, categories: Dict[str, List[FileInfo]]) -> Dict:
        """Generate a comprehensive cleanup plan."""
        plan = {
            "analysis_date": datetime.now().isoformat(),
            "summary": {
                "total_files": 0,
                "essential_files": 0,
                "consolidatable_files": 0,
                "removable_files": 0,
                "total_size_mb": 0
            },
            "actions": {
                "keep": [],
                "consolidate": [],
                "remove": []
            },
            "merge_groups": {},
            "recommendations": []
        }
        
        # Analyze all files
        for category, files in categories.items():
            for file_info in files:
                plan["summary"]["total_files"] += 1
                plan["summary"]["total_size_mb"] += file_info.size_bytes / (1024 * 1024)
                
                if file_info.importance == "essential":
                    plan["summary"]["essential_files"] += 1
                    plan["actions"]["keep"].append(file_info.path)
                elif file_info.importance == "consolidatable":
                    plan["summary"]["consolidatable_files"] += 1
                    plan["actions"]["consolidate"].append({
                        "file": file_info.path,
                        "merge_group": file_info.merge_group,
                        "notes": file_info.notes
                    })
                    
                    # Group by merge group
                    if file_info.merge_group:
                        if file_info.merge_group not in plan["merge_groups"]:
                            plan["merge_groups"][file_info.merge_group] = []
                        plan["merge_groups"][file_info.merge_group].append(file_info.path)
                        
                elif file_info.importance == "removable":
                    plan["summary"]["removable_files"] += 1
                    plan["actions"]["remove"].append({
                        "file": file_info.path,
                        "reason": file_info.notes
                    })
        
        # Generate recommendations
        plan["recommendations"] = self._generate_recommendations(plan)
        
        return plan
    
    def _generate_recommendations(self, plan: Dict) -> List[str]:
        """Generate cleanup recommendations based on analysis."""
        recommendations = []
        
        # Documentation recommendations
        if "usage_guides" in plan["merge_groups"]:
            recommendations.append(
                "Merge usage documentation (CARA_MENJALANKAN.md, BAT_FILES_README.txt) into README.md"
            )
            
        if "result_summaries" in plan["merge_groups"]:
            recommendations.append(
                "Consolidate implementation summaries into single comprehensive report"
            )
        
        # Script recommendations
        if "test_scripts" in plan["merge_groups"]:
            recommendations.append(
                "Consolidate test scripts into unified test suite in tests/ directory"
            )
            
        if "training_scripts" in plan["merge_groups"]:
            recommendations.append(
                "Keep only train_cnn.py, remove duplicate training scripts"
            )
        
        # Batch file recommendations
        if "utility_bats" in plan["merge_groups"]:
            recommendations.append(
                "Consider consolidating utility batch files into START_HERE.bat menu"
            )
        
        # General recommendations
        recommendations.extend([
            "Create src/ directory structure for better organization",
            "Move test scripts to dedicated tests/ directory", 
            "Organize results/ directory with subdirectories (models/, plots/, summaries/)",
            "Remove __pycache__ directories and add to .gitignore",
            "Update README.md to be comprehensive single entry point"
        ])
        
        return recommendations
    
    def save_analysis(self, categories: Dict[str, List[FileInfo]], output_file: str = "cleanup_analysis.json"):
        """Save analysis results to JSON file."""
        # Convert FileInfo objects to dictionaries
        serializable_categories = {}
        for category, files in categories.items():
            serializable_categories[category] = [asdict(file_info) for file_info in files]
        
        # Generate cleanup plan
        cleanup_plan = self.generate_cleanup_plan(categories)
        
        # Combine everything
        output = {
            "file_categories": serializable_categories,
            "cleanup_plan": cleanup_plan
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
            
        print(f"\n💾 Analysis saved to {output_file}")
        return output_file

def main():
    """Main function to run file analysis."""
    print("🧹 Project Cleanup - File Categorization Analysis")
    print("=" * 50)
    
    analyzer = FileAnalyzer()
    categories = analyzer.analyze_all_files()
    
    # Print summary
    print("\n📊 ANALYSIS SUMMARY")
    print("-" * 30)
    
    total_files = 0
    for category, files in categories.items():
        count = len(files)
        total_files += count
        if count > 0:
            print(f"{category.replace('_', ' ').title()}: {count} files")
    
    print(f"\nTotal files analyzed: {total_files}")
    
    # Save detailed analysis
    output_file = analyzer.save_analysis(categories)
    
    # Generate and display cleanup plan
    cleanup_plan = analyzer.generate_cleanup_plan(categories)
    
    print(f"\n🎯 CLEANUP RECOMMENDATIONS")
    print("-" * 30)
    for i, rec in enumerate(cleanup_plan["recommendations"], 1):
        print(f"{i}. {rec}")
    
    print(f"\n📈 CLEANUP IMPACT")
    print("-" * 20)
    summary = cleanup_plan["summary"]
    print(f"Essential files to keep: {summary['essential_files']}")
    print(f"Files to consolidate: {summary['consolidatable_files']}")
    print(f"Files to remove: {summary['removable_files']}")
    print(f"Total size: {summary['total_size_mb']:.1f} MB")
    
    print(f"\n✅ Analysis complete! Check {output_file} for detailed results.")

if __name__ == "__main__":
    main()