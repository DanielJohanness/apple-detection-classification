@echo off
REM Apple Detector Docker Runner Script for Windows

echo 🍎 Apple Detector Docker Setup
echo ==============================

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

:menu
echo.
echo Choose an option:
echo 1) Build Docker image
echo 2) Run application (Windows - no GUI in Docker)
echo 3) Run web-only mode
echo 4) Run model training
echo 5) Run tests
echo 6) Clean up Docker resources
echo 7) Exit
echo.

set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" goto build
if "%choice%"=="2" goto run_app
if "%choice%"=="3" goto run_web
if "%choice%"=="4" goto run_training
if "%choice%"=="5" goto run_tests
if "%choice%"=="6" goto cleanup
if "%choice%"=="7" goto exit
echo ❌ Invalid option. Please try again.
goto menu

:build
echo 🔨 Building Docker image...
docker-compose build
if %errorlevel% equ 0 (
    echo ✅ Docker image built successfully!
) else (
    echo ❌ Failed to build Docker image
    pause
    exit /b 1
)
goto menu

:run_app
echo 🖥️  Starting application...
echo ⚠️  Note: GUI may not work properly in Docker on Windows
echo    Consider running: python main.py directly on Windows
docker-compose up apple-detector
goto menu

:run_web
echo 🌐 Starting web-only mode...
docker-compose --profile web up apple-detector-web
goto menu

:run_training
echo 🎯 Starting model training...
docker-compose run --rm apple-detector python main.py train
goto menu

:run_tests
echo 🧪 Running tests...
docker-compose run --rm apple-detector python -m pytest tests/ -v
goto menu

:cleanup
echo 🧹 Cleaning up Docker containers and images...
docker-compose down
docker system prune -f
goto menu

:exit
echo 👋 Goodbye!
pause
exit /b 0