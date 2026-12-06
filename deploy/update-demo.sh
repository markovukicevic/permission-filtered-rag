#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

if [[ $EUID -eq 0 ]]; then
  echo 'Run this script as your SSH user. It uses sudo for Docker.' >&2
  exit 1
fi

exec 9>.git/demo-deploy.lock
flock -n 9 || { echo 'A deployment is already running.' >&2; exit 1; }

if [[ $(git branch --show-current) != main || -n $(git status --porcelain) ]]; then
  echo 'Deployment requires a clean checkout on main.' >&2
  exit 1
fi

sudo docker compose version >/dev/null
git fetch origin main
git merge --ff-only origin/main
target=$(git rev-parse HEAD)
if [[ $target != "$(git rev-parse origin/main)" ]]; then
  echo 'Local main differs from origin/main. Deployment stopped.' >&2
  exit 1
fi

previous_container=$(sudo docker compose ps -q app)
if [[ -n $previous_container ]]; then
  previous_image=$(sudo docker inspect --format '{{.Image}}' "$previous_container")
  sudo docker image tag "$previous_image" permission-filtered-rag:rollback
fi

if ! sudo docker compose up -d --build --no-deps --wait --wait-timeout 90 app; then
  echo 'Deployment failed. Check sudo docker compose logs --tail=50 app.' >&2
  exit 1
fi

if ! curl --fail --silent --show-error --max-time 5 http://127.0.0.1:8000/healthz; then
  echo 'The host health check failed.' >&2
  exit 1
fi

printf '\nDemo deployed at commit %s\n' "$target"
