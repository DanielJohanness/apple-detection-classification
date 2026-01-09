#!/usr/bin/env python3
"""
Apply batch file updates
"""

from batch_file_updater import BatchFileUpdater
import os

def main():
    # Get project root
    project_root = os.getcwd()
    
    # Initialize updater
    updater = BatchFileUpdater(project_root)
    
    print('Applying batch file updates...')
    batch_results = updater.update_all_batch_files(dry_run=False)
    
    print('Applying documentation updates...')
    doc_updates = updater.update_documentation_references(dry_run=False)
    
    # Summary
    modified_batch = len([r for r in batch_results.values() if r.get('modified', False)])
    print(f'\nSummary:')
    print(f'  Batch files updated: {modified_batch}')
    print(f'  Documentation files updated: {doc_updates}')
    
    return batch_results, doc_updates

if __name__ == "__main__":
    main()