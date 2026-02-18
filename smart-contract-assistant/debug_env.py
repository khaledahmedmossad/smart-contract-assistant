import sys
import importlib.metadata

def check_package(package_name):
    try:
        version = importlib.metadata.version(package_name)
        print(f"✅ {package_name} is installed. Version: {version}")
        return True
    except importlib.metadata.PackageNotFoundError:
        print(f"❌ {package_name} is NOT installed.")
        return False

print("--- Environment Debug Info ---")
print(f"Python Executable: {sys.executable}")
print(f"Python Version: {sys.version}")

packages = [
    "langchain",
    "langchain-community",
    "langchain-core",
    "langchain-google-genai",
    "faiss-cpu",
    "numpy"
]

all_installed = True
for pkg in packages:
    if not check_package(pkg):
        all_installed = False

print("------------------------------")

if not all_installed:
    print("WARNING: Some packages are missing.")
    sys.exit(1)
else:
    print("All key packages appear to be installed.")
