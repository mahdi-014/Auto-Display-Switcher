import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import time


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", wintypes.BYTE),
        ("BatteryFlag", wintypes.BYTE),
        ("BatteryLifePercent", wintypes.BYTE),
        ("SystemStatusFlag", wintypes.BYTE),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
kernel32.CreateMutexW.restype = wintypes.HANDLE

kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL

kernel32.GetSystemPowerStatus.argtypes = [ctypes.POINTER(SYSTEM_POWER_STATUS)]
kernel32.GetSystemPowerStatus.restype = wintypes.BOOL

ERROR_ALREADY_EXISTS = 183
CREATE_NO_WINDOW = 0x08000000
POLL_INTERVAL_SEC = 0.25
DEBOUNCE_SEC = 0.40


def run_display_switch(argument: str) -> bool:
    exe = os.path.join(
        os.environ.get("WINDIR", r"C:\Windows"),
        "System32",
        "DisplaySwitch.exe",
    )
    try:
        completed = subprocess.run(
            [exe, argument],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
            timeout=3.0,
            check=False,
        )
        return completed.returncode == 0
    except subprocess.SubprocessError:
        return False
    except OSError:
        return False


def monitor_power() -> None:
    previous_ac = None
    change_time = 0.0
    last_applied_mode = ""
    power = SYSTEM_POWER_STATUS()

    while True:
        try:
            if kernel32.GetSystemPowerStatus(ctypes.byref(power)):
                ac = power.ACLineStatus
                if ac == 255:
                    time.sleep(POLL_INTERVAL_SEC)
                    continue

                now = time.monotonic()
                if previous_ac != ac:
                    previous_ac = ac
                    change_time = now

                if (now - change_time) >= DEBOUNCE_SEC:
                    if ac == 1 and last_applied_mode != "extend":
                        if run_display_switch("/extend"):
                            last_applied_mode = "extend"
                    elif ac == 0 and last_applied_mode != "internal":
                        if run_display_switch("/internal"):
                            last_applied_mode = "internal"
        except Exception:
            pass

        time.sleep(POLL_INTERVAL_SEC)


def main() -> int:
    mutex = kernel32.CreateMutexW(None, True, r"Local\AutoDisplaySwitcher")
    last_err = ctypes.get_last_error()
    if not mutex or last_err == ERROR_ALREADY_EXISTS:
        if mutex:
            kernel32.CloseHandle(mutex)
        return 0

    try:
        monitor_power()
    except KeyboardInterrupt:
        pass
    finally:
        kernel32.CloseHandle(mutex)
    return 0


if __name__ == "__main__":
    sys.exit(main())
