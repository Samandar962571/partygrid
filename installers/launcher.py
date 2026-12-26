"""Local LAN command; tracks only the process that this launcher starts."""
import contextlib
import shutil
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import urllib.request

BASE = Path(__file__).resolve().parent
REPO = BASE / "repo"
STATE = BASE / "server.json"
LOG = BASE / "server.log"
WINDOWS = os.name == 'nt'
PORT = 8765
URL = f"http://127.0.0.1:{PORT}/"

@contextlib.contextmanager
def process_lock():
    with (BASE / "launcher.lock").open("a+b") as lock:
        if WINDOWS:
            import msvcrt
            if lock.tell() == 0:
                lock.write(b"\0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield

if WINDOWS:
    import ctypes
    from ctypes import wintypes as w
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    kernel.OpenProcess.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
    kernel.GetProcessTimes.restype = w.BOOL
    kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    kernel.WaitForSingleObject.restype = w.DWORD
    kernel.TerminateProcess.argtypes = [w.HANDLE, w.UINT]
    kernel.TerminateProcess.restype = w.BOOL

    def win_stamp(handle):
        if kernel.WaitForSingleObject(handle, 0) != 258:  # WAIT_TIMEOUT
            return None
        times = [w.FILETIME() for _ in range(4)]
        if kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in times)):
            return str((times[0].dwHighDateTime << 32) | times[0].dwLowDateTime)
        return None

def identity(pid):
    if WINDOWS:
        handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
        if not handle:
            return None
        try:
            return win_stamp(handle)
        finally:
            kernel.CloseHandle(handle)
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        if fields[0] == "Z":
            return None
        return fields[19]  # kernel process start time (field 22)
    except (OSError, IndexError, ValueError):
        return None

def owned():
    try:
        record = json.loads(STATE.read_text())
        pid, stamp = int(record["pid"]), record["stamp"]
        if pid > 1 and stamp and identity(pid) == stamp:
            return pid, stamp
    except (OSError, ValueError, KeyError, TypeError):
        pass
    STATE.unlink(missing_ok=True)
    return None

def occupied():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=0.4):
            return True
    except OSError:
        return False

def healthy():
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(URL + "health", timeout=0.7) as response:
            body = json.load(response)
        return body.get("ok") is True and bool(body.get("version"))
    except (OSError, ValueError):
        return False

def show_urls():
    print(f"On this device: {URL}")
    try:
        for line in LOG.read_text(errors="replace").splitlines()[:12]:
            if line.startswith("Same Wi-Fi:"):
                print(line)
    except OSError:
        pass
    print("Other devices: connect to the same trusted Wi-Fi, then use this device's Wi-Fi IP and port 8765.")

def stop(record):
    pid, stamp = record
    if identity(pid) != stamp:
        STATE.unlink(missing_ok=True)
        print("PartyGrid is already stopped.")
        return 0
    if WINDOWS:
        # Verify creation time on the same OS process handle used to stop it.
        handle = kernel.OpenProcess(0x1000 | 0x100000 | 1, False, pid)
        if handle:
            try:
                if win_stamp(handle) == stamp:
                    if not kernel.TerminateProcess(handle, 0):
                        print("Unable to stop the managed server."); return 1
            finally:
                kernel.CloseHandle(handle)
    else:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    for _ in range(60):
        if identity(pid) != stamp:
            STATE.unlink(missing_ok=True)
            print("PartyGrid stopped.")
            return 0
        time.sleep(0.1)
    print("Server has not stopped yet. Try partygrid stop again.")
    return 1

def start():
    if not (REPO / "server.py").is_file():
        print("Installation missing. Run the setup file again."); return 1
    if occupied():
        print("Port 8765 already in use. Stop the other server first; no unrelated process was killed.")
        return 1
    options = ({"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP}
               if WINDOWS else {"start_new_session": True})
    with LOG.open("w") as out:
        process = subprocess.Popen(
            [sys.executable, str(REPO / "server.py")], cwd=REPO,
            env={**os.environ, "PORT": str(PORT)}, stdin=subprocess.DEVNULL,
            stdout=out, stderr=subprocess.STDOUT, **options,
        )
    stamp = identity(process.pid)
    if stamp is None:
        print("Server could not start. Run partygrid logs."); return 1
    STATE.write_text(json.dumps({"pid": process.pid, "stamp": stamp}))
    for _ in range(100):
        if process.poll() is not None:
            STATE.unlink(missing_ok=True)
            print("Server could not start. Run partygrid logs."); return 1
        if healthy() and process.poll() is None:
            print("PartyGrid started!"); show_urls()
            print("Run partygrid again to stop it. Keep the hosting device awake.")
            return 0
        time.sleep(0.12)
    print("Server did not become ready. Run partygrid logs.")
    stop((process.pid, stamp))
    return 1

def main():
    if len(sys.argv) > 2:
        print("Usage: partygrid [start|stop|status|update|logs]"); return 2
    action = sys.argv[1] if len(sys.argv) == 2 else "toggle"
    with process_lock():
        record = owned()
        if action == "toggle":
            action = "stop" if record else "start"
        if action == "start":
            if record:
                print("PartyGrid is already running."); show_urls(); return 0
            return start()
        if action == "stop":
            if record:
                return stop(record)
            print("PartyGrid is already stopped."); return 0
        if action == "status":
            if record:
                print("PartyGrid running." if healthy() else "PartyGrid process running; HTTP not ready.")
                show_urls()
            else:
                print("PartyGrid stopped.")
            return 0
        if action == "logs":
            print(LOG.read_text(errors="replace")[-5000:] if LOG.exists() else "No logs yet.")
            return 0
        if action == "update":
            if record:
                print("Run partygrid stop before updating."); return 1
            # No force, reset, or auto-deletion of local changes.
            git = shutil.which("git")
            config = BASE / "config.json"
            if config.exists():
                git = json.loads(config.read_text(encoding="utf-8-sig")).get("git") or git
            if not git:
                print("Git is not installed. Run the installer."); return 1
            code = subprocess.call([git, "-C", str(REPO), "pull", "--ff-only", "origin", "main"])
            if code == 0:
                source = REPO / "installers" / "launcher.py"
                if source.is_file() and source.resolve() != Path(__file__).resolve():
                    shutil.copyfile(source, BASE / "launcher.next.py")
                    os.replace(BASE / "launcher.next.py", BASE / "launcher.py")
                print("PartyGrid updated.")
            return code
        print("Usage: partygrid [start|stop|status|update|logs]")
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
