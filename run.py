import sys
import os
import tkinter as tk
from gui.app import PDFExtractorApp

if __name__ == "__main__":
    # Ensure the root directory is in sys.path
    root_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, root_dir)

    root = tk.Tk()
    app = PDFExtractorApp(root)
    root.mainloop()
