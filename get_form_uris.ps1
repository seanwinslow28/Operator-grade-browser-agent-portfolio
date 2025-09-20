$base = (Get-Location).Path
$expensePath = "$base\static\expense_form.html"
$contactPath = "$base\static\contact_form.html"
$expense = "file:///" + $expensePath.Replace('\', '/').Replace(' ', '%20')
$contact = "file:///" + $contactPath.Replace('\', '/').Replace(' ', '%20')
Write-Host ""
Write-Host "Form URIs for MCP testing:"
Write-Host "=========================="
Write-Host "Expense form URI: $expense"
Write-Host "Contact form URI: $contact"
Write-Host ""
Write-Host "Test commands for Claude Desktop MCP:"
Write-Host "-------------------------------------"
Write-Host '1. browser-ops.open_url { "url": "' -NoNewline
Write-Host $contact -NoNewline
Write-Host '" }'
Write-Host '2. browser-ops.fill { "selector": "#name", "value": "John Doe" }'
Write-Host '3. browser-ops.fill { "selector": "#email", "value": "john@example.com" }'
Write-Host '4. browser-ops.click { "selector": "#submit" }'
Write-Host ""
Write-Host "For expense form (requires approval):"
Write-Host '1. browser-ops.open_url { "url": "' -NoNewline
Write-Host $expense -NoNewline
Write-Host '" }'
Write-Host '2. browser-ops.fill { "selector": "#merchant", "value": "ACME Supplies" }'
Write-Host '3. browser-ops.fill { "selector": "#amount", "value": "12.34" }'
Write-Host '4. browser-ops.click { "selector": "#purchase", "kind": "purchase", "amount_usd": 12.34 }'
