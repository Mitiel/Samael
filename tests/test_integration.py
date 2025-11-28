import unittest
import os
import shutil
from backend.processor import Processor
from tests.create_dummy_data import create_data

class TestIntegration(unittest.TestCase):
    def setUp(self):
        self.pdf_path, self.excel_path = create_data()
        self.output_dir = "test_data/output"
        if os.path.exists(self.output_dir):
            shutil.rmtree(self.output_dir)

    def test_run_processor(self):
        config = {
            "Pagador": {'required': True, 'exact': True},
            "Valor": {'required': True, 'exact': True},
            "Data": {'required': True, 'exact': True}
        }

        processor = Processor(
            pdf_paths=[self.pdf_path],
            excel_path=self.excel_path,
            output_dir=self.output_dir,
            criteria_config=config,
            use_ocr=False, # generated PDF has text
            merge_output=False
        )

        result = processor.run()
        print(result)

        # Check if file exists
        files = os.listdir(self.output_dir)
        self.assertTrue(len(files) > 0)
        print(f"Generated files: {files}")

    def tearDown(self):
        # Clean up
        pass

if __name__ == '__main__':
    unittest.main()
