"""
Build setup 'cx_freeze'
Executable can be found in the build file
Compile build using : python setup.py build
"""
from cx_Freeze import setup, Executable
import sys

build_exe_options = {
    "packages": [
        "os", "sys", "csv", "json", "yaml", "subprocess", 
        "threading", "multiprocessing", "collections", "pathlib", 
        "unittest", "tempfile", "shutil", "ast", "PyQt5", "pymermaider"
    ],
    "includes": ["core", "core.UI", "core.Quiz", "core.Services", "core.Word"],
    "include_files": [
        ("data/", "data/"),
        ("diagram/", "diagram/"),
        ("docs/", "docs/"),
        ("test/", "test/")
    ],
    "excludes": ["PyQt5.QtQml"],
    "zip_include_packages": "*",
    "zip_exclude_packages": [],
    "include_msvcr": True
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="CNES_APP",
    version="1.0",
    description="CNES Application",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base=base,
            target_name="CNES_APP.exe",   # .exe name
            icon="data/CNES_LOGO.ico",    # ico file
            shortcut_name="CNES APP",     # Name for shortcuts
            shortcut_dir="DesktopFolder"  # Create desktop shortcut
        )
    ]
)
