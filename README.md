# PDFs Generator

A Python-based tool that uses the `reportlab` library to design and generate reports and executive summaries in PDF format (for example, the *Mi Platita* design).

## Prerequisites

- **Python 3.10** or higher.
- Locally installed fonts, such as *Plus Jakarta Sans*, located in the repository directory under `./fonts/Plus_Jakarta_Sans/static`.

---

## 🚀 Installation & Execution

You can initialize and run this project using **`uv`** (an ultra-fast Python package manager for virtual environments) or by using **standard** Python commands without any additional tools.

### 🌟 Option A: Using `uv` (Recommended & Faster)

If you don't have `uv` yet, you can install it with `curl -LsSf https://astral.sh/uv/install.sh | sh`.

1. **Create the virtual environment using `uv`:**
   ```bash
   uv venv
   ```

2. **Activate your virtual environment:**
   - On Linux / macOS:
     ```bash
     source .venv/bin/activate
     ```
   - On Windows (Command Prompt / PowerShell):
     ```powershell
     .venv\Scripts\activate
     ```

3. **Install dependencies in the environment:**
   Install `reportlab`, the engine for generating PDFs in this project:
   ```bash
   uv pip install reportlab
   ```

*(Note: Even if you decide to use the `pyproject.toml` file in the future, running `uv pip install -e .` will swiftly handle installing anything specified there).*

---

### 🐢 Option B: Traditional Alternative (without `uv`)

If you prefer to use only the standard library tools, without downloading extra package managers:

1. **Create the virtual environment using Python's built-in module:**
   ```bash
   python3 -m venv .venv
   ```

2. **Activate your virtual environment:**
   - On Linux / macOS:
     ```bash
     source .venv/bin/activate
     ```
   - On Windows (Command Prompt / PowerShell):
     ```powershell
     .venv\Scripts\activate
     ```

3. **Install the base libraries with `pip`:**
   ```bash
   pip install reportlab
   ```

---

## 🛠 How to Use (Generate the PDF)

Once you have your virtual environment activated and the dependencies installed, the process is very simple. Just run your generation script through the interpreter (the one where you programmed your ReportLab canvas, such as `mi_platita_resumen.py`).

Run the following command:

```bash
python mi_platita_resumen.py
```
*(You can replace `mi_platita_resumen.py` with the name of the file you are currently working on).*

When the script finishes successfully, it will create the compiled output file (`mi_platita_resumen.pdf`) in your root directory. You can now open it and view your design!
