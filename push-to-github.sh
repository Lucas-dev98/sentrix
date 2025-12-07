#!/bin/bash

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 SENTRIX Platform - Push to GitHub${NC}\n"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo -e "${RED}❌ Git not initialized${NC}"
    exit 1
fi

# Get current branch
BRANCH=$(git rev-parse --abbrev-ref HEAD)
echo -e "${GREEN}📍 Current branch: ${BLUE}$BRANCH${NC}"

# Show unpushed commits
echo -e "\n${GREEN}📊 Commits to push:${NC}"
git log origin/$BRANCH..$BRANCH --oneline || echo "No commits to push"

# Show status
echo -e "\n${GREEN}📋 Repository status:${NC}"
git status --short || echo "Clean"

# Confirm push
echo -e "\n${BLUE}Ready to push? (y/n)${NC}"
read -r CONFIRM

if [ "$CONFIRM" != "y" ]; then
    echo -e "${RED}Cancelled${NC}"
    exit 0
fi

# Push
echo -e "\n${BLUE}⬆️  Pushing to GitHub...${NC}"
git push -u origin $BRANCH

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}✅ Successfully pushed to GitHub!${NC}"
    echo -e "${GREEN}📦 Repository: https://github.com/Lucas-dev98/sentrix${NC}"
    echo -e "${GREEN}🌿 Branch: https://github.com/Lucas-dev98/sentrix/tree/$BRANCH${NC}"
else
    echo -e "\n${RED}❌ Push failed${NC}"
    exit 1
fi
