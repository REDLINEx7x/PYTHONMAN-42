# pac-man.spec
from PyInstaller.utils.hooks import collect_all

# 1. Jma3 l-package dyal A-Maze-ing (beddel 'mazegen' b smit l-package li 3tawk)
maze_datas, maze_binaries, maze_hiddenimports = collect_all("mazegenerator")

# 2. Ila 3ndek dossier dyal images, sounds, awla fonts (.ttf), zido hna:
# Matalan: [("assets", "assets")]
extra_datas = [("assets", "assets")]
a = Analysis(
    ["pac-man.py"],
    pathex=[],
    binaries=maze_binaries,
    datas=maze_datas + extra_datas,
    hiddenimports=maze_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest"],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="pac-man",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="pac-man",
)
