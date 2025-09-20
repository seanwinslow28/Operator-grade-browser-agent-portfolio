cd "C:\Users\seanw\OneDrive\Desktop\2025 Portfolio Projects\Laptop Projects - 9-7-25\Portfolio Projects\Portfolio-Operator-grade-browser-agent"
$env:PYTHONPATH = (Get-Location).Path + "\src"

# Create secrets baseline
detect-secrets scan --baseline .secrets.baseline .

# Install hooks
pre-commit install

# Run once (may fix some issues)
pre-commit run -a

# Create lock file
pip-compile --generate-hashes --output-file requirements.lock.txt requirements.txt

Write-Host "Pre-commit setup complete!"
