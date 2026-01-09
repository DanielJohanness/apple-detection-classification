@echo off
REM ============================================================================
REM Main Entry Point - Klasifikasi Apel CNN & R-CNN System
REM ============================================================================
REM Consolidated entry point that replaces multiple batch files
REM ============================================================================

REM Change to project directory
cd /d "%~dp0"

REM Run Python main entry point
python main.py %*

REM Check if there was an error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================================================
    echo   ERROR: Failed to run application
    echo ============================================================================
    echo.
    echo Possible causes:
    echo   1. Python not installed or not in PATH
    echo   2. Required packages not installed
    echo.
    echo Solutions:
    echo   1. Install Python 3.8+ from python.org
    echo   2. Run: python main.py setup
    echo.
    pause
    exit /b 1
)

REM Only pause if no arguments were provided (interactive mode)
if "%~1"=="" pause