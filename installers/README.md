# PartyGrid one-command LAN hosting

Use the public website for online private rooms and browser Local Play without installing anything: https://partygrid.onrender.com/

These optional installers are for hosting the game server on your own device, including a local network without internet after setup. No Python packages beyond the standard library are needed for LAN mode.

## Android (Termux)

Install [official Termux](https://f-droid.org/packages/com.termux/) once. Paste this into Termux:

```sh
pkg install -y curl && curl -fsSL https://raw.githubusercontent.com/Samandar962571/partygrid/main/installers/install-termux.sh -o "$TMPDIR/partygrid-setup.sh" && bash "$TMPDIR/partygrid-setup.sh"
```

Setup installs missing Git and Python packages, clones the public repository and adds the command. No GitHub account, root or file manager permission required. Open a fresh Termux session afterwards. Keep Termux running during matches; Android battery management may stop it in the background.

## Windows (CMD)

Requires a supported Windows 10/11 PC with PowerShell and WinGet (Microsoft App Installer). Paste this into CMD, not PowerShell:

```bat
curl.exe -fsSL https://raw.githubusercontent.com/Samandar962571/partygrid/main/installers/install-windows.ps1 -o "%TEMP%\partygrid-setup.ps1" && powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\partygrid-setup.ps1"
```

Git/Python are installed via WinGet only if missing. Normal Windows installation or permission prompts may appear. If WinGet is unavailable, install [Git](https://git-scm.com/download/win) and [Python 3.10+](https://www.python.org/downloads/windows/) first. The execution-policy option applies only to the installer process; it does not change your system policy. Open a new CMD after setup; if needed, sign out/in to refresh the user PATH. No firewall rules are added by the installer; if prompted, allow Python only on a trusted Private network.

## Play and maintain (both platforms)

```sh
partygrid
```

Type again to stop. Join from the host at http://127.0.0.1:8765/ or from other devices over the same trusted Wi-Fi using the host's IP shown by the command. The launcher refuses to stop an unrelated process using port 8765.

- `partygrid status`: check whether this local host is running.
- `partygrid update`: fetch the latest main branch (stop first, internet needed).
- `partygrid logs`: view local server logs.
- `partygrid start` / `partygrid stop`: explicit alternatives to toggle.
- An ongoing match needs the host device awake and connected to the same network.
- Local LAN server has HTTP, not internet hosting. Do not expose port 8765 publicly. Online friends use the Render-hosted site.

Source: [Android installer](install-termux.sh), [Windows installer](install-windows.ps1), [shared launcher](launcher.py). You can review the source before running it. The initial download needs internet, but subsequent start/stop does not.
