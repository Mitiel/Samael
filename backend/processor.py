import time
import os
import pdfplumber
import pandas as pd
from backend.ocr import get_page_content
from backend.matcher import check_match
from datetime import datetime
from pypdf import PdfReader, PdfWriter

class Processor:
    def __init__(self, pdf_paths, excel_path, output_dir, criteria_config, use_ocr, merge_output, progress_callback=None):
        """
        pdf_paths: list of PDF file paths
        excel_path: path to Excel file
        output_dir: folder to save results
        criteria_config: dict {col_name: {'required': bool, 'exact': bool}}
        use_ocr: bool
        merge_output: bool
        progress_callback: function(current, total, eta_str)
        """
        self.pdf_paths = pdf_paths
        self.excel_path = excel_path
        self.output_dir = output_dir
        self.criteria_config = criteria_config
        self.use_ocr = use_ocr
        self.merge_output = merge_output
        self.progress_callback = progress_callback

        self.stop_requested = False

    def load_criteria(self):
        """
        Loads the spreadsheet and prepares the search criteria list.
        Returns a list of dicts, where each dict represents a row of search terms.
        """
        try:
            if self.excel_path.endswith('.csv'):
                df = pd.read_csv(self.excel_path)
            else:
                df = pd.read_excel(self.excel_path)
        except Exception as e:
            raise Exception(f"Erro ao ler planilha: {e}")

        criteria_list = []
        for index, row in df.iterrows():
            # Build a criteria dictionary for this row
            # Format: {col_name: (value, is_required, is_exact)}
            row_criteria = {}
            for col, config in self.criteria_config.items():
                if col in df.columns:
                    val = row[col]
                    row_criteria[col] = (val, config['required'], config['exact'])
            criteria_list.append(row_criteria)

        return criteria_list

    def count_total_pages(self):
        total = 0
        for path in self.pdf_paths:
            try:
                # Use pypdf for faster page counting than pdfplumber
                reader = PdfReader(path)
                total += len(reader.pages)
            except:
                pass
        return total

    def run(self):
        start_time = time.time()

        # 1. Load Criteria
        try:
            criteria_rows = self.load_criteria()
        except Exception as e:
            return f"Erro: {e}"

        if not criteria_rows:
            return "Nenhum critério encontrado na planilha."

        # 2. Count pages for progress
        total_pages = self.count_total_pages()
        processed_pages = 0

        temp_files = []

        # Ensure output dir exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        for pdf_path in self.pdf_paths:
            if self.stop_requested: break

            try:
                # OPTIMIZATION: Only use pdfplumber for content extraction logic.
                # Only use pypdf if we actually need to save a page.
                # Do NOT hold two open handles simultaneously if possible, or at least separate them.

                matches_in_file = [] # List of (page_index, row_idx)

                with pdfplumber.open(pdf_path) as pdf:
                    for i, page in enumerate(pdf.pages):
                        if self.stop_requested: break

                        # Update Progress
                        processed_pages += 1
                        if self.progress_callback:
                            elapsed = time.time() - start_time
                            if processed_pages > 0:
                                avg_time = elapsed / processed_pages
                                remaining_pages = total_pages - processed_pages
                                eta_seconds = remaining_pages * avg_time
                                eta_str = time.strftime("%H:%M:%S", time.gmtime(eta_seconds))
                            else:
                                eta_str = "Calculando..."

                            self.progress_callback(processed_pages, total_pages, eta_str)

                        # Extract Content
                        content = get_page_content(page, use_ocr_if_needed=self.use_ocr)

                        # Check Match
                        for row_idx, criteria in enumerate(criteria_rows):
                            use_fuzzy_global = any(not c[2] for c in criteria.values())

                            if check_match(content, criteria, use_fuzzy=use_fuzzy_global):
                                matches_in_file.append((i, row_idx))
                                break

                # Now, if we have matches, open with pypdf and save them.
                if matches_in_file:
                    reader = PdfReader(pdf_path)
                    for page_num, row_idx in matches_in_file:
                        saved_path = self.save_page(reader, page_num, pdf_path, row_idx, self.output_dir)
                        temp_files.append(saved_path)

            except Exception as e:
                print(f"Erro ao processar {pdf_path}: {e}")
                continue

        if self.merge_output and temp_files:
            final_path = os.path.join(self.output_dir, "Resultado_Completo.pdf")
            self.merge_files(temp_files, final_path)
            for f in temp_files:
                try:
                    os.remove(f)
                except:
                    pass
            return f"Processamento concluído! Arquivo único salvo em {final_path}"

        return f"Processamento concluído! {len(temp_files)} páginas extraídas."

    def save_page(self, pypdf_reader, page_num, original_path, row_idx, output_dir):
        writer = PdfWriter()
        writer.add_page(pypdf_reader.pages[page_num])

        base_name = os.path.splitext(os.path.basename(original_path))[0]
        out_name = f"Linha_{row_idx+2}_{base_name}_Pag{page_num+1}.pdf"
        out_path = os.path.join(output_dir, out_name)

        with open(out_path, "wb") as f:
            writer.write(f)

        return out_path

    def merge_files(self, file_list, output_path):
        merger = PdfWriter()
        for f in file_list:
            merger.append(f)
        with open(output_path, "wb") as f_out:
            merger.write(f_out)
