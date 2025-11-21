"""
Universal File Converter
Converts PDFs, Word docs, Excel sheets, and images to JSON-structured data
"""

import json
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
import io

# PDF handling
from PyPDF2 import PdfReader

# Word document handling
from docx import Document

# Image handling
from PIL import Image
import pytesseract

# Excel handling
import openpyxl
import pandas as pd

logger = logging.getLogger(__name__)


class FileConverter:
    """
    Converts various file formats to JSON-structured data for analysis
    """
    
    SUPPORTED_FORMATS = {
        'pdf': '.pdf',
        'word': ['.docx', '.doc'],
        'excel': ['.xlsx', '.xls'],
        'image': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff'],
        'csv': '.csv'
    }
    
    def __init__(self):
        self.conversion_stats = {
            'total_files': 0,
            'successful': 0,
            'failed': 0,
            'formats_processed': []
        }
    
    def convert_file(self, file_path: str, file_name: str = None) -> Dict[str, Any]:
        """
        Main entry point: Detect file type and convert to JSON
        
        Args:
            file_path: Path to the file
            file_name: Optional file name (for type detection)
            
        Returns:
            Dict with structure:
            {
                'status': 'success'/'error',
                'file_name': str,
                'file_type': str,
                'data': {...},
                'metadata': {...}
            }
        """
        try:
            self.conversion_stats['total_files'] += 1
            
            if not file_name:
                file_name = Path(file_path).name
            
            file_ext = Path(file_name).suffix.lower()
            
            # Route to appropriate converter
            if file_ext == '.pdf':
                result = self._convert_pdf(file_path, file_name)
            
            elif file_ext in ['.docx', '.doc']:
                result = self._convert_word(file_path, file_name)
            
            elif file_ext in ['.xlsx', '.xls']:
                result = self._convert_excel(file_path, file_name)
            
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                result = self._convert_image(file_path, file_name)
            
            elif file_ext == '.csv':
                result = self._convert_csv(file_path, file_name)
            
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            if result.get('status') == 'success':
                self.conversion_stats['successful'] += 1
                if result['file_type'] not in self.conversion_stats['formats_processed']:
                    self.conversion_stats['formats_processed'].append(result['file_type'])
            else:
                self.conversion_stats['failed'] += 1
            
            return result
        
        except Exception as e:
            self.conversion_stats['failed'] += 1
            logger.error(f"Error converting file {file_name}: {str(e)}")
            return {
                'status': 'error',
                'file_name': file_name,
                'error': str(e)
            }
    
    def _convert_pdf(self, file_path: str, file_name: str) -> Dict[str, Any]:
        """Convert PDF to JSON"""
        try:
            pdf_reader = PdfReader(file_path)
            
            pdf_data = {
                'total_pages': len(pdf_reader.pages),
                'pages': [],
                'metadata': pdf_reader.metadata if pdf_reader.metadata else {}
            }
            
            # Extract text from each page
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                pdf_data['pages'].append({
                    'page_number': page_num,
                    'content': text,
                    'character_count': len(text) if text else 0
                })
            
            return {
                'status': 'success',
                'file_name': file_name,
                'file_type': 'PDF',
                'data': pdf_data,
                'metadata': {
                    'format': 'PDF',
                    'pages_extracted': len(pdf_reader.pages),
                    'total_characters': sum(len(p['content']) for p in pdf_data['pages'])
                }
            }
        
        except Exception as e:
            logger.error(f"PDF conversion error: {str(e)}")
            raise
    
    def _convert_word(self, file_path: str, file_name: str) -> Dict[str, Any]:
        """Convert Word document to JSON"""
        try:
            doc = Document(file_path)
            
            word_data = {
                'paragraphs': [],
                'tables': [],
                'sections': []
            }
            
            # Extract paragraphs
            for para_num, para in enumerate(doc.paragraphs, 1):
                if para.text.strip():
                    word_data['paragraphs'].append({
                        'paragraph_number': para_num,
                        'text': para.text,
                        'style': para.style.name if para.style else 'Normal',
                        'character_count': len(para.text)
                    })
            
            # Extract tables
            for table_num, table in enumerate(doc.tables, 1):
                table_data = {
                    'table_number': table_num,
                    'rows': []
                }
                
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data['rows'].append(row_data)
                
                word_data['tables'].append(table_data)
            
            return {
                'status': 'success',
                'file_name': file_name,
                'file_type': 'WORD',
                'data': word_data,
                'metadata': {
                    'format': 'Word Document',
                    'paragraphs_count': len(word_data['paragraphs']),
                    'tables_count': len(word_data['tables']),
                    'total_characters': sum(len(p['text']) for p in word_data['paragraphs'])
                }
            }
        
        except Exception as e:
            logger.error(f"Word conversion error: {str(e)}")
            raise
    
    def _convert_excel(self, file_path: str, file_name: str) -> Dict[str, Any]:
        """Convert Excel file to JSON"""
        try:
            excel_data = {
                'sheets': [],
                'summary': {}
            }
            
            # Read all sheets
            xls = pd.ExcelFile(file_path)
            
            for sheet_name in xls.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert dataframe to records (list of dicts)
                sheet_data = {
                    'sheet_name': sheet_name,
                    'rows': df.to_dict('records'),
                    'row_count': len(df),
                    'column_count': len(df.columns),
                    'columns': list(df.columns)
                }
                
                excel_data['sheets'].append(sheet_data)
                excel_data['summary'][sheet_name] = {
                    'rows': len(df),
                    'columns': len(df.columns)
                }
            
            return {
                'status': 'success',
                'file_name': file_name,
                'file_type': 'EXCEL',
                'data': excel_data,
                'metadata': {
                    'format': 'Excel Spreadsheet',
                    'sheets_count': len(xls.sheet_names),
                    'total_rows': sum(s['row_count'] for s in excel_data['sheets']),
                    'sheet_names': xls.sheet_names
                }
            }
        
        except Exception as e:
            logger.error(f"Excel conversion error: {str(e)}")
            raise
    
    def _convert_image(self, file_path: str, file_name: str) -> Dict[str, Any]:
        """Convert image to JSON using OCR"""
        try:
            image = Image.open(file_path)
            
            # Get image metadata
            image_metadata = {
                'width': image.width,
                'height': image.height,
                'format': image.format,
                'mode': image.mode
            }
            
            # Extract text using OCR
            try:
                extracted_text = pytesseract.image_to_string(image)
            except Exception as ocr_error:
                logger.warning(f"OCR failed: {str(ocr_error)}. Proceeding without text extraction.")
                extracted_text = "[OCR not available]"
            
            image_data = {
                'filename': file_name,
                'dimensions': {
                    'width': image.width,
                    'height': image.height
                },
                'format': image.format,
                'extracted_text': extracted_text,
                'character_count': len(extracted_text) if extracted_text else 0
            }
            
            return {
                'status': 'success',
                'file_name': file_name,
                'file_type': 'IMAGE',
                'data': image_data,
                'metadata': {
                    'format': 'Image (with OCR)',
                    'image_format': image.format,
                    'dimensions': f"{image.width}x{image.height}",
                    'text_extracted': len(extracted_text) > 20 if extracted_text else False
                }
            }
        
        except Exception as e:
            logger.error(f"Image conversion error: {str(e)}")
            raise
    
    def _convert_csv(self, file_path: str, file_name: str) -> Dict[str, Any]:
        """Convert CSV to JSON"""
        try:
            df = pd.read_csv(file_path)
            
            csv_data = {
                'rows': df.to_dict('records'),
                'row_count': len(df),
                'column_count': len(df.columns),
                'columns': list(df.columns),
                'summary': {
                    'dtypes': df.dtypes.astype(str).to_dict(),
                    'null_counts': df.isnull().sum().to_dict()
                }
            }
            
            return {
                'status': 'success',
                'file_name': file_name,
                'file_type': 'CSV',
                'data': csv_data,
                'metadata': {
                    'format': 'CSV',
                    'rows': len(df),
                    'columns': len(df.columns),
                    'column_names': list(df.columns)
                }
            }
        
        except Exception as e:
            logger.error(f"CSV conversion error: {str(e)}")
            raise
    
    def get_conversion_stats(self) -> Dict[str, Any]:
        """Return conversion statistics"""
        return self.conversion_stats


