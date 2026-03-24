#!/usr/bin/env bash
set -euo pipefail

# --- Configuration ---
IMAGE="${1:-my-fastapi-image:latest}"     # Docker image name (arg 1)
shift 1 2>/dev/null || true

# Parse remaining arguments
TARGET_DIR="envs"
PORT="8000"

# Process arguments and warn about environment variables
while [[ $# -gt 0 ]]; do
    case "$1" in
        *=*)
            # It's an environment variable (contains =)
            echo "WARNING: Environment variable '$1' will be ignored."
            echo "         Configuration is controlled by 'configure.yaml'."
            echo "         Please modify 'configure.yaml' to change configuration parameters."
            echo
            shift
            ;;
        *)
            # It's a positional argument
            if [[ -z "${TARGET_DIR_SET:-}" ]]; then
                TARGET_DIR="$1"
                TARGET_DIR_SET=1
            elif [[ -z "${PORT_SET:-}" ]]; then
                PORT="$1"
                PORT_SET=1
            fi
            shift
            ;;
    esac
done

CONTAINER_PATH="/app/src/envs"            # Path inside container to extract/mount
CORE_TARGET_DIR="$HOME/core"              # Local directory for core files
CORE_CONTAINER_PATH="/app/src/core"       # Path to core files in container

# --- Step 1: Extract files from image ---
echo ">>> Creating temporary container from $IMAGE"
CID=$(docker create "$IMAGE")

echo ">>> Copying $CONTAINER_PATH to ./$TARGET_DIR"
# Remove directory with sudo if it exists and has permission issues
if [ -d "./$TARGET_DIR" ]; then
    rm -rf "./$TARGET_DIR" 2>/dev/null || sudo rm -rf "./$TARGET_DIR"
fi
docker cp "$CID:$CONTAINER_PATH" "./$TARGET_DIR"
# Fix ownership to current user
sudo chown -R $(id -u):$(id -g) "./$TARGET_DIR"

# --- Step 1b: Extract /app/src/core to ~/core ---
echo ">>> Copying $CORE_CONTAINER_PATH to $CORE_TARGET_DIR"
# Remove directory with sudo if it exists and has permission issues
if [ -d "$CORE_TARGET_DIR" ]; then
    rm -rf "$CORE_TARGET_DIR" 2>/dev/null || sudo rm -rf "$CORE_TARGET_DIR"
fi
docker cp "$CID:$CORE_CONTAINER_PATH" "$CORE_TARGET_DIR"
# Fix ownership to current user
sudo chown -R $(id -u):$(id -g) "$CORE_TARGET_DIR"

# --- Remove temporary container AFTER all copies are done ---
echo ">>> Removing temporary container"
docker rm "$CID" >/dev/null

# --- Step 2: Read original CMD and clean it for Bash ---
ORIG_CMD=$(docker inspect --format='{{.Config.Cmd}}' "$IMAGE")
# Remove brackets, quotes, and commas
ORIG_CMD_CLEAN=$(echo "$ORIG_CMD" | sed 's/[][]//g' | sed 's/"//g' | tr ',' ' ')
echo ">>> Original CMD: $ORIG_CMD_CLEAN"
echo ">>> Using target directory: $TARGET_DIR"
echo ">>> Using port: $PORT"
echo ">>> Configuration managed by: configure.yaml"

echo ">>> Starting container with --reload watching $CONTAINER_PATH"
echo

# --- Step 3: Run container with mounted code and auto-reload ---
docker run -it --rm \
  -v "$(pwd)/$TARGET_DIR:$CONTAINER_PATH" \
  -v "$CORE_TARGET_DIR:/app/src/core" \
  -w /app \
  -p "$PORT:$PORT" \
  "$IMAGE" \
  $ORIG_CMD_CLEAN --reload --reload-dir "$CONTAINER_PATH" --reload-include "*/configure.yaml"