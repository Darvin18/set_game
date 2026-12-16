from pathlib import Path

project_root = Path(SPECPATH).resolve().parent

analysis = Analysis(
    [str(project_root / "launcher_windows.py")],
    pathex=[str(project_root)],
    datas=[(str(project_root / "frontend"), "frontend")],
)
python_archive = PYZ(analysis.pure)

executable = EXE(
    python_archive,
    analysis.scripts,
    exclude_binaries=True,
    name="SETGame",
    console=True,
    upx=False,
)
bundle = COLLECT(
    executable,
    analysis.binaries,
    analysis.datas,
    name="SETGame",
    upx=False,
)
