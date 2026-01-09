#!/usr/bin/env python3
"""
Apply reference updates to all files
"""

from reference_updater import ReferenceUpdater, setup_project_mappings
import os

def main():
    # Get project root
    project_root = os.getcwd()
    
    # Initialize updater
    updater = ReferenceUpdater(project_root)
    
    # Set up mappings
    setup_project_mappings(updater)
    
    # Scan for references
    print('Scanning for references...')
    scan_results = updater.scan_all_references()
    
    # Apply updates (not dry run)
    print('Applying reference updates...')
    stats = updater.update_references(dry_run=False)
    
    print(f'\nSummary:')
    print(f'  Files processed: {stats["files_processed"]}')
    print(f'  Files modified: {stats["files_modified"]}')
    print(f'  References updated: {stats["references_updated"]}')
    
    return stats

if __name__ == "__main__":
    main()