class BatchFileConverter:
    """
    Process multiple files at once and combine into single JSON
    """
    
    def __init__(self):
        self.converter = FileConverter()
    
    def convert_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        Convert multiple files and return combined JSON
        
        Returns:
        {
            'status': 'success'/'partial'/'error',
            'files_processed': int,
            'files': [
                {
                    'file_name': str,
                    'file_type': str,
                    'data': {...}
                }
            ],
            'summary': {...}
        }
        """
        results = {
            'status': 'success',
            'files_processed': 0,
            'files': [],
            'summary': {
                'total_files': len(file_paths),
                'successful': 0,
                'failed': 0,
                'file_types': {}
            }
        }
        
        for file_path in file_paths:
            try:
                result = self.converter.convert_file(file_path)
                
                if result['status'] == 'success':
                    results['files'].append({
                        'file_name': result['file_name'],
                        'file_type': result['file_type'],
                        'data': result['data'],
                        'metadata': result.get('metadata', {})
                    })
                    results['summary']['successful'] += 1
                    
                    file_type = result['file_type']
                    results['summary']['file_types'][file_type] = results['summary']['file_types'].get(file_type, 0) + 1
                
                else:
                    results['summary']['failed'] += 1
                    if results['status'] == 'success':
                        results['status'] = 'partial'
                
                results['files_processed'] += 1
            
            except Exception as e:
                logger.error(f"Error processing file {file_path}: {str(e)}")
                results['summary']['failed'] += 1
                results['status'] = 'partial'
                results['files_processed'] += 1
        
        return results
