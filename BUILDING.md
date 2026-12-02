# Build a Linux executable

Run these commands from the project directory on the Linux architecture that will run
the executable. PyInstaller bundles Python and Paho MQTT; it does not cross-compile
Windows or ARM executables from an x86-64 Linux host.

## 1. Create a Python 3 venv

Use Python 3.10 through 3.15 for the pinned dependencies. The supplied
build was tested with Python 3.14.4 on Linux x86-64. Python, venv/ensurepip support,
and the system tools used by PyInstaller must be available on the build machine.
On Debian/Ubuntu, the distribution's `python3`, `python3-venv`, and `binutils`
packages provide these prerequisites. Install those with your normal package manager
if they are missing.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r dependencies.txt
python -m pip check
```

`dependencies.txt` pins the runtime dependency (`paho-mqtt`), PyInstaller, and its
resolved common build dependencies. The optional system `mail` program is an OS
dependency; pip and PyInstaller do not install or configure a mail server.

## 2. Build and check

```bash
python build.py --help
python build.py --version
python build.py
```

The build command uses the active venv, copies the entry-point source and upstream license notices into a
temporary directory, and runs PyInstaller with `--onefile --clean --noconfirm
--noupx`. Build work, the generated spec, and PyInstaller's cache are temporary and
removed when the build finishes. Local configurations, credentials, logs, Git
history, and the venv are never bundled.

The executable is accepted only after its `--help` and `--version` checks pass.
Third-party notices from `licenses/` are included in the executable as data;
retain the corresponding system-library notices if rebuilding on another system.
For x86-64, version 0.0.1 produces:

```text
bin/Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64
bin/Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64.sha256
bin/Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64.build-info.json
```

The manifest records source/build-script/dependency-file hashes, package versions,
architecture, and the build host's glibc version without a username or home path.
Use `python build.py --output-dir DIRECTORY` for another destination. Keep the
default `bin/` files when committing a downloadable executable to a branch.

```bash
cd bin
sha256sum -c Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64.sha256
./Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64 --help
./Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64 --version
cd ..
deactivate
```

## 3. Run with an external config

The executable does not need the build venv or a separate Python installation.
It still needs a compatible Linux system, a configured MQTT broker, and a real
configuration file. Keep that file outside Git:

```bash
cp Message-Example.cfg Message.cfg
# Edit Message.cfg: set the broker/port/user/password and review every option.
./bin/Python3-MQTT-To-HomeAssistant-0.0.1-linux-x86_64 --config Message.cfg
```

For an initial safe configuration, set `Mail=No`, `LogDestination=No`, and
`SystemAction=No`. Enable mail/logs only after configuring their destinations.
`SystemAction` executes a shell command; leave it disabled unless you explicitly
intend that action. A normal run publishes retained MQTT messages.

## Compatibility and source hygiene

The checked-in binary was built on Linux x86-64 with glibc 2.43. It is not a
universal Linux binary: older distributions, other architectures, and non-glibc
systems have not been verified. Rebuild on the oldest compatible target system
you need to support. `bin/*.build-info.json` identifies the actual build environment.

`.gitignore` excludes `.venv/`, `venv/`, `env/`, `.python-venv/`, `build/`, `dist/`,
generated specs, Python caches, logs, and the local `Message.cfg`/`*.local.cfg`
configuration files. The finished executable, checksum, and manifest in `bin/`
are intentionally tracked. Check `git status --short` before uploading.

See the [PyInstaller usage documentation](https://pyinstaller.org/en/stable/usage.html)
and [Linux compatibility notes](https://pyinstaller.org/en/stable/usage.html#making-gnu-linux-apps-forward-compatible)
for the native-platform and system-library limitations.
