#!/usr/bin/env bash
set -euo pipefail

rm -rf build dist
pyinstaller --clean --noconfirm pac-man.spec

cp config.json dist/pac-man/config.json
cp INSTRUCTIONS.txt dist/pac-man/INSTRUCTIONS.txt
cp .itch.toml dist/pac-man/.itch.toml

# N-zippiw dakhil dist/pac-man bach .itch.toml w pac-man y-kouno f root dyal zip
(cd dist/pac-man && zip -r ../pac-man.zip .)

echo "Build ready: dist/pac-man.zip"
