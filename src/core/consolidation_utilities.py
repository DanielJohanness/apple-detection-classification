"""
File Consolidation and Merging Utilities
Provides classes for merging related documentation files and scripts while preserving content.
"""

import os
import re
import shutil
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime
import ast
import hashlib


class DocumentMerger:
    """Handles consolidation of related markdown documentation files."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.merged_content = {}
        self.cross_references = {}
        
    def merge_documentation_group(self, file_paths: List[str], output_path: str, 
                                 title: str = None, preserve_structure: bool = True) -> bool:
        """
        Merge multiple documentation files into a single comprehensive file.
        
        Args:
            file_paths: List of markdown file paths to merge
            output_path: Path for the merged output file
            title: Optional title for the merged document
            preserve_structure: Whether to preserve original file structure as sections
            
        Returns:
            bool: True if merge successful, False otherwise
        """
        try:
            print(f"📝 Merging documentation files into {output_path}")
            
            # Collect content from all files
            merged_sections = []
            toc_entries = []
            all_links = set()
            
            # Add title if provided
            if title:
                merged_sections.append(f"# {title}\n")
                merged_sections.append(f"*Consolidated documentation - Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n\n")
            
            # Process each file
            for i, file_path in enumerate(file_paths):
                full_path = self.project_root / file_path
                if not full_path.exists():
                    print(f"⚠️  Warning: File {file_path} not found, skipping")
                    continue
                    
                print(f"  📄 Processing {file_path}")
                
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract and process content
                processed_content, links = self._process_document_content(
                    content, file_path, preserve_structure
                )
                
                all_links.update(links)
                
                if preserve_structure:
                    # Add as a major section
                    section_title = self._generate_section_title(file_path)
                    toc_entries.append(section_title)
                    merged_sections.append(f"## {section_title}\n")
                    merged_sections.append(f"*Originally from: {file_path}*\n\n")
                
                merged_sections.append(processed_content)
                merged_sections.append("\n---\n\n")  # Section separator
            
            # Generate table of contents if multiple sections
            if preserve_structure and len(toc_entries) > 1:
                toc = self._generate_table_of_contents(toc_entries)
                merged_sections.insert(-len(merged_sections), toc)
            
            # Combine all content
            final_content = "".join(merged_sections)
            
            # Update cross-references
            final_content = self._update_cross_references(final_content, all_links, output_path)
            
            # Write merged file
            output_full_path = self.project_root / output_path
            output_full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_full_path, 'w', encoding='utf-8') as f:
                f.write(final_content)
            
            print(f"✅ Successfully merged {len(file_paths)} files into {output_path}")
            
            # Store merge information for reference updates
            self.merged_content[output_path] = {
                'source_files': file_paths,
                'merge_date': datetime.now().isoformat(),
                'links': list(all_links)
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Error merging documentation: {e}")
            return False
    
    def _process_document_content(self, content: str, source_file: str, 
                                preserve_structure: bool) -> Tuple[str, Set[str]]:
        """
        Process document content for merging, extracting links and adjusting headers.
        
        Args:
            content: Raw markdown content
            source_file: Source file path for context
            preserve_structure: Whether to adjust header levels
            
        Returns:
            Tuple of (processed_content, extracted_links)
        """
        links = set()
        
        # Extract all markdown links
        link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        for match in re.finditer(link_pattern, content):
            link_text, link_url = match.groups()
            links.add(link_url)
        
        # Adjust header levels if preserving structure
        if preserve_structure:
            # Shift all headers down by one level (# becomes ##, ## becomes ###, etc.)
            content = re.sub(r'^(#{1,5})\s+', r'#\1 ', content, flags=re.MULTILINE)
        
        # Remove any existing table of contents sections
        content = re.sub(r'(?i)^#{1,3}\s*table\s+of\s+contents.*?(?=^#|\Z)', '', content, flags=re.MULTILINE | re.DOTALL)
        
        # Clean up multiple consecutive newlines
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        return content.strip() + "\n\n", links
    
    def _generate_section_title(self, file_path: str) -> str:
        """Generate a readable section title from file path."""
        file_name = Path(file_path).stem
        
        # Convert common patterns to readable titles
        title_mappings = {
            'readme': 'Project Overview',
            'cara_menjalankan': 'Usage Instructions',
            'jurnal_ringkas': 'Academic Journal',
            'presentasi': 'Presentation Guide',
            'bat_files_readme': 'Batch Files Guide',
            'project_completion_summary': 'Project Summary',
            'quick_reference': 'Quick Reference'
        }
        
        # Check for exact matches
        lower_name = file_name.lower()
        if lower_name in title_mappings:
            return title_mappings[lower_name]
        
        # Convert snake_case and kebab-case to Title Case
        title = file_name.replace('_', ' ').replace('-', ' ')
        title = ' '.join(word.capitalize() for word in title.split())
        
        return title
    
    def _generate_table_of_contents(self, sections: List[str]) -> str:
        """Generate a table of contents for merged document."""
        toc = "## Table of Contents\n\n"
        
        for section in sections:
            # Create anchor link (GitHub-style)
            anchor = section.lower().replace(' ', '-').replace(':', '')
            anchor = re.sub(r'[^\w\-]', '', anchor)
            toc += f"- [{section}](#{anchor})\n"
        
        toc += "\n---\n\n"
        return toc
    
    def _update_cross_references(self, content: str, all_links: Set[str], 
                               output_path: str) -> str:
        """
        Update cross-references and links in merged content.
        
        Args:
            content: Merged document content
            all_links: Set of all links found in source documents
            output_path: Path of the output file for relative link calculation
            
        Returns:
            Updated content with corrected links
        """
        # Track which links need updating
        links_to_update = {}
        
        for link in all_links:
            # Skip external links (http/https)
            if link.startswith(('http://', 'https://')):
                continue
                
            # Skip anchors
            if link.startswith('#'):
                continue
            
            # Check if link points to a file that might be merged
            link_path = Path(link)
            if link_path.suffix == '.md':
                # Check if this file is being merged into the current document
                for merged_file, info in self.merged_content.items():
                    if link in info['source_files'] and merged_file == output_path:
                        # Convert to internal anchor
                        section_title = self._generate_section_title(link)
                        anchor = section_title.lower().replace(' ', '-').replace(':', '')
                        anchor = re.sub(r'[^\w\-]', '', anchor)
                        links_to_update[link] = f"#{anchor}"
                        break
        
        # Apply link updates
        for old_link, new_link in links_to_update.items():
            # Update all instances of the link
            pattern = re.escape(f"]({old_link})")
            replacement = f"]({new_link})"
            content = re.sub(pattern, replacement, content)
        
        return content
    
    def merge_usage_documentation(self) -> bool:
        """
        Merge usage-related documentation into README.md.
        
        Returns:
            bool: True if successful
        """
        usage_files = [
            "docs/CARA_MENJALANKAN.md",
            "BAT_FILES_README.txt",
            "QUICK_REFERENCE.md"
        ]
        
        # Filter existing files
        existing_files = []
        for file_path in usage_files:
            if (self.project_root / file_path).exists():
                existing_files.append(file_path)
        
        if not existing_files:
            print("ℹ️  No usage documentation files found to merge")
            return True
        
        return self.merge_documentation_group(
            existing_files,
            "README_CONSOLIDATED.md",
            "Apple Classification Project - Complete Guide",
            preserve_structure=True
        )
    
    def merge_result_summaries(self) -> bool:
        """
        Merge implementation summary files into a single comprehensive report.
        
        Returns:
            bool: True if successful
        """
        summary_files = [
            "results/classifier_implementation_summary.md",
            "results/detector_implementation_summary.md", 
            "results/pipeline_implementation_summary.md"
        ]
        
        # Filter existing files
        existing_files = []
        for file_path in summary_files:
            if (self.project_root / file_path).exists():
                existing_files.append(file_path)
        
        if not existing_files:
            print("ℹ️  No result summary files found to merge")
            return True
        
        return self.merge_documentation_group(
            existing_files,
            "results/IMPLEMENTATION_SUMMARY_CONSOLIDATED.md",
            "Implementation Summary - Complete Report",
            preserve_structure=True
        )
    
    def validate_content_preservation(self, source_files: List[str], 
                                    merged_file: str) -> Dict[str, any]:
        """
        Validate that important content was preserved during merging.
        
        Args:
            source_files: List of original file paths
            merged_file: Path to merged file
            
        Returns:
            Dict with validation results
        """
        validation_results = {
            'content_preserved': True,
            'missing_sections': [],
            'word_count_comparison': {},
            'links_preserved': True,
            'missing_links': []
        }
        
        try:
            # Read merged content
            merged_path = self.project_root / merged_file
            if not merged_path.exists():
                validation_results['content_preserved'] = False
                validation_results['missing_sections'].append("Merged file not found")
                return validation_results
            
            with open(merged_path, 'r', encoding='utf-8') as f:
                merged_content = f.read()
            
            # Check each source file
            total_source_words = 0
            all_source_links = set()
            
            for source_file in source_files:
                source_path = self.project_root / source_file
                if not source_path.exists():
                    continue
                
                with open(source_path, 'r', encoding='utf-8') as f:
                    source_content = f.read()
                
                # Count words (simple approximation)
                source_words = len(source_content.split())
                total_source_words += source_words
                validation_results['word_count_comparison'][source_file] = source_words
                
                # Extract key sections/headers
                headers = re.findall(r'^#+\s+(.+)$', source_content, re.MULTILINE)
                for header in headers:
                    # Check if header content appears in merged file
                    if header.lower() not in merged_content.lower():
                        validation_results['missing_sections'].append(f"{source_file}: {header}")
                
                # Extract links
                links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', source_content)
                for link_text, link_url in links:
                    all_source_links.add((link_text, link_url))
            
            # Check word count preservation (should be similar, allowing for some overhead)
            merged_words = len(merged_content.split())
            validation_results['word_count_comparison']['merged_total'] = merged_words
            validation_results['word_count_comparison']['source_total'] = total_source_words
            
            # Allow up to 20% increase due to headers, TOC, etc.
            if merged_words < total_source_words * 0.8:
                validation_results['content_preserved'] = False
            
            # Check link preservation
            for link_text, link_url in all_source_links:
                if link_text not in merged_content:
                    validation_results['missing_links'].append(f"{link_text} -> {link_url}")
            
            if validation_results['missing_links']:
                validation_results['links_preserved'] = False
            
            # Update overall status
            if validation_results['missing_sections'] or not validation_results['links_preserved']:
                validation_results['content_preserved'] = False
            
        except Exception as e:
            validation_results['content_preserved'] = False
            validation_results['missing_sections'].append(f"Validation error: {e}")
        
        return validation_results


class ScriptMerger:
    """Handles consolidation of similar Python scripts while preserving functionality."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.merged_scripts = {}
        
    def merge_test_scripts(self, test_files: List[str], output_path: str) -> bool:
        """
        Merge multiple test scripts into a unified test suite.
        
        Args:
            test_files: List of test script paths to merge
            output_path: Path for the merged test file
            
        Returns:
            bool: True if merge successful
        """
        try:
            print(f"🧪 Merging test scripts into {output_path}")
            
            # Collect all test functions and imports
            all_imports = set()
            all_functions = []
            all_classes = []
            module_docstrings = []
            
            for test_file in test_files:
                full_path = self.project_root / test_file
                if not full_path.exists():
                    print(f"⚠️  Warning: Test file {test_file} not found, skipping")
                    continue
                
                print(f"  🔍 Processing {test_file}")
                
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Parse the AST to extract components
                try:
                    tree = ast.parse(content)
                    imports, functions, classes, docstring = self._extract_script_components(
                        tree, content, test_file
                    )
                    
                    all_imports.update(imports)
                    all_functions.extend(functions)
                    all_classes.extend(classes)
                    if docstring:
                        # Clean up docstring and format as comments
                        clean_docstring = docstring.strip().replace('\n', '\n# ')
                        module_docstrings.append(f"# From {test_file}:\n# {clean_docstring}")
                        
                except SyntaxError as e:
                    print(f"⚠️  Warning: Could not parse {test_file}: {e}")
                    # Fallback to simple text processing
                    imports, functions = self._extract_script_components_fallback(content, test_file)
                    all_imports.update(imports)
                    all_functions.extend(functions)
            
            # Generate merged script
            merged_content = self._generate_merged_test_script(
                all_imports, all_functions, all_classes, module_docstrings, output_path
            )
            
            # Write merged file
            output_full_path = self.project_root / output_path
            output_full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_full_path, 'w', encoding='utf-8') as f:
                f.write(merged_content)
            
            print(f"✅ Successfully merged {len(test_files)} test scripts into {output_path}")
            
            # Store merge information
            self.merged_scripts[output_path] = {
                'source_files': test_files,
                'merge_date': datetime.now().isoformat(),
                'type': 'test_suite'
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Error merging test scripts: {e}")
            return False
    
    def consolidate_test_scripts(self) -> bool:
        """
        Consolidate all test scripts in the project into a unified test suite.
        
        Returns:
            bool: True if consolidation successful
        """
        # Find all test scripts
        test_scripts = []
        scripts_dir = self.project_root / "scripts"
        
        if scripts_dir.exists():
            for script_file in scripts_dir.glob("test_*.py"):
                test_scripts.append(str(script_file.relative_to(self.project_root)))
        
        # Also check root level test files
        for script_file in self.project_root.glob("test_*.py"):
            test_scripts.append(str(script_file.relative_to(self.project_root)))
        
        if not test_scripts:
            print("ℹ️  No test scripts found to consolidate")
            return True
        
        print(f"🧪 Found {len(test_scripts)} test scripts to consolidate")
        
        return self.merge_test_scripts(
            test_scripts,
            "tests/test_consolidated.py"
        )
    
    def consolidate_verification_scripts(self) -> bool:
        """
        Consolidate verification scripts into a single utility module.
        
        Returns:
            bool: True if consolidation successful
        """
        verification_scripts = []
        scripts_dir = self.project_root / "scripts"
        
        if scripts_dir.exists():
            for script_file in scripts_dir.glob("verify_*.py"):
                verification_scripts.append(str(script_file.relative_to(self.project_root)))
            
            # Also include validation scripts
            for script_file in scripts_dir.glob("*validation*.py"):
                verification_scripts.append(str(script_file.relative_to(self.project_root)))
        
        if not verification_scripts:
            print("ℹ️  No verification scripts found to consolidate")
            return True
        
        print(f"🔍 Found {len(verification_scripts)} verification scripts to consolidate")
        
        return self.merge_utility_scripts(
            verification_scripts,
            "src/utils/verification_utils.py",
            "run_verification"
        )
    
    def consolidate_training_scripts(self) -> bool:
        """
        Identify and consolidate duplicate training scripts.
        
        Returns:
            bool: True if consolidation successful
        """
        training_scripts = []
        scripts_dir = self.project_root / "scripts"
        
        if scripts_dir.exists():
            # Look for training scripts
            for pattern in ["train_*.py", "*training*.py"]:
                for script_file in scripts_dir.glob(pattern):
                    training_scripts.append(str(script_file.relative_to(self.project_root)))
        
        if len(training_scripts) <= 1:
            print("ℹ️  Only one or no training scripts found, no consolidation needed")
            return True
        
        print(f"🏋️  Found {len(training_scripts)} training scripts")
        
        # Analyze which one is the primary training script
        primary_script = self._identify_primary_training_script(training_scripts)
        
        if primary_script:
            print(f"📋 Primary training script identified: {primary_script}")
            
            # For now, we'll keep the primary and mark others for review
            # In a real implementation, we might merge functionality
            other_scripts = [s for s in training_scripts if s != primary_script]
            
            print(f"📝 Other training scripts to review: {other_scripts}")
            print("ℹ️  Manual review recommended for training script consolidation")
            
            return True
        else:
            print("⚠️  Could not identify primary training script")
            return False
    
    def _identify_primary_training_script(self, training_scripts: List[str]) -> Optional[str]:
        """
        Identify the primary training script based on various criteria.
        
        Args:
            training_scripts: List of training script paths
            
        Returns:
            Path to the primary training script, or None if unclear
        """
        script_scores = {}
        
        for script_path in training_scripts:
            score = 0
            full_path = self.project_root / script_path
            
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Scoring criteria
                if 'train_cnn' in script_path.lower():
                    score += 10  # Likely the main CNN training script
                
                if len(content) > 5000:  # Longer scripts are likely more comprehensive
                    score += 5
                
                if 'MobileNetV2' in content:
                    score += 3  # Uses the main model architecture
                
                if 'model.save' in content:
                    score += 2  # Actually saves the model
                
                if 'matplotlib' in content:
                    score += 1  # Includes visualization
                
                if 'def main(' in content:
                    score += 1  # Has main function
                
                script_scores[script_path] = score
                
            except Exception as e:
                print(f"⚠️  Could not analyze {script_path}: {e}")
                script_scores[script_path] = 0
        
        # Return script with highest score
        if script_scores:
            return max(script_scores, key=script_scores.get)
        
        return None

    def merge_utility_scripts(self, utility_files: List[str], output_path: str, 
                            main_function_name: str = "main") -> bool:
        """
        Merge utility scripts into a single comprehensive utility module.
        
        Args:
            utility_files: List of utility script paths to merge
            output_path: Path for the merged utility file
            main_function_name: Name for the main function that calls all utilities
            
        Returns:
            bool: True if merge successful
        """
        try:
            print(f"🔧 Merging utility scripts into {output_path}")
            
            all_imports = set()
            all_functions = []
            all_classes = []
            main_functions = []
            
            for util_file in utility_files:
                full_path = self.project_root / util_file
                if not full_path.exists():
                    print(f"⚠️  Warning: Utility file {util_file} not found, skipping")
                    continue
                
                print(f"  🔧 Processing {util_file}")
                
                with open(full_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                try:
                    tree = ast.parse(content)
                    imports, functions, classes, _ = self._extract_script_components(
                        tree, content, util_file
                    )
                    
                    all_imports.update(imports)
                    
                    # Rename main functions to avoid conflicts
                    for func in functions:
                        if func['name'] == 'main':
                            original_name = Path(util_file).stem
                            new_name = f"main_{original_name.replace('-', '_')}"
                            func['name'] = new_name
                            func['code'] = func['code'].replace('def main(', f'def {new_name}(')
                            main_functions.append(func['name'])
                        
                        all_functions.append(func)
                    
                    all_classes.extend(classes)
                    
                except SyntaxError as e:
                    print(f"⚠️  Warning: Could not parse {util_file}: {e}")
            
            # Generate merged utility script
            merged_content = self._generate_merged_utility_script(
                all_imports, all_functions, all_classes, main_functions, 
                main_function_name, output_path
            )
            
            # Write merged file
            output_full_path = self.project_root / output_path
            output_full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_full_path, 'w', encoding='utf-8') as f:
                f.write(merged_content)
            
            print(f"✅ Successfully merged {len(utility_files)} utility scripts into {output_path}")
            
            # Store merge information
            self.merged_scripts[output_path] = {
                'source_files': utility_files,
                'merge_date': datetime.now().isoformat(),
                'type': 'utility_module'
            }
            
            return True
            
        except Exception as e:
            print(f"❌ Error merging utility scripts: {e}")
            return False
    
    def _extract_script_components(self, tree: ast.AST, content: str, 
                                 source_file: str) -> Tuple[Set[str], List[Dict], List[Dict], str]:
        """
        Extract imports, functions, and classes from AST.
        
        Returns:
            Tuple of (imports, functions, classes, module_docstring)
        """
        imports = set()
        functions = []
        classes = []
        module_docstring = None
        
        # Get module docstring
        if (tree.body and isinstance(tree.body[0], ast.Expr) and 
            isinstance(tree.body[0].value, ast.Constant) and 
            isinstance(tree.body[0].value.value, str)):
            module_docstring = tree.body[0].value.value
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(f"import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.add(f"from {module} import {alias.name}")
        
        # Extract functions and classes with their source code
        lines = content.split('\n')
        
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                func_code = self._extract_node_source(node, lines)
                functions.append({
                    'name': node.name,
                    'code': func_code,
                    'source_file': source_file,
                    'lineno': node.lineno
                })
            elif isinstance(node, ast.ClassDef):
                class_code = self._extract_node_source(node, lines)
                classes.append({
                    'name': node.name,
                    'code': class_code,
                    'source_file': source_file,
                    'lineno': node.lineno
                })
        
        return imports, functions, classes, module_docstring
    
    def _extract_script_components_fallback(self, content: str, 
                                          source_file: str) -> Tuple[Set[str], List[Dict]]:
        """
        Fallback method to extract components using regex when AST parsing fails.
        
        Returns:
            Tuple of (imports, functions)
        """
        imports = set()
        functions = []
        
        lines = content.split('\n')
        
        # Extract imports
        for line in lines:
            line = line.strip()
            if line.startswith('import ') or line.startswith('from '):
                imports.add(line)
        
        # Extract functions (simple regex approach)
        func_pattern = r'^def\s+(\w+)\s*\([^)]*\):'
        in_function = False
        current_function = []
        current_func_name = None
        
        for i, line in enumerate(lines):
            match = re.match(func_pattern, line)
            if match:
                # Save previous function if exists
                if in_function and current_function:
                    functions.append({
                        'name': current_func_name,
                        'code': '\n'.join(current_function),
                        'source_file': source_file,
                        'lineno': i + 1 - len(current_function)
                    })
                
                # Start new function
                current_func_name = match.group(1)
                current_function = [line]
                in_function = True
            elif in_function:
                # Check if we're still in the function (indented or empty line)
                if line.strip() == '' or line.startswith('    ') or line.startswith('\t'):
                    current_function.append(line)
                else:
                    # Function ended
                    functions.append({
                        'name': current_func_name,
                        'code': '\n'.join(current_function),
                        'source_file': source_file,
                        'lineno': i + 1 - len(current_function)
                    })
                    in_function = False
                    current_function = []
        
        # Don't forget the last function
        if in_function and current_function:
            functions.append({
                'name': current_func_name,
                'code': '\n'.join(current_function),
                'source_file': source_file,
                'lineno': len(lines) - len(current_function)
            })
        
        return imports, functions
    
    def _extract_node_source(self, node: ast.AST, lines: List[str]) -> str:
        """Extract source code for an AST node."""
        start_line = node.lineno - 1  # AST line numbers are 1-based
        
        # Find the end line by looking for the next top-level definition or end of file
        end_line = len(lines)
        
        if hasattr(node, 'end_lineno') and node.end_lineno:
            end_line = node.end_lineno
        else:
            # Fallback: find next non-indented line
            for i in range(start_line + 1, len(lines)):
                line = lines[i]
                if line.strip() and not line.startswith((' ', '\t')):
                    end_line = i
                    break
        
        return '\n'.join(lines[start_line:end_line])
    
    def _generate_merged_test_script(self, imports: Set[str], functions: List[Dict], 
                                   classes: List[Dict], docstrings: List[str], 
                                   output_path: str) -> str:
        """Generate the merged test script content."""
        content = []
        
        # Header
        content.append('"""')
        content.append('Consolidated Test Suite')
        content.append(f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}')
        content.append('')
        content.append('This file consolidates multiple test scripts into a unified test suite.')
        content.append('Original test files have been merged to reduce redundancy and improve maintainability.')
        content.append('"""')
        content.append('')
        
        # Add original docstrings as comments
        if docstrings:
            for docstring in docstrings:
                # Clean up docstring formatting
                cleaned_docstring = docstring.replace('\n', '\n# ')
                content.append(cleaned_docstring)
            content.append('')
        
        # Imports
        content.append('# Consolidated imports')
        sorted_imports = sorted(imports)
        content.extend(sorted_imports)
        content.append('')
        
        # Classes
        if classes:
            content.append('# Test classes')
            for cls in classes:
                content.append(f'# From {cls["source_file"]}')
                content.append(cls['code'])
                content.append('')
        
        # Functions
        if functions:
            content.append('# Test functions')
            for func in functions:
                content.append(f'# From {func["source_file"]}')
                content.append(func['code'])
                content.append('')
        
        # Main execution block
        content.append('if __name__ == "__main__":')
        content.append('    # Run all tests')
        content.append('    import pytest')
        content.append('    import sys')
        content.append('    ')
        content.append('    # Run pytest on this file')
        content.append('    sys.exit(pytest.main([__file__]))')
        
        return '\n'.join(content)
    
    def _generate_merged_utility_script(self, imports: Set[str], functions: List[Dict], 
                                      classes: List[Dict], main_functions: List[str],
                                      main_function_name: str, output_path: str) -> str:
        """Generate the merged utility script content."""
        content = []
        
        # Header
        content.append('"""')
        content.append('Consolidated Utility Module')
        content.append(f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}')
        content.append('')
        content.append('This module consolidates multiple utility scripts into a single module.')
        content.append('All functionality has been preserved while reducing file redundancy.')
        content.append('"""')
        content.append('')
        
        # Imports
        content.append('# Consolidated imports')
        sorted_imports = sorted(imports)
        content.extend(sorted_imports)
        content.append('')
        
        # Classes
        if classes:
            content.append('# Utility classes')
            for cls in classes:
                content.append(f'# From {cls["source_file"]}')
                content.append(cls['code'])
                content.append('')
        
        # Functions
        if functions:
            content.append('# Utility functions')
            for func in functions:
                content.append(f'# From {func["source_file"]}')
                content.append(func['code'])
                content.append('')
        
        # Main function that calls all utilities
        if main_functions:
            content.append(f'def {main_function_name}():')
            content.append('    """Main function that provides access to all utility functions."""')
            content.append('    import argparse')
            content.append('    ')
            content.append('    parser = argparse.ArgumentParser(description="Consolidated utility functions")')
            content.append('    parser.add_argument("utility", choices=[')
            
            for func_name in main_functions:
                content.append(f'        "{func_name}",')
            
            content.append('    ], help="Utility function to run")')
            content.append('    ')
            content.append('    args = parser.parse_args()')
            content.append('    ')
            content.append('    # Call the selected utility function')
            
            for func_name in main_functions:
                content.append(f'    if args.utility == "{func_name}":')
                content.append(f'        {func_name}()')
        
        # Main execution block
        content.append('')
        content.append('if __name__ == "__main__":')
        if main_functions:
            content.append(f'    {main_function_name}()')
        else:
            content.append('    print("Consolidated utility module - import functions as needed")')
        
        return '\n'.join(content)
    
    def validate_functionality_preservation(self, source_files: List[str], 
                                          merged_file: str) -> Dict[str, any]:
        """
        Validate that functionality was preserved during script merging.
        
        Args:
            source_files: List of original script paths
            merged_file: Path to merged script
            
        Returns:
            Dict with validation results
        """
        validation_results = {
            'functionality_preserved': True,
            'missing_functions': [],
            'missing_imports': [],
            'syntax_valid': True,
            'import_errors': []
        }
        
        try:
            # Read merged script
            merged_path = self.project_root / merged_file
            if not merged_path.exists():
                validation_results['functionality_preserved'] = False
                validation_results['missing_functions'].append("Merged file not found")
                return validation_results
            
            with open(merged_path, 'r', encoding='utf-8') as f:
                merged_content = f.read()
            
            # Check syntax validity
            try:
                ast.parse(merged_content)
            except SyntaxError as e:
                validation_results['syntax_valid'] = False
                validation_results['functionality_preserved'] = False
                validation_results['import_errors'].append(f"Syntax error: {e}")
            
            # Collect all functions and imports from source files
            all_source_functions = set()
            all_source_imports = set()
            
            for source_file in source_files:
                source_path = self.project_root / source_file
                if not source_path.exists():
                    continue
                
                with open(source_path, 'r', encoding='utf-8') as f:
                    source_content = f.read()
                
                try:
                    tree = ast.parse(source_content)
                    
                    # Extract function names
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            all_source_functions.add(node.name)
                        elif isinstance(node, ast.Import):
                            for alias in node.names:
                                all_source_imports.add(alias.name)
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                for alias in node.names:
                                    all_source_imports.add(f"{node.module}.{alias.name}")
                
                except SyntaxError:
                    # Fallback to regex
                    func_matches = re.findall(r'^def\s+(\w+)\s*\(', source_content, re.MULTILINE)
                    all_source_functions.update(func_matches)
                    
                    import_matches = re.findall(r'^(?:import\s+(\w+)|from\s+(\w+)\s+import)', 
                                              source_content, re.MULTILINE)
                    for match in import_matches:
                        if match[0]:
                            all_source_imports.add(match[0])
                        if match[1]:
                            all_source_imports.add(match[1])
            
            # Check if functions are preserved in merged file
            for func_name in all_source_functions:
                if func_name not in merged_content:
                    # Check for renamed main functions
                    if func_name == 'main':
                        main_pattern = r'def\s+main_\w+\s*\('
                        if not re.search(main_pattern, merged_content):
                            validation_results['missing_functions'].append(func_name)
                    else:
                        validation_results['missing_functions'].append(func_name)
            
            # Check critical imports (basic ones)
            critical_imports = ['os', 'sys', 'pathlib', 'json']
            for imp in all_source_imports:
                if any(critical in imp for critical in critical_imports):
                    if imp not in merged_content:
                        validation_results['missing_imports'].append(imp)
            
            # Update overall status
            if (validation_results['missing_functions'] or 
                validation_results['missing_imports'] or 
                not validation_results['syntax_valid']):
                validation_results['functionality_preserved'] = False
            
        except Exception as e:
            validation_results['functionality_preserved'] = False
            validation_results['import_errors'].append(f"Validation error: {e}")
        
        return validation_results


class ProjectConsolidator:
    """Main class for orchestrating project consolidation operations."""
    
    def __init__(self, project_root: str = "."):
        self.project_root = Path(project_root).resolve()
        self.doc_merger = DocumentMerger(project_root)
        self.script_merger = ScriptMerger(project_root)
        self.consolidation_log = []
    
    def execute_full_consolidation(self, backup_first: bool = True) -> Dict:
        """
        Execute complete project consolidation.
        
        Args:
            backup_first: Whether to create backup before consolidation
            
        Returns:
            Dict with consolidation results
        """
        results = {
            'success': True,
            'operations_completed': [],
            'operations_failed': [],
            'backup_created': False,
            'validation_results': {}
        }
        
        try:
            # Create backup if requested
            if backup_first:
                from src.core.cleanup_infrastructure import create_project_backup
                backup_id = create_project_backup("Pre-consolidation backup")
                results['backup_created'] = True
                results['backup_id'] = backup_id
                print(f"✅ Backup created: {backup_id}")
            
            # 1. Consolidate documentation
            print("\n📚 Consolidating documentation...")
            
            # Merge usage documentation
            if self.doc_merger.merge_usage_documentation():
                results['operations_completed'].append('usage_documentation_merge')
                self.consolidation_log.append("Merged usage documentation into README_CONSOLIDATED.md")
            else:
                results['operations_failed'].append('usage_documentation_merge')
            
            # Merge result summaries
            if self.doc_merger.merge_result_summaries():
                results['operations_completed'].append('result_summaries_merge')
                self.consolidation_log.append("Merged result summaries into consolidated report")
            else:
                results['operations_failed'].append('result_summaries_merge')
            
            # 2. Consolidate scripts
            print("\n🐍 Consolidating scripts...")
            
            # Consolidate test scripts
            if self.script_merger.consolidate_test_scripts():
                results['operations_completed'].append('test_scripts_consolidation')
                self.consolidation_log.append("Consolidated test scripts into unified test suite")
            else:
                results['operations_failed'].append('test_scripts_consolidation')
            
            # Consolidate verification scripts
            if self.script_merger.consolidate_verification_scripts():
                results['operations_completed'].append('verification_scripts_consolidation')
                self.consolidation_log.append("Consolidated verification scripts into utility module")
            else:
                results['operations_failed'].append('verification_scripts_consolidation')
            
            # Analyze training scripts
            if self.script_merger.consolidate_training_scripts():
                results['operations_completed'].append('training_scripts_analysis')
                self.consolidation_log.append("Analyzed training scripts for consolidation")
            else:
                results['operations_failed'].append('training_scripts_analysis')
            
            # 3. Validation
            print("\n✅ Validating consolidation results...")
            results['validation_results'] = self._validate_consolidation()
            
            # Update overall success status
            if results['operations_failed']:
                results['success'] = False
            
            print(f"\n📋 Consolidation Summary:")
            print(f"  ✅ Completed: {len(results['operations_completed'])}")
            print(f"  ❌ Failed: {len(results['operations_failed'])}")
            
            return results
            
        except Exception as e:
            print(f"❌ Consolidation failed with error: {e}")
            results['success'] = False
            results['error'] = str(e)
            return results
    
    def _validate_consolidation(self) -> Dict:
        """Validate the consolidation results."""
        validation = {
            'documentation_validation': {},
            'script_validation': {},
            'overall_success': True
        }
        
        # Validate documentation merges
        if 'README_CONSOLIDATED.md' in [str(p.relative_to(self.project_root)) for p in self.project_root.glob('README_CONSOLIDATED.md')]:
            doc_validation = self.doc_merger.validate_content_preservation(
                ["docs/CARA_MENJALANKAN.md", "BAT_FILES_README.txt", "QUICK_REFERENCE.md"],
                "README_CONSOLIDATED.md"
            )
            validation['documentation_validation']['usage_docs'] = doc_validation
            if not doc_validation['content_preserved']:
                validation['overall_success'] = False
        
        # Validate script merges
        if (self.project_root / "tests" / "test_consolidated.py").exists():
            test_scripts = list(self.project_root.glob("src/test_*.py"))
            test_scripts.extend(list(self.project_root.glob("test_*.py")))
            
            if test_scripts:
                script_validation = self.script_merger.validate_functionality_preservation(
                    [str(p.relative_to(self.project_root)) for p in test_scripts],
                    "tests/test_consolidated.py"
                )
                validation['script_validation']['test_scripts'] = script_validation
                if not script_validation['functionality_preserved']:
                    validation['overall_success'] = False
        
        return validation
    
    def generate_consolidation_report(self) -> str:
        """Generate a comprehensive consolidation report."""
        report_lines = [
            "# Project Consolidation Report",
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## Operations Performed",
            ""
        ]
        
        for i, operation in enumerate(self.consolidation_log, 1):
            report_lines.append(f"{i}. {operation}")
        
        report_lines.extend([
            "",
            "## Files Created/Modified",
            ""
        ])
        
        # List consolidated files
        consolidated_files = [
            "README_CONSOLIDATED.md",
            "results/IMPLEMENTATION_SUMMARY_CONSOLIDATED.md",
            "tests/test_consolidated.py",
            "src/utils/verification_utils.py"
        ]
        
        for file_path in consolidated_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                size_kb = full_path.stat().st_size / 1024
                report_lines.append(f"- {file_path} ({size_kb:.1f} KB)")
        
        report_lines.extend([
            "",
            "## Next Steps",
            "",
            "1. Review consolidated files for accuracy",
            "2. Test consolidated scripts functionality", 
            "3. Update references to original files",
            "4. Remove original files after validation",
            "5. Update project documentation"
        ])
        
        return "\n".join(report_lines)


def create_consolidation_plan(project_root: str = ".") -> Dict:
    """
    Create a comprehensive consolidation plan based on file analysis.
    
    Args:
        project_root: Root directory of the project
        
    Returns:
        Dict with consolidation plan
    """
    # Load existing analysis if available
    analysis_file = Path(project_root) / "cleanup_analysis.json"
    
    if analysis_file.exists():
        with open(analysis_file, 'r', encoding='utf-8') as f:
            analysis = json.load(f)
    else:
        print("⚠️  No cleanup analysis found. Run file_categorization.py first.")
        return {}
    
    plan = {
        'documentation_merges': [],
        'script_merges': [],
        'validation_steps': []
    }
    
    # Extract merge groups from analysis
    if 'cleanup_plan' in analysis and 'merge_groups' in analysis['cleanup_plan']:
        merge_groups = analysis['cleanup_plan']['merge_groups']
        
        # Documentation merges
        if 'usage_guides' in merge_groups:
            plan['documentation_merges'].append({
                'type': 'usage_documentation',
                'files': merge_groups['usage_guides'],
                'output': 'README_CONSOLIDATED.md',
                'description': 'Merge usage guides into comprehensive README'
            })
        
        if 'result_summaries' in merge_groups:
            plan['documentation_merges'].append({
                'type': 'result_summaries',
                'files': merge_groups['result_summaries'],
                'output': 'results/IMPLEMENTATION_SUMMARY_CONSOLIDATED.md',
                'description': 'Consolidate implementation summaries'
            })
        
        # Script merges
        if 'test_scripts' in merge_groups:
            plan['script_merges'].append({
                'type': 'test_suite',
                'files': merge_groups['test_scripts'],
                'output': 'tests/test_consolidated.py',
                'description': 'Merge test scripts into unified test suite'
            })
        
        if 'verification_scripts' in merge_groups:
            plan['script_merges'].append({
                'type': 'verification_utilities',
                'files': merge_groups['verification_scripts'],
                'output': 'src/utils/verification_utils.py',
                'description': 'Consolidate verification scripts'
            })
    
    # Add validation steps
    plan['validation_steps'] = [
        'Validate content preservation in merged documentation',
        'Verify functionality preservation in merged scripts',
        'Test merged scripts for syntax and import errors',
        'Update cross-references in remaining files'
    ]
    
    return plan