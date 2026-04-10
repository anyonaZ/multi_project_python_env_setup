from pathlib import Path
import subprocess
import sys
import os
from datetime import datetime


# =========================================================
# CONFIG
# =========================================================
BASE_DIR = Path.home() / "PROJECTS" / "portfolio_projects"
LOG_FILE = BASE_DIR / "env_setup.log"

PACKAGES = [
    "jupyterlab",
    "notebook",
    "ipykernel",
    "pandas",
    "numpy",
    "matplotlib",
    "seaborn",
    "scikit-learn",
    "scipy",
    "statsmodels",
    "openpyxl",
    "xlrd",
    "plotly",
]

REQUIREMENTS_FILENAME = "requirements.txt"


# =========================================================
# HELPERS
# =========================================================
def log(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_message = f"[{timestamp}] {message}"
    print(full_message)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(full_message + "\n")


def run_command(command, cwd=None):
    log(f"Running: {' '.join(map(str, command))}")
    subprocess.run(command, cwd=cwd, check=True)


def get_venv_python(venv_path: Path) -> Path:
    if os.name == "nt":
        return venv_path / "Scripts" / "python.exe"
    return venv_path / "bin" / "python"


def detect_project_folders(base_dir: Path):
    """
    Detect folders like proj1, proj2, proj3... automatically.
    """
    project_dirs = sorted(
        [
            p for p in base_dir.iterdir()
            if p.is_dir() and p.name.startswith("proj")
        ],
        key=lambda x: x.name
    )
    return project_dirs


def create_venv(project_path: Path) -> Path:
    venv_path = project_path / ".venv"

    if venv_path.exists():
        log(f"[INFO] Virtual environment already exists in {project_path.name}")
    else:
        log(f"[INFO] Creating virtual environment in {project_path.name}")
        run_command([sys.executable, "-m", "venv", str(venv_path)])

    return venv_path


def upgrade_packaging_tools(venv_python: Path):
    log("[INFO] Upgrading pip, setuptools, and wheel")
    run_command([
        str(venv_python), "-m", "pip", "install", "--upgrade",
        "pip", "setuptools", "wheel"
    ])


def install_packages(venv_python: Path):
    log("[INFO] Installing analysis libraries")
    run_command([
        str(venv_python), "-m", "pip", "install", *PACKAGES
    ])


def register_jupyter_kernel(venv_python: Path, project_name: str):
    kernel_name = f"{project_name}_venv"
    display_name = f"Python ({project_name})"

    log(f"[INFO] Registering Jupyter kernel: {display_name}")
    run_command([
        str(venv_python),
        "-m",
        "ipykernel",
        "install",
        "--user",
        "--name",
        kernel_name,
        "--display-name",
        display_name
    ])


def create_requirements_file(project_path: Path):
    requirements_path = project_path / REQUIREMENTS_FILENAME

    if requirements_path.exists():
        log(f"[INFO] requirements.txt already exists in {project_path.name}, skipping overwrite")
        return

    log(f"[INFO] Creating requirements.txt in {project_path.name}")
    with open(requirements_path, "w", encoding="utf-8") as f:
        for package in PACKAGES:
            f.write(package + "\n")


def create_starter_folders(project_path: Path):
    notebooks_dir = project_path / "notebooks"
    data_dir = project_path / "data"
    src_dir = project_path / "src"

    for folder in [notebooks_dir, data_dir, src_dir]:
        folder.mkdir(exist_ok=True)

    log(f"[INFO] Ensured starter folders exist in {project_path.name}: notebooks/, data/, src/")


def create_gitignore(project_path: Path):
    gitignore_path = project_path / ".gitignore"

    if gitignore_path.exists():
        log(f"[INFO] .gitignore already exists in {project_path.name}, skipping overwrite")
        return

    content = """# Virtual environment
.venv/

# Python cache
__pycache__/
*.pyc

# Jupyter
.ipynb_checkpoints/

# Data files (optional - uncomment if needed)
# data/*.csv
# data/*.xlsx

# OS/editor
.DS_Store
.vscode/
"""

    with open(gitignore_path, "w", encoding="utf-8") as f:
        f.write(content)

    log(f"[INFO] Created .gitignore in {project_path.name}")


# =========================================================
# MAIN
# =========================================================
def main():
    if not BASE_DIR.exists():
        raise FileNotFoundError(f"Base directory does not exist: {BASE_DIR}")

    log("=" * 80)
    log("Starting multi-project environment setup")
    log(f"Base directory: {BASE_DIR}")

    project_dirs = detect_project_folders(BASE_DIR)

    if not project_dirs:
        log("[WARNING] No project folders found matching pattern 'proj*'")
        return

    log(f"[INFO] Found {len(project_dirs)} project folder(s): {', '.join(p.name for p in project_dirs)}")

    for project_path in project_dirs:
        log("-" * 80)
        log(f"[INFO] Processing {project_path.name}")

        try:
            create_starter_folders(project_path)
            create_requirements_file(project_path)
            create_gitignore(project_path)

            venv_path = create_venv(project_path)
            venv_python = get_venv_python(venv_path)

            upgrade_packaging_tools(venv_python)
            install_packages(venv_python)
            register_jupyter_kernel(venv_python, project_path.name)

            log(f"[SUCCESS] Finished setting up {project_path.name}")

        except subprocess.CalledProcessError as e:
            log(f"[ERROR] Command failed in {project_path.name} with exit code {e.returncode}")

        except Exception as e:
            log(f"[ERROR] Unexpected error in {project_path.name}: {e}")

    log("=" * 80)
    log("Finished environment setup for all detected projects")


if __name__ == "__main__":
    main()
