import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import pandas as pd
import os
import sys

# Ensure backend can be imported if running this file directly
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from backend.processor import Processor

class PDFExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extrator de PDF Inteligente")
        self.root.geometry("800x600")

        # State variables
        self.pdf_paths = []
        self.excel_path = ""
        self.output_dir = ""
        self.criteria_vars = {} # {col_name: {'use': BoolVar, 'required': BoolVar, 'exact': BoolVar}}
        self.processor = None

        self.setup_ui()

    def setup_ui(self):
        # Notebook for tabs (Files, Criteria, Run)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.tab_files = ttk.Frame(self.notebook)
        self.tab_criteria = ttk.Frame(self.notebook)
        self.tab_run = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_files, text="1. Arquivos")
        self.notebook.add(self.tab_criteria, text="2. Critérios")
        self.notebook.add(self.tab_run, text="3. Executar")

        self.setup_files_tab()
        self.setup_criteria_tab()
        self.setup_run_tab()

    def setup_files_tab(self):
        frame = ttk.LabelFrame(self.tab_files, text="Seleção de Arquivos")
        frame.pack(fill='both', expand=True, padx=10, pady=10)

        # PDFs
        ttk.Button(frame, text="Adicionar PDFs", command=self.add_pdfs).pack(pady=5)
        self.lbl_pdfs = ttk.Label(frame, text="Nenhum PDF selecionado")
        self.lbl_pdfs.pack(pady=5)

        # Excel
        ttk.Button(frame, text="Selecionar Planilha de Critérios", command=self.select_excel).pack(pady=5)
        self.lbl_excel = ttk.Label(frame, text="Nenhuma planilha selecionada")
        self.lbl_excel.pack(pady=5)

        # Output
        ttk.Button(frame, text="Selecionar Pasta de Saída", command=self.select_output).pack(pady=5)
        self.lbl_output = ttk.Label(frame, text="Nenhuma pasta selecionada")
        self.lbl_output.pack(pady=5)

    def setup_criteria_tab(self):
        self.criteria_frame = ttk.LabelFrame(self.tab_criteria, text="Configuração de Busca")
        self.criteria_frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.lbl_criteria_status = ttk.Label(self.criteria_frame, text="Carregue uma planilha primeiro.")
        self.lbl_criteria_status.pack(pady=20)

        # Scrollable frame for columns
        self.canvas = tk.Canvas(self.criteria_frame)
        self.scrollbar = ttk.Scrollbar(self.criteria_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def setup_run_tab(self):
        frame = ttk.LabelFrame(self.tab_run, text="Opções e Execução")
        frame.pack(fill='both', expand=True, padx=10, pady=10)

        self.var_use_ocr = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Habilitar OCR (para imagens)", variable=self.var_use_ocr).pack(anchor='w', padx=20, pady=5)

        self.var_merge = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Juntar todas as páginas encontradas em um único PDF", variable=self.var_merge).pack(anchor='w', padx=20, pady=5)

        ttk.Button(frame, text="INICIAR PROCESSAMENTO", command=self.start_processing).pack(pady=20)

        # Progress
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill='x', padx=20, pady=10)

        self.lbl_progress = ttk.Label(frame, text="0% Concluído")
        self.lbl_progress.pack()

        self.lbl_eta = ttk.Label(frame, text="Tempo Estimado: --:--:--")
        self.lbl_eta.pack(pady=5)

        self.lbl_status = ttk.Label(frame, text="Aguardando início...")
        self.lbl_status.pack(pady=10)

    # --- Actions ---
    def add_pdfs(self):
        files = filedialog.askopenfilenames(filetypes=[("PDF Files", "*.pdf")])
        if files:
            self.pdf_paths.extend(files)
            self.lbl_pdfs.config(text=f"{len(self.pdf_paths)} arquivos selecionados")

    def select_excel(self):
        file = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.xls *.csv")])
        if file:
            self.excel_path = file
            self.lbl_excel.config(text=os.path.basename(file))
            self.load_columns()

    def select_output(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir = folder
            self.lbl_output.config(text=folder)

    def load_columns(self):
        # Clear previous
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.criteria_vars.clear()

        try:
            if self.excel_path.endswith('.csv'):
                df = pd.read_csv(self.excel_path, nrows=0)
            else:
                df = pd.read_excel(self.excel_path, nrows=0)

            columns = df.columns.tolist()

            self.lbl_criteria_status.pack_forget()

            # Headers
            ttk.Label(self.scrollable_frame, text="Coluna", font=('bold')).grid(row=0, column=0, padx=5, pady=5)
            ttk.Label(self.scrollable_frame, text="Usar na Busca", font=('bold')).grid(row=0, column=1, padx=5, pady=5)
            ttk.Label(self.scrollable_frame, text="Obrigatório?", font=('bold')).grid(row=0, column=2, padx=5, pady=5)
            ttk.Label(self.scrollable_frame, text="Busca Exata?", font=('bold')).grid(row=0, column=3, padx=5, pady=5)

            for i, col in enumerate(columns):
                row = i + 1
                ttk.Label(self.scrollable_frame, text=col).grid(row=row, column=0, sticky='w', padx=5)

                v_use = tk.BooleanVar(value=True)
                v_req = tk.BooleanVar(value=True)
                v_exact = tk.BooleanVar(value=False)

                self.criteria_vars[col] = {'use': v_use, 'required': v_req, 'exact': v_exact}

                ttk.Checkbutton(self.scrollable_frame, variable=v_use).grid(row=row, column=1)
                ttk.Checkbutton(self.scrollable_frame, variable=v_req).grid(row=row, column=2)
                ttk.Checkbutton(self.scrollable_frame, variable=v_exact).grid(row=row, column=3)

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao ler planilha: {e}")

    def start_processing(self):
        if not self.pdf_paths or not self.excel_path or not self.output_dir:
            messagebox.showwarning("Atenção", "Selecione PDFs, Planilha e Pasta de Saída.")
            return

        # Build config
        config = {}
        for col, vars in self.criteria_vars.items():
            if vars['use'].get():
                config[col] = {
                    'required': vars['required'].get(),
                    'exact': vars['exact'].get()
                }

        if not config:
            messagebox.showwarning("Atenção", "Selecione pelo menos uma coluna para busca.")
            return

        self.processor = Processor(
            self.pdf_paths,
            self.excel_path,
            self.output_dir,
            config,
            self.var_use_ocr.get(),
            self.var_merge.get(),
            progress_callback=self.update_progress
        )

        # Run in thread
        self.thread = threading.Thread(target=self.run_thread)
        self.thread.start()
        self.lbl_status.config(text="Processando...")
        self.notebook.select(self.tab_run)

    def run_thread(self):
        try:
            result = self.processor.run()
            self.root.after(0, lambda: messagebox.showinfo("Fim", result))
            self.root.after(0, lambda: self.lbl_status.config(text="Concluído"))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro Fatal", str(e)))

    def update_progress(self, current, total, eta_str):
        pct = (current / total) * 100 if total > 0 else 0
        self.root.after(0, lambda: self.progress_var.set(pct))
        self.root.after(0, lambda: self.lbl_progress.config(text=f"{int(pct)}% ({current}/{total})"))
        self.root.after(0, lambda: self.lbl_eta.config(text=f"Tempo Restante: {eta_str}"))

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFExtractorApp(root)
    root.mainloop()
