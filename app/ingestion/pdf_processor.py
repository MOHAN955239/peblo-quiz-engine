
import fitz
import re

class PDFProcessor:
    def extract(self, path):
        """Extract and clean text from PDF"""
        doc = fitz.open(path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return self.clean_text(text)
    
    def clean_text(self, text):
        """Clean extracted text by removing extra whitespace and special characters"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)]', '', text)
        # Remove leading/trailing whitespace
        text = text.strip()
        return text
