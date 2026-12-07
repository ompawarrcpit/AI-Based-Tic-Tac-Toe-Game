# Beginner-Friendly Windows & VS Code Setup Guide

Follow these step-by-step instructions to set up, run, and test the **AI-Based Tic-Tac-Toe Game** on Windows using **VS Code** and **PowerShell**.

---

## 1. Install Python

1. Download Python 3.12+ (tested on **Python 3.14.3**) from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer and **check both**:
   - **Add python.exe to PATH** (at the bottom of the first screen)
   - **tcl/tk and IDLE** (enabled by default in the standard installer, required for Tkinter)
3. Verify the installation in PowerShell:
   ```powershell
   python --version
   ```

---

## 2. Install Visual Studio Code

1. Download and install VS Code from [code.visualstudio.com](https://code.visualstudio.com/).
2. Open VS Code, click the **Extensions** icon (`Ctrl + Shift + X`), search for **Python** (by Microsoft), and click **Install**.

---

## 3. Open the Project Folder in VS Code

1. In VS Code, click **File** → **Open Folder...**.
2. Select:
   ```text
   C:\Users\dell\Desktop\AI-Based Tic-Tac-Toe Game
   ```
3. Open the integrated terminal by pressing **`Ctrl + ~`** (or **Terminal** → **New Terminal**), and make sure the terminal profile is **PowerShell**.

---

## 4. Create and Activate a Virtual Environment

Creating a `.venv` keeps project dependencies isolated from your global Python installation:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

When activated, your PowerShell prompt will begin with `(.venv)`.

*(If Windows blocks `.ps1` script activation, see the Troubleshooting section below.)*

---

## 5. Install Project Dependencies

With `(.venv)` active, install `pytest` and `pytest-cov`:

```powershell
pip install -r requirements.txt
```

---

## 6. Run the Game

Launch the Tkinter desktop application:

```powershell
python main.py
```

---

## 7. Run Automated Tests & Coverage

Run the complete test suite:

```powershell
python -m pytest -v
```

Run tests with code coverage output:

```powershell
python -m pytest --cov=. --cov-report=term-missing
```

---

## 8. Troubleshooting Common Errors

### Error: `python is not recognized as the name of a cmdlet`
- **Cause:** Python was not added to the Windows `PATH`.
- **Fix:** Re-run the Python installer, select **Modify**, and ensure **Add Python to environment variables** is checked, then restart VS Code.

### Error: `running scripts is disabled on this system` when activating `.venv`
- **Cause:** Default Windows PowerShell execution policy restricts local `.ps1` scripts.
- **Fix:** Run this once in PowerShell, then retry `.\.venv\Scripts\Activate.ps1`:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
  ```

### Error: `No module named pytest`
- **Cause:** The virtual environment is not activated or `requirements.txt` was not installed inside it.
- **Fix:**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```

### Error: `No module named tkinter` or `Can't find a usable tk.tcl`
- **Cause:** Python was installed without Tcl/Tk support.
- **Fix:** Open Windows **Installed Apps** → **Python** → **Modify** → enable **tcl/tk and IDLE**, then repair/finish installation.

### Issue: VS Code shows import warnings (`Import "game_logic" could not be resolved`)
- **Cause:** VS Code is pointing to the wrong Python interpreter.
- **Fix:** Press `Ctrl + Shift + P` → type **Python: Select Interpreter** → choose the `.venv` interpreter inside `AI-Based Tic-Tac-Toe Game\.venv\Scripts\python.exe`.
