# 🐳 Docker Setup - Apple Detector

## Overview

Docker containerization untuk Apple Detector memungkinkan aplikasi berjalan konsisten di berbagai environment tanpa masalah dependency.

## Prerequisites

### 1. Install Docker
- **Windows**: [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Mac**: [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: [Docker Engine](https://docs.docker.com/engine/install/)

### 2. GUI Support (Optional)
- **Linux**: X11 (biasanya sudah terinstall)
- **Mac**: XQuartz (`brew install --cask xquartz`)
- **Windows**: GUI tidak didukung di Docker, gunakan native Windows

## Quick Start

### Windows
```bash
# Run the setup script
docker-run.bat

# Or manually:
docker-compose build
docker-compose up apple-detector
```

### Linux/Mac
```bash
# Make script executable
chmod +x docker-run.sh

# Run the setup script
./docker-run.sh

# Or manually:
docker-compose build
docker-compose up apple-detector
```

## Available Services

### 1. GUI Application (apple-detector)
```bash
# Build and run GUI version
docker-compose up apple-detector

# With X11 forwarding (Linux/Mac)
xhost +local:docker
docker-compose up apple-detector
```

### 2. Web-Only Mode (apple-detector-web)
```bash
# Run web interface only (no GUI)
docker-compose --profile web up apple-detector-web

# Access at: http://localhost:5000
```

## Common Commands

### Build Image
```bash
docker-compose build
```

### Run Training
```bash
docker-compose run --rm apple-detector python main.py train
```

### Run Tests
```bash
docker-compose run --rm apple-detector python -m pytest tests/ -v
```

### Interactive Shell
```bash
docker-compose run --rm apple-detector bash
```

### Clean Up
```bash
docker-compose down
docker system prune -f
```

## Volume Mounts

The following directories are mounted for persistence:

- `./models` → `/app/models` (trained models)
- `./results` → `/app/results` (training results)
- `./dataset` → `/app/dataset` (dataset files)
- `./dataset_split` → `/app/dataset_split` (split dataset)

## Environment Variables

- `DISPLAY` - X11 display for GUI
- `PYTHONPATH=/app` - Python path
- `TF_CPP_MIN_LOG_LEVEL=2` - Reduce TensorFlow warnings

## Troubleshooting

### GUI Issues

**Linux:**
```bash
# Allow X11 forwarding
xhost +local:docker

# Check DISPLAY variable
echo $DISPLAY
```

**Mac:**
```bash
# Start XQuartz
open -a XQuartz

# Set display
export DISPLAY=host.docker.internal:0
```

**Windows:**
```bash
# GUI not supported in Docker on Windows
# Use native Windows installation instead:
python main.py
```

### Permission Issues
```bash
# Fix file permissions (Linux/Mac)
sudo chown -R $USER:$USER .

# Run with user ID
docker-compose run --user $(id -u):$(id -g) apple-detector python main.py
```

### Memory Issues
```bash
# Increase Docker memory limit in Docker Desktop settings
# Recommended: 4GB+ for TensorFlow operations
```

### Network Issues
```bash
# Check if ports are available
netstat -an | grep 5000

# Use different port
docker-compose run -p 5001:5000 apple-detector-web
```

## Development Mode

For development with live code changes:

```bash
# Mount current directory
docker-compose run --rm -v $(pwd):/app apple-detector python main.py

# Or use the existing volume mount in docker-compose.yml
docker-compose up apple-detector
```

## Production Deployment

### 1. Build Production Image
```bash
# Build optimized image
docker build -t apple-detector:prod .

# Run production container
docker run -d \
  --name apple-detector-prod \
  -p 5000:5000 \
  -v $(pwd)/models:/app/models \
  apple-detector:prod
```

### 2. Docker Hub Deployment
```bash
# Tag image
docker tag apple-detector:prod username/apple-detector:latest

# Push to Docker Hub
docker push username/apple-detector:latest

# Pull and run on other machines
docker pull username/apple-detector:latest
docker run -p 5000:5000 username/apple-detector:latest
```

## Performance Notes

- **First run**: May take longer due to TensorFlow Hub model downloads
- **Subsequent runs**: Models are cached in volumes
- **Memory usage**: ~2-4GB RAM for TensorFlow operations
- **Storage**: ~1-2GB for models and dependencies

## Security Considerations

- Container runs with limited privileges
- No sensitive data in image layers
- Models and data stored in mounted volumes
- Network access restricted to necessary ports

## Support

For Docker-specific issues:
1. Check Docker logs: `docker-compose logs`
2. Verify Docker installation: `docker --version`
3. Check system resources: `docker system df`
4. Review container status: `docker ps -a`