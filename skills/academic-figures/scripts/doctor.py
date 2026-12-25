"""Check the Python packages and exercise the same browser used by compose.py."""
import argparse
from importlib import import_module, metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = Path(os.getenv("AF_RUNTIME") or "~/.cache/academic-figures/runtime-v1").expanduser().resolve()
PYTHON = RUNTIME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def find_chrome():
    if os.getenv("AF_CHROME"):
        return str(Path(os.environ["AF_CHROME"]).expanduser().absolute())
    if os.name == "nt":
        for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
                if os.getenv(key) and (path := Path(os.environ[key]) / app).is_file():
                    return str(path)
    elif sys.platform == "darwin":
        for app in ("Google Chrome", "Chromium", "Microsoft Edge"):
            for base in (Path("/Applications"), Path.home() / "Applications"):
                if (path := base / f"{app}.app" / "Contents/MacOS" / app).is_file():
                    return str(path)
    else:
        for app in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            if path := shutil.which(app):
                return path
    return None


def node_env():
    """Keep Node's module and browser search paths local to the subprocess."""
    env = os.environ.copy()
    modules = RUNTIME / "node_modules"
    if (modules / "playwright").is_dir():
        env["NODE_PATH"] = os.pathsep.join(filter(None, (str(modules), env.get("NODE_PATH"))))
        env["PLAYWRIGHT_BROWSERS_PATH"] = str(RUNTIME / "browsers")
    if chrome := find_chrome():
        env["AF_CHROME"] = chrome
    return env


BROWSER_TEST = r"""
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({headless: true, executablePath: process.env.AF_CHROME || undefined});
  try {
    const p = await b.newPage({offline: true});
    await p.setContent('<p>PDF test</p>');
    if (!(await p.pdf()).length) throw new Error('Empty PDF');
    const fonts = await p.evaluate(() => {
      const c = document.createElement('canvas').getContext('2d');
      function width(font) {
        c.font = '40px ' + font;
        return c.measureText('\u6d4b\u91cf&iiWWW').width;
      }
      return ['Microsoft YaHei','SimSun','Arial','Times New Roman','Noto Sans CJK SC','PingFang SC']
        .filter(f => width('"' + f + '",monospace') !== width('monospace'));
    });
    console.log('Playwright', require('playwright/package.json').version, 'Chromium', b.version(), 'PDF OK');
    console.log('Font hints (check substitutions in the PDF):', fonts.join(', ') || 'none detected');
  } finally { await b.close(); }
})().catch(e => {console.error(e.message); process.exitCode = 1;});
"""


def check():
    ok = True
    print("Python", sys.version.split()[0], sys.executable)
    for module, distribution in (("quickjs", "quickjs-ng"), ("pymupdf", "PyMuPDF"), ("PIL", "Pillow"),
                                 ("numpy", "numpy"), ("defusedxml", "defusedxml"), ("pptx", "python-pptx")):
        try:
            mod = import_module(module)
            if module == "quickjs":
                ctx = mod.Context()
                ctx.set_memory_limit(64 * 1024**2)
                ctx.set_max_stack_size(600000)
                ctx.set_time_limit(3)
                if ctx.eval("1 + 1") != 2:
                    raise RuntimeError("QuickJS execution failed")
                try:
                    metadata.version(distribution)
                except metadata.PackageNotFoundError:
                    distribution = "quickjs"
            print(distribution, metadata.version(distribution))
        except Exception as exc:
            print("FAIL", module, exc)
            ok = False
    for app in ("soffice", "pdftoppm", "pdffonts"):
        print("Optional", app, shutil.which(app) or "unavailable")
    try:
        env = node_env()
        print("Browser", env.get("AF_CHROME") or "Playwright Chromium", flush=True)
        subprocess.run(["node", "-e", BROWSER_TEST], cwd=HERE, env=env, stdin=subprocess.DEVNULL,
                       check=True, timeout=50, creationflags=NO_WINDOW)
    except subprocess.CalledProcessError:
        ok = False
    except (OSError, subprocess.TimeoutExpired) as exc:
        print("FAIL browser", str(exc)[:220])
        ok = False
    if not ok:
        print("Check AF_CHROME or run python scripts/setup_tools.py", file=sys.stderr)
    return 0 if ok else 1


def main():
    if os.name == "nt":
        # Preserve non-ASCII paths in the output consumed by PowerShell 7.
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", action="store_true", help="print the interpreter path only")
    args = parser.parse_args()
    python = PYTHON if PYTHON.is_file() else Path(sys.executable)
    if args.python:
        print(python)
        return 0
    if python != Path(sys.executable) and Path(sys.prefix).resolve() != RUNTIME / "venv":
        return subprocess.call([python, "-B", __file__], stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
    return check()


if __name__ == "__main__":
    sys.exit(main())
