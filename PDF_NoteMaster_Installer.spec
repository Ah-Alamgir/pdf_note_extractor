# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [
    ("ui", "ui"),
    ("assets/app_icon.ico", "assets"),
    ("assets/app_icon.png", "assets"),
    ("assets/multilingual_sample.pdf", "assets"),
    ("assets/sample_multilingual.pdf", "assets"),
]
binaries = []
hiddenimports = []

for pkg in ("webview", "pythonnet", "clr_loader"):
    tmp_ret = collect_all(pkg)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "customtkinter",
        "numpy",
        "lxml",
        "psutil",
        "torch",
        "torchvision",
        "scipy",
        "matplotlib",
        "cv2",
        "onnxruntime",
        "numba",
        "sympy",
        "polars",
        "playwright",
        "ultralytics",
        "rembg",
        "skimage",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="PDF_NoteMaster",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=["assets/app_icon.ico"],
    version="version_info.txt",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="PDF_NoteMaster_App",
)
