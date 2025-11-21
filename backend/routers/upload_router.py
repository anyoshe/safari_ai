"""
File Upload Router
Handles file uploads and conversion to JSON for analysis
"""

import os
import logging
from typing import Optional, List
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import json

from backend.utils.file_converter import FileConverter, BatchFileConverter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/upload", tags=["file-upload"])

# Create upload directory if it doesn't exist
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Initialize converters
converter = FileConverter()
batch_converter = BatchFileConverter()


@router.post("/single")
async def upload_single_file(file: UploadFile = File(...)):
    """
    Upload a single file (PDF, Word, Excel, Image, CSV) and convert to JSON
    
    Returns: JSON-structured data from the file
    """
    try:
        # Save file temporarily
        file_path = UPLOAD_DIR / file.filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Convert to JSON
        result = converter.convert_file(str(file_path), file.filename)
        
        if result['status'] == 'success':
            return {
                'status': 'success',
                'message': f'File {file.filename} converted successfully',
                'file': result
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to convert file: {result.get('error', 'Unknown error')}"
            )
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")
    
    finally:
        # Clean up file after conversion (optional - remove if you want to keep copies)
        try:
            if file_path.exists():
                file_path.unlink()
        except:
            pass


@router.post("/multiple")
async def upload_multiple_files(files: List[UploadFile] = File(...)):
    """
    Upload multiple files and convert all to JSON
    
    Returns: List of JSON-structured data from all files
    """
    try:
        file_paths = []
        
        # Save all files temporarily
        for file in files:
            file_path = UPLOAD_DIR / file.filename
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            file_paths.append(str(file_path))
        
        # Convert all files
        results = batch_converter.convert_files(file_paths)
        
        return {
            'status': results['status'],
            'message': f"Processed {results['files_processed']} files",
            'summary': results['summary'],
            'files': results['files']
        }
    
    except Exception as e:
        logger.error(f"Batch upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch upload failed: {str(e)}")
    
    finally:
        # Clean up files after conversion
        try:
            for file_path in file_paths:
                if Path(file_path).exists():
                    Path(file_path).unlink()
        except:
            pass


@router.post("/analyze")
async def upload_and_analyze(file: UploadFile = File(...), analysis_type: Optional[str] = None):
    """
    Upload file, convert to JSON, and pass to appropriate analyzer
    
    analysis_type options:
    - 'budget': BudgetAnalyzer
    - 'procurement': ProcurementAnalyzer
    - 'expense': ExpenseAnalyzer
    - 'general': Auto-detect or general analysis
    
    Returns: Converted JSON + Analysis results
    """
    try:
        # Save file temporarily
        file_path = UPLOAD_DIR / file.filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Convert to JSON
        result = converter.convert_file(str(file_path), file.filename)
        
        if result['status'] != 'success':
            raise HTTPException(status_code=400, detail=f"Conversion failed: {result.get('error')}")
        
        # Return converted data for frontend to use with appropriate analyzer
        return {
            'status': 'success',
            'message': f'File converted and ready for analysis',
            'file_name': file.filename,
            'file_type': result['file_type'],
            'json_data': result['data'],
            'metadata': result.get('metadata', {}),
            'next_step': f"Send this JSON to /{analysis_type or 'general'} analyzer"
        }
    
    except Exception as e:
        logger.error(f"Upload and analyze error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Operation failed: {str(e)}")
    
    finally:
        try:
            if file_path.exists():
                file_path.unlink()
        except:
            pass


@router.get("/supported-formats")
async def get_supported_formats():
    """Get list of supported file formats"""
    return {
        'supported_formats': {
            'PDF': ['.pdf'],
            'Word': ['.docx', '.doc'],
            'Excel': ['.xlsx', '.xls'],
            'Images': ['.jpg', '.jpeg', '.png', '.bmp', '.tiff'],
            'CSV': ['.csv']
        },
        'max_file_size_mb': 50,
        'description': 'All file types are converted to JSON-structured data for analysis'
    }


@router.get("/conversion-stats")
async def get_conversion_stats():
    """Get statistics about file conversions"""
    return converter.get_conversion_stats()
