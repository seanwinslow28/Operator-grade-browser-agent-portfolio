@echo off
cd /d "C:\Users\seanw\OneDrive\Desktop\2025 Portfolio Projects\Laptop Projects - 9-7-25\Portfolio Projects\Portfolio-Operator-grade-browser-agent"
set PYTHONPATH=%CD%\src
.venv\Scripts\python.exe -m operator_ops.cli make-portfolio --run-dir .artifacts\run-20250830-004208
