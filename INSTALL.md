# Installation Instructions

## Python Installation Required

This project requires Python 3.8 or higher. Since Python is not currently installed on your system, please follow these installation steps:

### Windows Python Installation

1. **Download Python**:
   - Go to [python.org](https://www.python.org/downloads/)
   - Download Python 3.11 or 3.12 (latest stable version)

2. **Install Python**:
   - Run the downloaded installer
   - **IMPORTANT**: Check "Add Python to PATH" during installation
   - Choose "Install Now" or "Customize installation"

3. **Verify Installation**:
   ```powershell
   python --version
   # Should show: Python 3.11.x or similar
   
   pip --version
   # Should show pip version
   ```

### Alternative: Using Microsoft Store

1. Open Microsoft Store
2. Search for "Python 3.11" or "Python 3.12"
3. Install the official Python package
4. Verify installation as above

### Alternative: Using Chocolatey (if available)

```powershell
# If you have Chocolatey package manager
choco install python
```

### Alternative: Using winget (Windows 10/11)

```powershell
# If you have winget
winget install Python.Python.3.12
```

## After Python Installation

Once Python is installed, continue with the project setup:

1. **Create Virtual Environment**:
   ```powershell
   cd d:\AI
   python -m venv email-organizer-env
   email-organizer-env\Scripts\activate
   ```

2. **Install Dependencies**:
   ```powershell
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Verify Installation**:
   ```powershell
   python -c "from config.settings import Settings; print('✓ Project setup complete')"
   ```

## Next Steps

After Python installation and dependency setup:

1. **Set up Gmail API credentials** (see `docs/setup.md`)
2. **Configure OpenAI API key** (see `README.md`)
3. **Run first test**: `python main.py --once`

## Development Environment

For development, also install development dependencies:

```powershell
pip install -e ".[dev]"
```

This includes testing, linting, and formatting tools.

## Troubleshooting

### "Python not found" Error
- Ensure Python is added to PATH during installation
- Restart your terminal/PowerShell after installation
- Try using `py` instead of `python` command

### Permission Errors
- Run PowerShell as Administrator if needed
- Use `--user` flag: `pip install --user -r requirements.txt`

### Virtual Environment Issues
- Ensure you're in the correct directory: `d:\AI`
- Activate the environment before installing: `email-organizer-env\Scripts\activate`
- You should see `(email-organizer-env)` in your prompt

## VS Code Setup

After Python installation, VS Code should automatically:
1. Detect the Python interpreter
2. Suggest the virtual environment
3. Enable Python IntelliSense

If not, manually select the interpreter:
- Ctrl+Shift+P → "Python: Select Interpreter"
- Choose `d:\AI\email-organizer-env\Scripts\python.exe`