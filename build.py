#!/usr/bin/env python3
"""Build and check a Linux executable using the active Python venv."""

import argparse
import ast
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parent
SOURCE_NAME = "Python3-MQTT-To-HomeAssistant.py"


def application_version():
    """Read the source version without importing or executing the application."""
    tree = ast.parse((PROJECT_ROOT / SOURCE_NAME).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__version__"
            for target in node.targets
        ):
            version = ast.literal_eval(node.value)
            if isinstance(version, str):
                return version
    raise ValueError("The application must declare a string __version__.")


def file_sha256(path):
    """Hash source or output bytes for the downloadable build manifest."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(output_dir):
    """Freeze the CLI, verify its informational flags, and write its manifest."""
    if sys.platform != "linux":
        raise ValueError("This build recipe targets Linux; run it on the target Linux system.")
    if sys.prefix == sys.base_prefix:
        raise ValueError("Activate a Python venv and install dependencies.txt first.")
    if not (3, 10) <= sys.version_info[:2] < (3, 16):
        raise ValueError("The pinned build dependencies require Python 3.10 through 3.15.")
    distributions = (
        "paho-mqtt", "pyinstaller", "pyinstaller-hooks-contrib",
        "altgraph", "packaging", "setuptools",
    )
    versions = {name: importlib.metadata.version(name) for name in distributions}
    version = application_version()
    artifact_name = f"Python3-MQTT-To-HomeAssistant-{version}-linux-{platform.machine()}"
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Stage the entry point and upstream notices, never local configs or Git data.
    with tempfile.TemporaryDirectory(prefix="mqtt-homeassistant-build-") as temporary:
        staging = Path(temporary)
        shutil.copyfile(PROJECT_ROOT / SOURCE_NAME, staging / SOURCE_NAME)
        shutil.copytree(PROJECT_ROOT / "licenses", staging / "licenses")
        environment = os.environ.copy()
        environment["PYINSTALLER_CONFIG_DIR"] = str(staging / "cache")
        environment["PYTHONHASHSEED"] = "0"
        subprocess.run(
            [sys.executable, "-m", "PyInstaller", "--onefile", "--clean",
             "--noconfirm", "--noupx", "--name", artifact_name,
             "--add-data", f"{staging / 'licenses'}:licenses",
             "--distpath", str(output_dir), "--workpath", str(staging / "build"),
             "--specpath", str(staging / "spec"), SOURCE_NAME],
            cwd=staging, env=environment, check=True,
        )

    executable = output_dir / artifact_name
    # These flags exit before loading configuration or making MQTT/mail/system calls.
    help_result = subprocess.run(
        [str(executable), "--help"], capture_output=True, text=True, timeout=30, check=True,
    )
    if "--config" not in help_result.stdout or "--version" not in help_result.stdout:
        raise ValueError("Executable help is missing a supported CLI flag.")
    version_result = subprocess.run(
        [str(executable), "--version"], capture_output=True, text=True, timeout=30, check=True,
    )
    if version_result.stdout.strip() != version:
        raise ValueError("Executable version does not match the source version.")

    digest = file_sha256(executable)
    (output_dir / f"{artifact_name}.sha256").write_text(
        f"{digest}  {artifact_name}\n", encoding="utf-8",
    )
    manifest = {
        "version": version,
        "executable": artifact_name,
        "sha256": digest,
        "source": SOURCE_NAME,
        "source_sha256": file_sha256(PROJECT_ROOT / SOURCE_NAME),
        "build_script_sha256": file_sha256(Path(__file__).resolve()),
        "dependencies_file_sha256": file_sha256(PROJECT_ROOT / "dependencies.txt"),
        "python": platform.python_version(),
        "platform": "linux",
        "architecture": platform.machine(),
        "build_host_libc": list(platform.libc_ver()),
        "dependencies": versions,
        "checks": {"help": "passed", "version": "passed"},
        "runtime_requirements": [
            "Compatible Linux architecture and glibc; rebuild locally for older systems.",
            "External configuration supplied with --config.",
            "Configured system mail command only when Mail is enabled.",
        ],
    }
    (output_dir / f"{artifact_name}.build-info.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8",
    )
    print(f"Built and checked {executable.name}")
    print(f"SHA256: {digest}")
    return executable


def main():
    """Expose build help/version and keep build failures visible to the caller."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=application_version())
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_ROOT / "bin",
        help="Directory for the executable, checksum, and build manifest (default: bin/).",
    )
    args = parser.parse_args()
    try:
        build(args.output_dir)
    except (ValueError, importlib.metadata.PackageNotFoundError,
            subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Build failed: {error}\n")


if __name__ == "__main__":
    main()
