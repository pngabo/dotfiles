#!/bin/sh
# One-time: unpack the practice project (with its git history) used in every recording.
set -e
cd "$(dirname "$0")"
[ -d demo ] || git clone -q demo.bundle demo
(cd demo && npm install --silent)
echo "demo ready → sensei/demo"
