#!/bin/bash
# Alternative approach for running Playwright in WSL without sudo

echo "=== Playwright WSL Setup Alternative ==="
echo ""
echo "Since we cannot install system dependencies with sudo, here are your options:"
echo ""
echo "Option 1: Run in Windows PowerShell (Recommended)"
echo "  - Open Windows PowerShell (not WSL)"
echo "  - Navigate to: cd 'C:\Users\seanw\OneDrive\Desktop\2025 Portfolio Projects\Laptop Projects - 9-7-25\Portfolio Projects\Portfolio-Operator-grade-browser-agent'"
echo "  - Run: .\setup_and_run.ps1"
echo ""
echo "Option 2: Use Docker (if available)"
echo "  - docker run -it mcr.microsoft.com/playwright:v1.40.0-focal"
echo ""
echo "Option 3: Download and extract dependencies manually"
echo "  - This requires downloading .deb packages and extracting to local directory"
echo ""

# Check if we can use a local lib directory
LOCAL_LIB_DIR="$HOME/.local/lib"
mkdir -p "$LOCAL_LIB_DIR"

echo "Attempting to set up local library path..."
export LD_LIBRARY_PATH="$LOCAL_LIB_DIR:$LD_LIBRARY_PATH"

# Try to download the required libraries manually (without installing)
echo ""
echo "To manually download dependencies (requires apt-get download):"
echo "  apt-get download libnspr4 libnss3 libasound2t64"
echo "  for deb in *.deb; do dpkg-deb -x \$deb $LOCAL_LIB_DIR; done"
echo ""

# Create a wrapper script that sets the library path
cat > run_with_libs.sh << 'EOF'
#!/bin/bash
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
source .venv/bin/activate
export PYTHONPATH="$(pwd)/src"
python -m operator_ops.cli "$@"
EOF

chmod +x run_with_libs.sh

echo "Created run_with_libs.sh wrapper script"
echo ""
echo "For now, the best option is to run the PowerShell scripts in Windows PowerShell."
