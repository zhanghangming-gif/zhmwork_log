#!/usr/bin/env bash
# Cleanup leftover Gazebo and related processes safely
# Usage: sudo bash scripts/cleanup_gazebo.sh  (sudo only if some processes belong to other users)
set -euo pipefail

echo "Listing Gazebo-related processes..."
ps aux | grep -E 'gzserver|gzclient|spawn_entity|gzweb' | grep -v grep || true

echo
read -p "Kill these processes? [y/N] " ans
if [[ "$ans" != "y" && "$ans" != "Y" ]]; then
  echo "Aborted by user"
  exit 0
fi

# Kill processes by name (only if present)
pkill -f gzserver || true
pkill -f gzclient || true
pkill -f spawn_entity.py || true
pkill -f gzweb || true
pkill -f auto_avoid.py || true
pkill -f teleop_keyboard.py || true

sleep 1

echo "Verifying no Gazebo processes remain..."
ps aux | grep -E 'gzserver|gzclient|spawn_entity|gzweb' | grep -v grep || echo "No remaining Gazebo processes"

# Check port 11345 (Gazebo master)
echo
echo "Checking port 11345 (Gazebo master)..."
if ss -ltnp | grep 11345; then
  echo "Port 11345 still in use. You may need to kill the owning PID manually." >&2
  ss -ltnp | grep 11345 || true
else
  echo "Port 11345 is free."
fi

echo "Cleanup done."