#!/bin/bash
set -e
cd "$(dirname "$0")"

python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --name tradeia_desktop src/trade_model/desktop.py

echo "Build completo: dist/tradeia_desktop"