# Start Web UI server with JWT authentication
cd "C:\Users\seanw\OneDrive\Desktop\2025 Portfolio Projects\Laptop Projects - 9-7-25\Portfolio Projects\Portfolio-Operator-grade-browser-agent"
$env:PYTHONPATH = (Get-Location).Path + "\src"
$env:WEBUI_JWT_SECRET = "dev-secret-change-me"

Write-Host "Starting Web UI server with JWT authentication..."
Write-Host "Server will be available at http://127.0.0.1:8787"
Write-Host "Login credentials:"
Write-Host "  Username: admin"
Write-Host "  Password: testpass123"
Write-Host ""
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""

python -m operator_ops.cli webui
