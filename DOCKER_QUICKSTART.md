# Docker Quick Start - Build & Push to Docker Hub

## 🚀 Fastest Way (Using Script)

```bash
# Make script executable (if not already)
chmod +x docker-build-push.sh

# Run the script
./docker-build-push.sh your-dockerhub-username
```

The script will:
1. ✅ Build the Docker image
2. ✅ Ask if you want to push to Docker Hub
3. ✅ Login and push automatically
4. ✅ Show you the Docker Hub link

## 📝 Manual Steps

### 1. Build the Image

```bash
docker build -t your-username/ecoinnovator-solar-detection:latest .
```

**Example:**
```bash
docker build -t alokhk/ecoinnovator-solar-detection:latest .
```

### 2. Test Locally (Optional)

```bash
# Create directories
mkdir -p input output

# Copy your input file
cp sample_input.xlsx input/

# Run the container
docker run --rm \
  -e GEMINI_API_KEY=your-api-key-here \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

### 3. Login to Docker Hub

```bash
docker login
```

Enter your Docker Hub username and password.

### 4. Push to Docker Hub

```bash
docker push your-username/ecoinnovator-solar-detection:latest
```

## ✅ Done!

Your image is now available at:
```
https://hub.docker.com/r/your-username/ecoinnovator-solar-detection
```

## 📥 Others Can Use Your Image

```bash
docker pull your-username/ecoinnovator-solar-detection:latest

docker run --rm \
  -e GEMINI_API_KEY=their-api-key \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  your-username/ecoinnovator-solar-detection:latest \
  python inference_pipeline.py --input /app/input/sample_input.xlsx --output /app/output
```

## 🔗 Share Your Docker Hub Link

Once pushed, share this link:
```
https://hub.docker.com/r/your-username/ecoinnovator-solar-detection
```

---

**That's it!** Your Docker image is ready for distribution. 🎉

