# Version history

## 0.0.1 — 2026-12-02

First explicitly versioned build. Earlier historical snapshots had no declared
application version; their history and versionless state remain unchanged.

- Add pinned Python runtime/build dependencies in `dependencies.txt`.
- Add a Python 3 venv and PyInstaller build recipe in `BUILDING.md` and `build.py`.
- Build and track a Linux x86-64 one-file executable with SHA256 and build metadata.
- Preserve and embed third-party license notices accompanying the bundled libraries.
- Add application/build `--version` handling and keep `--config` callers unchanged.
- Explicitly select Paho MQTT's supported version-1 callback API for the existing
  MQTT callback signature with the pinned 2.x dependency.
- Ignore venvs, build work/specs, Python caches, local configs, and runtime logs.
- Document every application/build function in `commented_code_map.md` and expand
  README installation, configuration, commands, flags, and liability text.
