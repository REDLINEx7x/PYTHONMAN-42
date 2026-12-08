#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

uv sync

uv run pyinstaller \
    --noconfirm \
    --clean \
    --onedir \
    --name PacMan \
    --add-data "assets:assets" \
    pac-man.py

cp config.json dist/PacMan/
cp INSTRUCTIONS.txt dist/PacMan/

cd dist

zip -r PacMan.zip PacMan