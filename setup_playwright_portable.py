#!/usr/bin/env python3
"""
Portable Playwright setup for WSL without sudo access.
This script attempts various workarounds to get Playwright running.
"""

import os
import platform
import subprocess
import sys
from pathlib import Path


def check_wsl():
    """Check if running in WSL"""
    return "microsoft" in platform.uname().release.lower()


def setup_portable_chromium():
    """Download and set up a portable Chromium that doesn't require system deps"""
    print("Setting up portable browser solution...")

    # Option 1: Try to use Windows browser from WSL
    if check_wsl():
        print("\nDetected WSL environment. Checking for Windows browsers...")

        browsers = [
            ("Edge", "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"),
            ("Chrome", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"),
            ("Chrome x86", "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"),
        ]

        for name, path in browsers:
            win_path = path.replace("\\", "/").replace("C:", "/mnt/c")
            if os.path.exists(win_path):
                print(f"✓ Found {name} at: {path}")
                print("  You can use this browser with Playwright by setting:")
                print("  PLAYWRIGHT_BROWSERS_PATH=0")
                print(f"  export PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH='{path}'")
                return True

    # Option 2: Try to download portable Chromium
    print("\nAttempting to download portable Chromium...")
    try:
        # Create local browsers directory
        browsers_dir = Path.home() / ".cache" / "ms-playwright-portable"
        browsers_dir.mkdir(parents=True, exist_ok=True)

        print(f"Browser directory: {browsers_dir}")

        # Set environment variable for Playwright
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers_dir)

        print("\nEnvironment configured for portable installation.")
        print("You can now try running: python -m playwright install chromium")

        return True

    except Exception as e:
        print(f"Error setting up portable browser: {e}")
        return False


def create_wsl_runner():
    """Create a runner script for WSL"""
    runner_content = """#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# Set up environment for portable Playwright
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(Path.home() / ".cache" / "ms-playwright-portable")
os.environ["PLAYWRIGHT_SKIP_BROWSER_CLEANUP"] = "1"

# Add src to path
sys.path.insert(0, "src")

# Import and run CLI
from operator_ops import cli

if __name__ == "__main__":
    cli.app()
"""

    with open("run_portable.py", "w") as f:
        f.write(runner_content)

    os.chmod("run_portable.py", 0o755)
    print("\nCreated run_portable.py - use this to run the application")


def main():
    print("=== Playwright Portable Setup for WSL ===\n")

    if not check_wsl():
        print("Not running in WSL. Use standard installation:")
        print("  pip install -r requirements.txt")
        print("  python -m playwright install")
        return

    print("WSL detected. Setting up portable solution...\n")

    # Check Python version

    # Install Python packages
    print("Installing Python packages...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"])

    # Set up portable browser
    if setup_portable_chromium():
        create_wsl_runner()
        print("\n=== Setup Complete ===")
        print("\nTo run the application:")
        print("  1. Using portable runner: python run_portable.py run-scenario --name example-form")
        print("  2. Using Windows PowerShell: .\\setup_and_run.ps1")
        print("  3. Using Windows batch: run_windows.bat")
    else:
        print("\n=== Alternative Solutions ===")
        print("1. Run in Windows PowerShell (recommended)")
        print("2. Use Docker: docker run -it mcr.microsoft.com/playwright:v1.40.0-focal")
        print("3. Ask someone with sudo access to run: sudo playwright install-deps")


if __name__ == "__main__":
    main()
