#!/bin/bash
# Script to build and push Docker image to Docker Hub

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🐳 Docker Build and Push Script${NC}"
echo "=================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Get Docker Hub username
if [ -z "$1" ]; then
    read -p "Enter your Docker Hub username: " DOCKER_USERNAME
else
    DOCKER_USERNAME=$1
fi

if [ -z "$DOCKER_USERNAME" ]; then
    echo -e "${RED}❌ Docker Hub username is required${NC}"
    exit 1
fi

# Image name
IMAGE_NAME="ecoinnovator-solar-detection"
FULL_IMAGE_NAME="${DOCKER_USERNAME}/${IMAGE_NAME}"

echo -e "${YELLOW}📦 Building Docker image...${NC}"
echo "Image: ${FULL_IMAGE_NAME}:latest"
echo ""

# Build the image
docker build -t "${FULL_IMAGE_NAME}:latest" .

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Build successful!${NC}"
else
    echo -e "${RED}❌ Build failed${NC}"
    exit 1
fi

# Ask if user wants to push
read -p "Do you want to push to Docker Hub? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}🔐 Logging in to Docker Hub...${NC}"
    docker login
    
    if [ $? -eq 0 ]; then
        echo -e "${YELLOW}📤 Pushing image to Docker Hub...${NC}"
        docker push "${FULL_IMAGE_NAME}:latest"
        
        if [ $? -eq 0 ]; then
            echo ""
            echo -e "${GREEN}✅ Successfully pushed to Docker Hub!${NC}"
            echo ""
            echo "Your image is now available at:"
            echo -e "${GREEN}https://hub.docker.com/r/${DOCKER_USERNAME}/${IMAGE_NAME}${NC}"
            echo ""
            echo "Others can pull it with:"
            echo -e "${YELLOW}docker pull ${FULL_IMAGE_NAME}:latest${NC}"
        else
            echo -e "${RED}❌ Push failed${NC}"
            exit 1
        fi
    else
        echo -e "${RED}❌ Docker login failed${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}⏭️  Skipping push. Image built locally.${NC}"
    echo ""
    echo "To push later, run:"
    echo -e "${YELLOW}docker push ${FULL_IMAGE_NAME}:latest${NC}"
fi

echo ""
echo -e "${GREEN}✨ Done!${NC}"

