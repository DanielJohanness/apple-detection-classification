# Usage Guide - Apple Classification System

## Single Entry Point

The project now has a unified entry point that replaces multiple batch files with a single, easy-to-use interface.

## Quick Commands

### Interactive Menu
```bash
python main.py
```
This opens an interactive menu where you can select options 1-7.

### Direct Commands
```bash
python main.py setup    # Install dependencies (first time only)
python main.py demo     # Run GUI demo (main application)
python main.py test     # Run test suite (verify system)
python main.py train    # Train model (optional, ~10-15 minutes)
python main.py docs     # Open documentation
python main.py info     # Show system information
```

### Windows Batch Files
```cmd
main.bat                # Interactive menu
main.bat demo          # Direct demo launch
main.bat test          # Direct test run
```

## For UAS Demo

1. **First time setup**: `python main.py setup`
2. **Verify system**: `python main.py test`
3. **Run demo**: `python main.py demo`

## Legacy Batch Files

The original batch files are still available:
- `START_HERE.bat` - Original menu interface
- `setup.bat` - Setup dependencies
- `run_demo.bat` - Run GUI demo
- `run_tests.bat` - Run tests
- `run_training.bat` - Train model

## Benefits of New Entry Point

1. **Single command**: One `main.py` for all operations
2. **Cross-platform**: Works on Windows, macOS, Linux
3. **Better error handling**: Clear error messages and solutions
4. **Dependency checking**: Automatic verification of requirements
5. **System information**: Built-in diagnostics
6. **Unified interface**: Consistent experience across all functions

## Troubleshooting

If you encounter issues:

1. **Check system**: `python main.py info`
2. **Verify dependencies**: `python main.py setup`
3. **Run tests**: `python main.py test`

The system will provide specific error messages and suggested solutions for common problems.