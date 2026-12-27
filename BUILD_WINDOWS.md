# Building the Windows .exe

## Requirements
- Python 3.10+ (https://python.org) — check "Add to PATH" during install
- Run these commands in the project folder:

```
pip install pygame pyinstaller
pyinstaller --name DragonBallPlatformer --onedir --windowed --add-data "assets;assets" main.py
```

The finished game will be in `dist/DragonBallPlatformer/`.
Double-click `DragonBallPlatformer.exe` to play.

Zip the entire `dist/DragonBallPlatformer/` folder to share it —
the .exe needs the other files in that folder alongside it.

## Controls
| Key          | Action      |
|--------------|-------------|
| ← →          | Move        |
| ↑ / Space    | Jump (x2)   |
| Z            | Ki blast    |
| X            | Melee punch |
| Esc          | Pause       |
