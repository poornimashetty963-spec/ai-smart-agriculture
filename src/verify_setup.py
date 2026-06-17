import sys
import pkgutil

required = [
    'pandas', 'numpy', 'sklearn', 'cv2', 'flask',
    'fastapi', 'requests', 'torch', 'PIL'
]

installed = {m.name for m in pkgutil.iter_modules()}
print("=" * 50)
print("AI Smart Agriculture - Setup Verification")
print("=" * 50)
print(f"Python: {sys.version}")
print()

all_ok = True
for pkg in required:
    found = any(pkg in mod for mod in installed)
    status = "OK" if found else "MISSING"
    if not found:
        all_ok = False
    print(f"  {pkg:20s} [{status}]")

print()
if all_ok:
    print("All dependencies installed. Setup complete.")
else:
    print("Some dependencies are missing. Check the output above.")
print("=" * 50)
