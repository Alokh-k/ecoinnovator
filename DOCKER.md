# Docker Setup for EcoInnovators Solar Panel Detection

This guide explains how to build, run, and push the Docker image to Docker Hub.

## Prerequisites

- Docker installed ([Get Docker](https://docs.docker.com/get-docker/))
- Docker Hub account ([Sign up](https://hub.docker.com/signup))
- Google Gemini API key ([Get FREE key](https://aistudio.google.com/app/apikey))

## Quick Start

### 1. Build the Docker Image

```bash
docker build -t your-dockerhub-username/ecoinnovator-solar-detection:latest .
```

Replace `your-dockerhub-username` with your Docker Hub username.

**Example:**
```bash
docker build -t alokhk/ecoinnovator-solar-detection:latest .
```

### 2. Test the Image Locally

```bash
# Create input and output directories
mkdir -p input output

# Place your Excel file in input directory
cp sample_input.xlsx input/

# Run the container
docker run --rm \
  -e GEMINI_API_KEY=your-api-key-here \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-dockerhub-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

### 3. Push to Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag the image (if not already tagged)
docker tag your-dockerhub-username/ecoinnovator-solar-detection:latest your-dockerhub-username/ecoinnovator-solar-detection:latest

# Push to Docker Hub
docker push your-dockerhub-username/ecoinnovator-solar-detection:latest
```

## Using Docker Compose

### 1. Create .env file

```bash
echo "GEMINI_API_KEY=your-actual-api-key-here" > .env
```

### 2. Prepare Input File

```bash
mkdir -p input
cp sample_input.xlsx input/
```

### 3. Run with Docker Compose

```bash
docker-compose up
```

Results will be in the `output/` directory.

## Detailed Instructions

### Building the Image

```bash
# Basic build
docker build -t ecoinnovator-solar-detection .

# Build with specific tag
docker build -t your-username/ecoinnovator-solar-detection:v1.0 .

# Build with no cache (fresh build)
docker build --no-cache -t your-username/ecoinnovator-solar-detection:latest .
```

### Running the Container

**Basic run:**
```bash
docker run --rm \
  -e GEMINI_API_KEY=your-api-key \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

**With custom input/output:**
```bash
docker run --rm \
  -e GEMINI_API_KEY=your-api-key \
  -v /path/to/your/input:/app/input:ro \
  -v /path/to/your/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/your_file.xlsx --output /app/output
```

**With max samples limit:**
```bash
docker run --rm \
  -e GEMINI_API_KEY=your-api-key \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output --max-samples 5
```

### Pushing to Docker Hub

1. **Login to Docker Hub:**
   ```bash
   docker login
   ```
   Enter your Docker Hub username and password.

2. **Tag your image:**
   ```bash
   docker tag ecoinnovator-solar-detection your-username/ecoinnovator-solar-detection:latest
   ```

3. **Push the image:**
   ```bash
   docker push your-username/ecoinnovator-solar-detection:latest
   ```

4. **Push with version tag:**
   ```bash
   docker tag ecoinnovator-solar-detection your-username/ecoinnovator-solar-detection:v1.0
   docker push your-username/ecoinnovator-solar-detection:v1.0
   ```

### Pulling and Using from Docker Hub

Once pushed, others can use your image:

```bash
# Pull the image
docker pull your-username/ecoinnovator-solar-detection:latest

# Run it
docker run --rm \
  -e GEMINI_API_KEY=their-api-key \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

## Docker Hub Repository Setup

1. **Create Repository on Docker Hub:**
   - Go to https://hub.docker.com/
   - Click "Create Repository"
   - Name: `ecoinnovator-solar-detection` (or your preferred name)
   - Visibility: Public or Private
   - Description: "EcoInnovators Ideathon 2026 - AI-Powered Rooftop PV Detection"

2. **Add Description:**
   ```
   EcoInnovators Ideathon 2026 - AI-Powered Rooftop PV Detection
   
   Automatically detects rooftop solar panel installations from satellite imagery.
   
   Usage:
   docker run --rm \
     -e GEMINI_API_KEY=your-key \
     -v $(pwd)/input:/app/input:ro \
     -v $(pwd)/output:/app/output \
     your-username/ecoinnovator-solar-detection:latest \
     python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
   ```

## Environment Variables

- `GEMINI_API_KEY` (required): Your Google Gemini API key
- `LOG_LEVEL` (optional): Logging level (default: INFO)

## Volume Mounts

- `/app/input`: Read-only mount for input Excel files
- `/app/output`: Write mount for results

## Image Size Optimization

The image includes:
- Python 3.10 slim base (~45MB)
- System dependencies for geospatial libraries (~50MB)
- Python packages (~200MB)
- **Total: ~300MB**

## Troubleshooting

### Build fails with geospatial libraries
**Solution:** The Dockerfile includes all necessary system dependencies. If issues persist, ensure you're using the latest base image.

### Permission denied on output directory
**Solution:** Ensure the output directory is writable:
```bash
chmod 777 output/
```

### API key not working
**Solution:** Verify the environment variable is set correctly:
```bash
docker run --rm -e GEMINI_API_KEY=your-key your-image env | grep GEMINI
```

### Input file not found
**Solution:** Check the volume mount path:
```bash
docker run --rm -v $(pwd)/input:/app/input:ro your-image ls -la /app/input
```

## Example Docker Hub Link

Once pushed, your image will be available at:
```
https://hub.docker.com/r/your-username/ecoinnovator-solar-detection
```

Users can pull it with:
```bash
docker pull your-username/ecoinnovator-solar-detection:latest
```

## CI/CD Integration

You can automate building and pushing using GitHub Actions or similar. Example workflow:

```yaml
name: Build and Push Docker Image

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build and push
        uses: docker/build-push-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
          repository: your-username/ecoinnovator-solar-detection
          tags: latest
```

---

**Ready to deploy!** Build, test, and push your image to Docker Hub. 🚀

