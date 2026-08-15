#!/usr/bin/env bash
set -euo pipefail
curl --fail http://localhost:8000/health
curl --fail http://localhost:8000/ready
curl --fail 'http://localhost:8000/recommendations/user-1?k=10'
