#!/bin/bash

# Apple Detector Docker Runner Script

echo "🍎 Apple Detector Docker Setup"
echo "=============================="

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        echo "❌ Docker is not running. Please start Docker first."
        exit 1
    fi
}

# Function to setup X11 forwarding (Linux/Mac)
setup_x11() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "🐧 Setting up X11 forwarding for Linux..."
        xhost +local:docker
        export DISPLAY=:0
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "🍎 Setting up X11 forwarding for macOS..."
        # Install XQuartz if not installed
        if ! command -v xquartz &> /dev/null; then
            echo "⚠️  XQuartz not found. Please install XQuartz first:"
            echo "   brew install --cask xquartz"
            exit 1
        fi
        export DISPLAY=host.docker.internal:0
    else
        echo "🪟 Windows detected. GUI may not work in Docker."
        echo "   Consider running natively on Windows."
    fi
}

# Function to build Docker image
build_image() {
    echo "🔨 Building Docker image..."
    docker-compose build
    if [ $? -eq 0 ]; then
        echo "✅ Docker image built successfully!"
    else
        echo "❌ Failed to build Docker image"
        exit 1
    fi
}

# Function to run GUI application
run_gui() {
    echo "🖥️  Starting GUI application..."
    setup_x11
    docker-compose up apple-detector
}

# Function to run web-only mode
run_web() {
    echo "🌐 Starting web-only mode..."
    docker-compose --profile web up apple-detector-web
}

# Function to run training
run_training() {
    echo "🎯 Starting model training..."
    docker-compose run --rm apple-detector python main.py train
}

# Function to run tests
run_tests() {
    echo "🧪 Running tests..."
    docker-compose run --rm apple-detector python -m pytest tests/ -v
}

# Function to clean up
cleanup() {
    echo "🧹 Cleaning up Docker containers and images..."
    docker-compose down
    docker system prune -f
}

# Main menu
show_menu() {
    echo ""
    echo "Choose an option:"
    echo "1) Build Docker image"
    echo "2) Run GUI application (requires X11)"
    echo "3) Run web-only mode"
    echo "4) Run model training"
    echo "5) Run tests"
    echo "6) Clean up Docker resources"
    echo "7) Exit"
    echo ""
}

# Main script
check_docker

if [ $# -eq 0 ]; then
    # Interactive mode
    while true; do
        show_menu
        read -p "Enter your choice (1-7): " choice
        case $choice in
            1) build_image ;;
            2) run_gui ;;
            3) run_web ;;
            4) run_training ;;
            5) run_tests ;;
            6) cleanup ;;
            7) echo "👋 Goodbye!"; exit 0 ;;
            *) echo "❌ Invalid option. Please try again." ;;
        esac
        echo ""
        read -p "Press Enter to continue..."
    done
else
    # Command line mode
    case $1 in
        build) build_image ;;
        gui) run_gui ;;
        web) run_web ;;
        train) run_training ;;
        test) run_tests ;;
        clean) cleanup ;;
        *) 
            echo "Usage: $0 [build|gui|web|train|test|clean]"
            echo "Or run without arguments for interactive mode"
            exit 1
            ;;
    esac
fi