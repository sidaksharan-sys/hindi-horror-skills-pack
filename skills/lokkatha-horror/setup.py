"""Setup check for the lokkatha-horror skill. Run: python setup.py"""
import sys, shutil, subprocess, pathlib
root = pathlib.Path(__file__).parent
ok = True
print("lokkatha-horror setup check")
print(f"Python {sys.version.split()[0]}", "OK" if sys.version_info >= (3, 9) else "NEEDS 3.9+")
ok &= sys.version_info >= (3, 9)
for pkg, mod in (("numpy", "numpy"), ("pillow", "PIL")):
    try:
        __import__(mod); print(f"{pkg}: installed")
    except ImportError:
        print(f"{pkg}: installing...")
        r = subprocess.run([sys.executable, "-m", "pip", "install", pkg], capture_output=True, text=True)
        try:
            __import__(mod); print(f"{pkg}: installed")
        except ImportError:
            ok = False; print(f"{pkg}: FAILED\n{r.stderr[-300:]}")
for tool in ("ffmpeg", "ffprobe"):
    p = shutil.which(tool)
    print(f"{tool}:", p or "NOT FOUND")
    ok &= bool(p)
if not shutil.which("ffmpeg"):
    print("ffmpeg install karo. Windows: winget install Gyan.FFmpeg  (phir terminal restart)")
print("Font:", "OK" if (root / "assets" / "Poppins-Bold.ttf").exists() else "MISSING assets/Poppins-Bold.ttf")
if ok:
    (root / ".setup_ok").write_text("ok"); print("READY")
else:
    print("NOT READY - upar ke FAILED / NOT FOUND items theek karo")
sys.exit(0 if ok else 1)
