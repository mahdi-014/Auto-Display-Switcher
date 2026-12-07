# Auto Display Switcher

A lightweight, silent Windows background utility written in Python that automatically switches display projection modes when your laptop switches between **AC power** and **battery**.

---

## How It Works

`auto_display_switcher.py` uses Windows' built-in `kernel32.dll` (`GetSystemPowerStatus`) and `DisplaySwitch.exe` via `pythonw.exe`:

| Power Source (`ACLineStatus`) | Display Command Executed | Windows Display Mode |
| :--- | :--- | :--- |
| `1` (AC / Charger connected) | `DisplaySwitch.exe /extend` | **Extend** |
| `0` (On battery) | `DisplaySwitch.exe /internal` | **PC screen only** |
| `255` (Unknown) | Ignored | Unchanged |

### Key Behavior & Design
- **Windowless Background Execution:** Runs via `pythonw.exe` with `CREATE_NO_WINDOW` and `DEVNULL` stdio—no console window flashes and no tray clutter appears.
- **Debounce & Polling:** Polls power status every **0.25 s** and waits **0.40 s** after a power change before calling `DisplaySwitch.exe` (with a **3.0 s** timeout).
- **Single-Instance Protection:** Uses a named Win32 mutex (`Local\AutoDisplaySwitcher`) so only one instance can run at a time.
- **Manual Projection Preserved:** Tracks `last_applied_mode` in memory; if you manually press `Win + P` while staying on the same power source, it will not override your choice until the next AC/battery transition.
- **Smart App Control Compatible:** Because it executes via an officially signed Python installation (`pythonw.exe`) and Windows' native `DisplaySwitch.exe` without compiling any unsigned `.exe` or `.dll`, Windows Smart App Control and Code Integrity remain fully enabled and do not block it.

---

## Requirements

- **OS:** Windows 10 or Windows 11
- **Python:** Python 3 installed from [python.org](https://www.python.org/downloads/windows/) (provides digitally signed `pythonw.exe`)

---

## Complete Setup Guide (Future Reuse on Any Windows PC)

### 1. Download / Clone the Repository

Clone directly into a permanent folder (for example, `D:\AutoDisplaySwitcher`):

```powershell
git clone https://github.com/mahdi-014/Auto-Display-Switcher.git D:\AutoDisplaySwitcher
```

*(Or download the repository ZIP from GitHub and extract it to `D:\AutoDisplaySwitcher`.)*

### 2. Install Automatic Startup & Run Now

Open `D:\AutoDisplaySwitcher` and double-click **`install.bat`** (or run it from Command Prompt / PowerShell):

```cmd
D:\AutoDisplaySwitcher\install.bat
```

What `install.bat` does automatically:
1. Locates your installed `pythonw.exe` (skipping the 0-byte Windows Store `WindowsApps` alias).
2. Creates a Windows Startup shortcut at:
   `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\AutoDisplaySwitcher.lnk`
   pointing to `"<path-to>\pythonw.exe" "D:\AutoDisplaySwitcher\auto_display_switcher.py"`.
3. Immediately starts `auto_display_switcher.py` silently in the background.

### 3. Run Once Without Modifying Startup

If you want to start it for the current session without adding a Startup shortcut:

```cmd
D:\AutoDisplaySwitcher\install.bat /run
```

---

## Verification & Testing

1. **Check that it is running in the background:**
   ```powershell
   Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe'" |
     Where-Object { $_.CommandLine -like "*auto_display_switcher.py*" } |
     Select-Object ProcessId, CommandLine, CreationDate
   ```
2. **Test power switching:**
   - Plug in your laptop charger with an external monitor connected → Windows switches to **Extend**.
   - Unplug the charger → Windows switches to **PC screen only**.
3. **Verify Startup shortcut exists:**
   ```powershell
   Test-Path "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\AutoDisplaySwitcher.lnk"
   ```

---

## Uninstallation

To stop the background process and remove automatic startup:

```cmd
D:\AutoDisplaySwitcher\uninstall.bat
```

This deletes `AutoDisplaySwitcher.lnk` from your Startup folder and terminates the running `pythonw.exe` (`auto_display_switcher.py`) process. You can then delete the `D:\AutoDisplaySwitcher` folder if desired.

---

## Troubleshooting

- **`ERROR: Python 3 (pythonw.exe) not found` when running `install.bat`:**
  Install Python 3 from [python.org](https://www.python.org/downloads/windows/) (avoid relying only on the Microsoft Store stub) and run `install.bat` again.
- **Display does not switch when plugging/unplugging:**
  Confirm `pythonw.exe` (`auto_display_switcher.py`) is running using the PowerShell command above, and verify `Win + P` works manually with your monitor cable/dock.
- **Moved the `D:\AutoDisplaySwitcher` folder to a new location:**
  Re-run `install.bat` from the new folder so `AutoDisplaySwitcher.lnk` updates to the new path.

---

## Repository Structure

```text
AutoDisplaySwitcher/
├── auto_display_switcher.py   # Background power-monitor & DisplaySwitch runner
├── install.bat                # Portable Python detector, Startup shortcut installer & launcher
├── uninstall.bat              # Removes Startup shortcut and stops running process
├── README.md                  # Full setup, usage & recovery documentation
├── LICENSE                    # MIT License
└── .gitignore                 # Ignores Python cache, logs & editor metadata
```

---

## License

MIT License — see [LICENSE](LICENSE).
