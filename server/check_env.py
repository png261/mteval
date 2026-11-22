#!/usr/bin/env python3
"""
MTEval Server Pre-flight Environment Diagnostic.
Checks hardware, Docker, LLVM/Clang, Mull, and disk readiness for large-scale benchmarks.
"""

import sys
import os
import shutil
import subprocess
from pathlib import Path

def check_cmd(cmd: str) -> bool:
    return shutil.which(cmd) is not None

def run_cmd(cmd: list) -> str:
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "Not available"

def main():
    print("=" * 70)
    print("MTEVAL SERVER PRE-FLIGHT DIAGNOSTIC")
    print("=" * 70)

    # 1. System Info
    import platform
    print(f"OS:       {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python:   {sys.version.split()[0]}")

    # 2. Hardware Resources
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total / (1024 ** 3)
        print(f"RAM:      {ram_gb:.1f} GB (Recommended >= 16 GB for Tier Large)")
    except ImportError:
        # Fallback reading /proc/meminfo on Linux
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            for line in meminfo.read_text().splitlines():
                if "MemTotal" in line:
                    print(f"RAM:      {line.split(':')[1].strip()}")
                    break
        else:
            print("RAM:      Unable to check (psutil not installed)")

    # 3. Disk Space
    total, used, free = shutil.disk_usage(Path.cwd())
    free_gb = free / (1024 ** 3)
    print(f"Disk:     {free_gb:.1f} GB free (Recommended >= 30 GB)")

    # 4. Toolchain Check
    print("-" * 70)
    print("TOOLCHAIN READINESS:")
    
    docker_ok = check_cmd("docker")
    print(f"[*] Docker:          {'[✓] Installed' if docker_ok else '[✗] Missing'}")
    if docker_ok:
        d_ver = run_cmd(["docker", "--version"])
        print(f"    Version:         {d_ver}")
        # Check daemon
        d_info = run_cmd(["docker", "info"])
        d_running = "Server Version" in d_info or "Operating System" in d_info
        print(f"    Daemon:          {'[✓] Running' if d_running else '[✗] Daemon unreachable (check permissions)'}")

    clang_ok = check_cmd("clang")
    print(f"[*] Clang / LLVM:    {'[✓] Installed' if clang_ok else '[!] Missing (Docker will be used)'}")

    python_reqs = ["numpy", "scipy", "typer", "rich"]
    print("-" * 70)
    print("PYTHON PACKAGES:")
    for pkg in python_reqs:
        try:
            __import__(pkg)
            print(f"[*] {pkg:<15}: [✓] Ready")
        except ImportError:
            print(f"[*] {pkg:<15}: [!] Not installed (Optional fallback available)")

    print("=" * 70)

if __name__ == "__main__":
    main()
