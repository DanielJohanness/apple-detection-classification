#!/usr/bin/env python3
"""
Content Preservation Validator
Validates that important content is preserved during file consolidation and merging operations.
"""

import os
import re
import ast
import hashlib
from pathlib import Path
from typing import List, Dict, Set, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ContentValidationResult:
    """Results of content validation."""
    file_path: str
    content_preserved: bool
    missing_sections: List[str]
    missing_functions: List[str]
    missing_imports: List[str]
    word_count_original: int
    word_count_merged: int
    preservation_percentage: float
    validation_notes: List[str]


class ContentPreservationValidator:
    """Validates content preservation during consolidation operations."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.validation_results = []
        
    def validate_documentation_merge(self, source_files: List[str], 
                                   merged_file: str, 
                                   min_preservation_threshold: float = 0.8) -> ContentValidationResult:
        """
        Validate that documentation content was preserved during merging.
        
        Args:
            source_files: List of original documentation file paths
            merged_file: Path to merged documentation file
            min_preservation_threshold: Minimum content preservation ratio (0.0-1.0)
            
        Returns:
            ContentValidationResult with validation details
        """
        print(f"📋 Validating documentation merge: {merged_file}")
        
        result = ContentValidationResult(
            file_path=merged_file,
            content_preserved=True,
            missing_sections=[],
            missing_functions=[],
            missing_imports=[],
            word_count_original=0,
            word_count_merged=0,
            preservation_percentage=0.0,
            validation_notes=[]
        )
        
        try:
            # Read merged file
            merged_path = self.project_root / merged_file
            if not merged_path.exists():
                result.content_preserved = False
                result.validation_notes.append("Merged file does not exist")
                return result
            
            with open(merged_path, 'r', encoding='utf-8') as f:
                merged_content = f.read()
            
            result.word_count_merged = len(merged_content.split())
            
            # Analyze each source file
            all_headers = []
            all_links = []
            all_code_blocks = []
            total_source_words = 0
            
            for source_file in source_files:
                source_path = self.project_root / source_file
                if not source_path.exists():
                    result.validation_notes.append(f"Source file not found: {source_file}")
                    continue
                
                with open(source_path, 'r', encoding='utf-8') as f:
                    source_content = f.read()
                
                # Count words
                source_words = len(source_content.split())
                total_source_words += source_words
                
                # Extract headers
                headers = re.findall(r'^(#{1,6})\s+(.+)$', source_content, re.MULTILINE)
                for level, header_text in headers:
                    all_headers.append((header_text.strip(), source_file))
                
                # Extract links
                links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', source_content)
                all_links.extend([(text, url, source_file) for text, url in links])
                
                # Extract code blocks
                code_blocks = re.findall(r'```[\w]*\n(.*?)\n```', source_content, re.DOTALL)
                all_code_blocks.extend([(block, source_file) for block in code_blocks])
            
            result.word_count_original = total_source_words
            
            # Calculate preservation percentage
            if total_source_words > 0:
                # Allow for some overhead due to headers, TOC, etc.
                result.preservation_percentage = min(1.0, result.word_count_merged / total_source_words)
            
            # Check header preservation
            for header_text, source_file in all_headers:
                # Skip very generic headers
                if header_text.lower() in ['table of contents', 'toc', 'contents']:
                    continue
                
                # Check if header content appears in merged file (case-insensitive)
                if header_text.lower() not in merged_content.lower():
                    result.missing_sections.append(f"{source_file}: {header_text}")
            
            # Check link preservation (important links)
            important_links = [(text, url, source) for text, url, source in all_links 
                             if not url.startswith(('http://', 'https://', '#'))]
            
            for link_text, link_url, source_file in important_links:
                if link_text not in merged_content:
                    result.validation_notes.append(f"Link missing: {link_text} -> {link_url} (from {source_file})")
            
            # Check code block preservation
            for code_block, source_file in all_code_blocks:
                # Check if substantial parts of code blocks are preserved
                code_lines = [line.strip() for line in code_block.split('\n') if line.strip()]
                if len(code_lines) > 2:  # Only check substantial code blocks
                    preserved_lines = sum(1 for line in code_lines if line in merged_content)
                    if preserved_lines < len(code_lines) * 0.7:  # 70% of code lines should be preserved
                        result.validation_notes.append(f"Code block partially missing from {source_file}")
            
            # Overall validation
            if result.preservation_percentage < min_preservation_threshold:
                result.content_preserved = False
                result.validation_notes.append(f"Content preservation below threshold: {result.preservation_percentage:.2%}")
            
            if result.missing_sections:
                result.content_preserved = False
            
            # Add success note if everything is good
            if result.content_preserved:
                result.validation_notes.append("All content successfully preserved")
            
        except Exception as e:
            result.content_preserved = False
            result.validation_notes.append(f"Validation error: {e}")
        
        return result
    
    def validate_script_merge(self, source_files: List[str], 
                            merged_file: str) -> ContentValidationResult:
        """
        Validate that script functionality was preserved during merging.
        
        Args:
            source_files: List of original script file paths
            merged_file: Path to merged script file
            
        Returns:
            ContentValidationResult with validation details
        """
        print(f"🐍 Validating script merge: {merged_file}")
        
        result = ContentValidationResult(
            file_path=merged_file,
            content_preserved=True,
            missing_sections=[],
            missing_functions=[],
            missing_imports=[],
            word_count_original=0,
            word_count_merged=0,
            preservation_percentage=0.0,
            validation_notes=[]
        )
        
        try:
            # Read merged file
            merged_path = self.project_root / merged_file
            if not merged_path.exists():
                result.content_preserved = False
                result.validation_notes.append("Merged file does not exist")
                return result
            
            with open(merged_path, 'r', encoding='utf-8') as f:
                merged_content = f.read()
            
            # Check syntax validity
            try:
                ast.parse(merged_content)
                result.validation_notes.append("Syntax validation passed")
            except SyntaxError as e:
                result.content_preserved = False
                result.validation_notes.append(f"Syntax error in merged file: {e}")
                return result
            
            # Collect all functions and imports from source files
            all_functions = set()
            all_imports = set()
            all_classes = set()
            total_source_lines = 0
            
            for source_file in source_files:
                source_path = self.project_root / source_file
                if not source_path.exists():
                    result.validation_notes.append(f"Source file not found: {source_file}")
                    continue
                
                with open(source_path, 'r', encoding='utf-8') as f:
                    source_content = f.read()
                
                total_source_lines += len(source_content.split('\n'))
                
                try:
                    tree = ast.parse(source_content)
                    
                    # Extract functions, classes, and imports
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            all_functions.add(node.name)
                        elif isinstance(node, ast.ClassDef):
                            all_classes.add(node.name)
                        elif isinstance(node, ast.Import):
                            for alias in node.names:
                                all_imports.add(alias.name)
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                for alias in node.names:
                                    all_imports.add(f"{node.module}.{alias.name}")
                
                except SyntaxError:
                    # Fallback to regex for problematic files
                    result.validation_notes.append(f"Could not parse {source_file}, using fallback analysis")
                    
                    # Extract functions with regex
                    func_matches = re.findall(r'^def\s+(\w+)\s*\(', source_content, re.MULTILINE)
                    all_functions.update(func_matches)
                    
                    # Extract classes with regex
                    class_matches = re.findall(r'^class\s+(\w+)\s*[:\(]', source_content, re.MULTILINE)
                    all_classes.update(class_matches)
                    
                    # Extract imports with regex
                    import_matches = re.findall(r'^(?:import\s+(\w+)|from\s+(\w+)\s+import)', 
                                              source_content, re.MULTILINE)
                    for match in import_matches:
                        if match[0]:
                            all_imports.add(match[0])
                        if match[1]:
                            all_imports.add(match[1])
            
            # Check function preservation
            for func_name in all_functions:
                if func_name == 'main':
                    # Main functions might be renamed
                    main_pattern = r'def\s+(?:main|main_\w+)\s*\('
                    if not re.search(main_pattern, merged_content):
                        result.missing_functions.append(func_name)
                else:
                    if f"def {func_name}(" not in merged_content:
                        result.missing_functions.append(func_name)
            
            # Check class preservation
            for class_name in all_classes:
                if f"class {class_name}" not in merged_content:
                    result.missing_sections.append(f"Class: {class_name}")
            
            # Check critical imports
            critical_imports = ['os', 'sys', 'pathlib', 'json', 'ast', 're']
            for imp in all_imports:
                if any(critical in imp for critical in critical_imports):
                    # Check if import is present in some form
                    import_base = imp.split('.')[0]
                    if import_base not in merged_content:
                        result.missing_imports.append(imp)
            
            # Calculate preservation metrics
            merged_lines = len(merged_content.split('\n'))
            result.word_count_original = total_source_lines
            result.word_count_merged = merged_lines
            
            if total_source_lines > 0:
                result.preservation_percentage = min(1.0, merged_lines / total_source_lines)
            
            # Overall validation
            if result.missing_functions or result.missing_imports:
                result.content_preserved = False
            
            if result.content_preserved:
                result.validation_notes.append("All functionality successfully preserved")
            
        except Exception as e:
            result.content_preserved = False
            result.validation_notes.append(f"Validation error: {e}")
        
        return result
    
    def validate_all_consolidations(self) -> Dict[str, ContentValidationResult]:
        """
        Validate all consolidation operations in the project.
        
        Returns:
            Dict mapping operation names to validation results
        """
        print("🔍 Validating all consolidation operations...")
        
        validations = {}
        
        # Check documentation consolidations
        if (self.project_root / "README_CONSOLIDATED.md").exists():
            usage_validation = self.validate_documentation_merge(
                ["docs/CARA_MENJALANKAN.md", "BAT_FILES_README.txt", "QUICK_REFERENCE.md"],
                "README_CONSOLIDATED.md"
            )
            validations['usage_documentation'] = usage_validation
        
        if (self.project_root / "results" / "IMPLEMENTATION_SUMMARY_CONSOLIDATED.md").exists():
            summary_validation = self.validate_documentation_merge(
                ["results/classifier_implementation_summary.md",
                 "results/detector_implementation_summary.md",
                 "results/pipeline_implementation_summary.md"],
                "results/IMPLEMENTATION_SUMMARY_CONSOLIDATED.md"
            )
            validations['result_summaries'] = summary_validation
        
        # Check script consolidations
        if (self.project_root / "tests" / "test_consolidated.py").exists():
            # Find all test scripts
            test_scripts = []
            for pattern in ["src/test_*.py", "test_*.py"]:
                test_scripts.extend([str(p.relative_to(self.project_root)) 
                                   for p in self.project_root.glob(pattern)])
            
            if test_scripts:
                test_validation = self.validate_script_merge(
                    test_scripts,
                    "tests/test_consolidated.py"
                )
                validations['test_scripts'] = test_validation
        
        if (self.project_root / "src" / "utils" / "verification_utils.py").exists():
            verify_scripts = []
            for pattern in ["src/verify_*.py", "src/*validation*.py"]:
                verify_scripts.extend([str(p.relative_to(self.project_root)) 
                                     for p in self.project_root.glob(pattern)])
            
            if verify_scripts:
                verify_validation = self.validate_script_merge(
                    verify_scripts,
                    "src/utils/verification_utils.py"
                )
                validations['verification_scripts'] = verify_validation
        
        return validations
    
    def generate_validation_report(self, validations: Dict[str, ContentValidationResult]) -> str:
        """
        Generate a comprehensive validation report.
        
        Args:
            validations: Dict of validation results
            
        Returns:
            Formatted validation report
        """
        report_lines = [
            "# Content Preservation Validation Report",
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## Summary",
            ""
        ]
        
        total_validations = len(validations)
        successful_validations = sum(1 for v in validations.values() if v.content_preserved)
        
        report_lines.extend([
            f"- Total consolidations validated: {total_validations}",
            f"- Successful validations: {successful_validations}",
            f"- Failed validations: {total_validations - successful_validations}",
            f"- Success rate: {successful_validations/total_validations*100:.1f}%" if total_validations > 0 else "- Success rate: N/A",
            ""
        ])
        
        # Detailed results
        report_lines.append("## Detailed Results")
        report_lines.append("")
        
        for operation_name, validation in validations.items():
            status = "✅ PASSED" if validation.content_preserved else "❌ FAILED"
            report_lines.extend([
                f"### {operation_name.replace('_', ' ').title()} - {status}",
                "",
                f"- **File**: {validation.file_path}",
                f"- **Content Preserved**: {validation.content_preserved}",
                f"- **Preservation Percentage**: {validation.preservation_percentage:.1%}",
                f"- **Original Word Count**: {validation.word_count_original:,}",
                f"- **Merged Word Count**: {validation.word_count_merged:,}",
                ""
            ])
            
            if validation.missing_sections:
                report_lines.append("**Missing Sections:**")
                for section in validation.missing_sections:
                    report_lines.append(f"- {section}")
                report_lines.append("")
            
            if validation.missing_functions:
                report_lines.append("**Missing Functions:**")
                for func in validation.missing_functions:
                    report_lines.append(f"- {func}")
                report_lines.append("")
            
            if validation.missing_imports:
                report_lines.append("**Missing Imports:**")
                for imp in validation.missing_imports:
                    report_lines.append(f"- {imp}")
                report_lines.append("")
            
            if validation.validation_notes:
                report_lines.append("**Validation Notes:**")
                for note in validation.validation_notes:
                    report_lines.append(f"- {note}")
                report_lines.append("")
            
            report_lines.append("---")
            report_lines.append("")
        
        # Recommendations
        report_lines.extend([
            "## Recommendations",
            ""
        ])
        
        failed_validations = [name for name, val in validations.items() if not val.content_preserved]
        
        if not failed_validations:
            report_lines.append("✅ All consolidations passed validation. No action required.")
        else:
            report_lines.append("⚠️  Some consolidations failed validation:")
            report_lines.append("")
            for failed in failed_validations:
                report_lines.append(f"1. Review and fix issues in {failed} consolidation")
            
            report_lines.extend([
                "",
                "**General recommendations:**",
                "- Review missing sections and functions",
                "- Check for import errors in consolidated scripts",
                "- Verify that all critical content is preserved",
                "- Consider manual review of failed consolidations"
            ])
        
        return "\n".join(report_lines)


def main():
    """Run content preservation validation."""
    print("🔍 Content Preservation Validation")
    print("=" * 50)
    
    validator = ContentPreservationValidator()
    
    # Validate all consolidations
    validations = validator.validate_all_consolidations()
    
    if not validations:
        print("ℹ️  No consolidations found to validate")
        return
    
    # Generate and save report
    report = validator.generate_validation_report(validations)
    
    report_file = Path("content_preservation_report.md")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n📄 Validation report saved to: {report_file}")
    
    # Print summary
    total = len(validations)
    passed = sum(1 for v in validations.values() if v.content_preserved)
    
    print(f"\n📊 Validation Summary:")
    print(f"  Total: {total}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {total - passed}")
    
    if passed == total:
        print("✅ All content preservation validations passed!")
    else:
        print("⚠️  Some validations failed - check the report for details")


if __name__ == "__main__":
    main()