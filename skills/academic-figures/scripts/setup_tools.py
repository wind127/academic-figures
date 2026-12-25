"""Install Python, Playwright and a headless browser for academic-figures."""
import argparse
import os
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
from doctor import HERE, NO_WINDOW, PYTHON, RUNTIME, find_chrome, node_env

PLAYWRIGHT = "1.58.2"


def install():
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    node = shutil.which("node")
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if sys.version_info < (3, 10) or not node or not npm:
        raise RuntimeError("Use Python 3.10+ with venv, and Node.js 18+ with npm on PATH.")
    version = subprocess.check_output([node, "-v"], text=True, creationflags=NO_WINDOW).strip()
    if int(version.lstrip("v").split(".")[0]) < 18:
        raise RuntimeError("Use Node.js 18+ with npm on PATH.")
    if os.getenv("AF_CHROME") and not os.path.isfile(find_chrome()):
        raise RuntimeError("Set AF_CHROME to a browser executable or unset it for automatic detection.")

    print("Installing into", RUNTIME, flush=True)
    RUNTIME.mkdir(mode=0o700, parents=True, exist_ok=True)
    marker = RUNTIME / ".academic-figures-v1"
    if not marker.is_file():
        if any(RUNTIME.iterdir()):
            raise RuntimeError("Set AF_RUNTIME to a dedicated empty directory.")
        marker.touch(exist_ok=False)

    def run(*args, env=None, cwd=RUNTIME):
        subprocess.run(args, check=True, cwd=cwd, env=env,
                       stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)

    if not PYTHON.is_file():
        run(sys.executable, "-I", "-m", "venv", RUNTIME / "venv")
    pip_env = os.environ.copy()
    pip_env["PIP_CONFIG_FILE"] = os.devnull
    for key in ("PIP_TARGET", "PIP_PREFIX", "PIP_ROOT", "PIP_USER"):
        pip_env.pop(key, None)
    run(PYTHON, "-I", "-X", "utf8", "-m", "pip", "--require-virtualenv", "--disable-pip-version-check",
        "install", "--no-user", "--prefer-binary", "-r", HERE / "requirements.txt", env=pip_env)
    run(npm, "install", "--prefix", ".", "--global=false", "--ignore-scripts", "--no-save", "--prefer-offline",
        "--no-package-lock", "--no-audit", "--no-fund", "--update-notifier=false", f"playwright@{PLAYWRIGHT}")

    env = node_env()
    if not env.get("AF_CHROME"):
        run(node, RUNTIME / "node_modules/playwright/cli.js", "install", "chromium", "--only-shell", env=env)
    # Resolve relative AF_RUNTIME and AF_CHROME from the caller's directory.
    run(PYTHON, "-B", HERE / "doctor.py", cwd=None)
    print("\nReady. From the skill directory:")
    print("python scripts/doctor.py")
    print("PowerShell:  & (python scripts/doctor.py --python) scripts/proof.py --help")
    print('macOS/Linux: "$(python scripts/doctor.py --python)" scripts/proof.py --help')


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    try:
        install()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Setup failed. {exc}")
