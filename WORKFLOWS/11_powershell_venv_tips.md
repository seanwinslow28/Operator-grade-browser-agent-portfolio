# PowerShell venv tips (Windows)

If activation is blocked, check execution policy:
```powershell
Get-ExecutionPolicy -List
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
(See Microsoft docs linked in SOURCES.md.)

Activate:
```powershell
.\.venv\Scripts\Activate.ps1
```
