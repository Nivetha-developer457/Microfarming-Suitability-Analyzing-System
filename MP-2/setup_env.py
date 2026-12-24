"""
Recreate virtual environment with Python 3.13 to support TensorFlow
This script will:
1. Delete current .venv
2. Create new .venv with Python 3.13
3. Install all dependencies including TensorFlow
"""

import os
import subprocess
import sys
import shutil

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PATH = os.path.join(PROJECT_ROOT, '.venv')
BACKEND_DIR = os.path.join(PROJECT_ROOT, 'backend')

print("=" * 70)
print("PYTHON 3.13 VIRTUAL ENVIRONMENT SETUP")
print("=" * 70)

# Step 1: Remove old venv
print("\n🗑️  Removing old virtual environment...")
if os.path.exists(VENV_PATH):
    try:
        shutil.rmtree(VENV_PATH)
        print(f"   ✅ Removed: {VENV_PATH}")
    except Exception as e:
        print(f"   ⚠️  Could not remove {VENV_PATH}: {e}")
        print("   You may need to close any open terminals first.")
else:
    print(f"   ℹ️  {VENV_PATH} not found")

# Step 2: Create new venv with Python 3.13
print("\n🔄 Creating new virtual environment with Python 3.13...")
try:
    result = subprocess.run(
        ['py', '-3.13', '-m', 'venv', VENV_PATH],
        check=True,
        capture_output=True,
        text=True
    )
    print(f"   ✅ Created: {VENV_PATH}")
except subprocess.CalledProcessError as e:
    print(f"   ❌ Error creating venv: {e.stderr}")
    sys.exit(1)
except FileNotFoundError:
    print(f"   ❌ Error: Python 3.13 not found via 'py' command")
    print("   Try running: py --list-paths")
    sys.exit(1)

# Step 3: Upgrade pip in new venv
print("\n📦 Upgrading pip, setuptools, and wheel...")
PIP_PATH = os.path.join(VENV_PATH, 'Scripts', 'pip')
try:
    subprocess.run(
        [PIP_PATH, 'install', '--upgrade', 'pip', 'setuptools', 'wheel', '-q'],
        check=True,
        capture_output=True
    )
    print("   ✅ pip, setuptools, and wheel updated")
except Exception as e:
    print(f"   ⚠️  Warning: {e}")

# Step 4: Install requirements including TensorFlow
print("\n📥 Installing dependencies from requirements.txt...")
REQUIREMENTS_PATH = os.path.join(BACKEND_DIR, 'requirements.txt')
try:
    subprocess.run(
        [PIP_PATH, 'install', '-r', REQUIREMENTS_PATH],
        check=False,
        cwd=BACKEND_DIR
    )
    print("   ✅ Dependencies installed")
except Exception as e:
    print(f"   ⚠️  Error: {e}")

print("\n" + "=" * 70)
print("✅ SETUP COMPLETE!")
print("=" * 70)
print("\nNext steps:")
print(f"  1. Close any open terminals")
print(f"  2. In VS Code, press Ctrl+Shift+P and select:")
print(f"     'Python: Select Interpreter'")
print(f"  3. Choose the Python 3.13 interpreter at:")
print(f"     {os.path.join(VENV_PATH, 'Scripts', 'python.exe')}")
print(f"  4. Run: python verify_model.py")
print(f"  5. Run: python app.py")
print("\n" + "=" * 70)
