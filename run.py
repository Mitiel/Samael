import sys
import os
import tkinter as tk
from tkinter import messagebox
import subprocess

def check_dependencies():
    """
    Checks if critical dependencies are installed.
    Returns a list of missing packages.
    """
    missing = []
    required = [
        'pdfplumber', 'pandas', 'openpyxl', 'pytesseract',
        'PIL', 'thefuzz', 'dateparser', 'pypdf'
    ]

    import importlib.util

    # Map import names to package names if different
    import_map = {
        'PIL': 'Pillow',
        'thefuzz': 'thefuzz',
        'pypdf': 'pypdf',
        'pdfplumber': 'pdfplumber',
        'pandas': 'pandas',
        'openpyxl': 'openpyxl',
        'pytesseract': 'pytesseract',
        'dateparser': 'dateparser'
    }

    for module_name in required:
        if importlib.util.find_spec(module_name) is None:
            missing.append(import_map.get(module_name, module_name))

    return missing

if __name__ == "__main__":
    # Ensure the root directory is in sys.path
    root_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, root_dir)

    # 1. Check Dependencies
    try:
        # Try to import the main app class
        # This will trigger imports of backend.* which triggers imports of pdfplumber etc.
        from gui.app import PDFExtractorApp
    except ImportError as e:
        # If import fails, we try to determine what's missing to show a nice message
        root = tk.Tk()
        root.withdraw() # Hide main window

        missing_pkgs = check_dependencies()
        if missing_pkgs:
            msg = (
                f"Erro: Dependências não encontradas.\n\n"
                f"Faltam os seguintes pacotes:\n" + "\n".join(missing_pkgs) + "\n\n"
                f"Por favor, execute o arquivo 'install.bat' para instalar tudo automaticamente."
            )
        else:
            msg = f"Erro ao iniciar o programa:\n{e}\n\nVerifique a instalação."

        messagebox.showerror("Erro de Dependência", msg)
        sys.exit(1)

    # 2. Run App
    try:
        root = tk.Tk()
        app = PDFExtractorApp(root)
        root.mainloop()
    except Exception as e:
        # Catch unexpected runtime errors
        with open("error_log.txt", "w") as f:
            f.write(str(e))
        try:
            messagebox.showerror("Erro Fatal", f"Ocorreu um erro inesperado:\n{e}")
        except:
            pass
