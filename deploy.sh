#!/bin/bash
set -euo pipefail

DEPLOY_DIR="${DEPLOY_DIR:-$HOME/bot}"
PM2_APP_NAME="${PM2_APP_NAME:-teacher-bot}"

cd "$DEPLOY_DIR"

echo "Pulling latest changes..."
git fetch origin main
git checkout main
git pull --ff-only origin main

if [ ! -d "$DEPLOY_DIR/venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv "$DEPLOY_DIR/venv"
fi

echo "Installing dependencies..."
"$DEPLOY_DIR/venv/bin/python" -m pip install --upgrade pip
"$DEPLOY_DIR/venv/bin/python" -m pip install -r "$DEPLOY_DIR/requirements_deploy.txt"

echo "Restarting $PM2_APP_NAME..."
pm2 restart "$PM2_APP_NAME" --update-env
pm2 save

echo "Deployment complete."
