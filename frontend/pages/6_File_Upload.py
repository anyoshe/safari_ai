"""
File Upload Component for SAFARI AI
Streamlit UI for uploading and converting files to JSON
"""

import streamlit as st
import requests
import json
from typing import Optional
import pandas as pd

# Configure page
st.set_page_config(
    page_title="File Upload - SAFARI AI",
    page_icon="📤",
    layout="wide"
)

st.title("📤 File Upload & Conversion Center")
st.markdown("Convert PDF, Word, Excel, Images, and CSV to JSON for analysis")

# Check backend connection
try:
    response = requests.get("http://localhost:8000/api/upload/supported-formats", timeout=2)
    backend_available = response.status_code == 200
except:
    backend_available = False

if not backend_available:
    st.error("❌ Backend not available. Please start the backend server first: `python3 backend/main.py`")
    st.stop()


def display_conversion_results(result: dict):
    """Display conversion results in a nice format"""
    
    if result['status'] == 'success':
        st.success("✅ File converted successfully!")
        
        # File info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("File Name", result.get('file_name', 'N/A'))
        with col2:
            st.metric("File Type", result.get('file_type', 'N/A'))
        with col3:
            st.metric("Status", "Ready for Analysis")
        
        # Metadata
        if result.get('metadata'):
            st.subheader("📊 Metadata")
            meta_df = pd.DataFrame([result['metadata']])
            st.dataframe(meta_df, use_container_width=True)
        
        # Preview JSON data
        st.subheader("📋 Converted JSON Data")
        
        json_data = result.get('file', {}).get('data', result.get('json_data', {}))
        
        # Show as JSON
        st.json(json_data)
        
        # Copy button for JSON
        json_str = json.dumps(json_data, indent=2)
        st.download_button(
            label="📥 Download JSON",
            data=json_str,
            file_name=f"{result.get('file_name', 'converted')}.json",
            mime="application/json"
        )
        
    else:
        st.error(f"❌ Conversion failed: {result.get('error', 'Unknown error')}")


# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["Single File", "Multiple Files", "Upload & Analyze", "Info"])

with tab1:
    st.subheader("Upload Single File")
    st.write("Upload any single file and convert it to JSON format")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "doc", "xlsx", "xls", "jpg", "jpeg", "png", "bmp", "tiff", "csv"],
        key="single_file"
    )
    
    if uploaded_file is not None:
        if st.button("🚀 Convert File"):
            with st.spinner("Converting file..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getbuffer())}
                    response = requests.post(
                        "http://localhost:8000/api/upload/single",
                        files=files,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json().get('file', {})
                        display_conversion_results(result)
                    else:
                        st.error(f"Upload failed: {response.text}")
                
                except requests.exceptions.Timeout:
                    st.error("⏱️ Request timeout - file may be too large")
                except Exception as e:
                    st.error(f"Error: {str(e)}")


with tab2:
    st.subheader("Upload Multiple Files")
    st.write("Upload multiple files at once and convert all to JSON")
    
    uploaded_files = st.file_uploader(
        "Choose files",
        type=["pdf", "docx", "doc", "xlsx", "xls", "jpg", "jpeg", "png", "bmp", "tiff", "csv"],
        accept_multiple_files=True,
        key="multiple_files"
    )
    
    if uploaded_files and len(uploaded_files) > 0:
        st.write(f"📦 {len(uploaded_files)} file(s) selected")
        
        if st.button("🚀 Convert All Files"):
            with st.spinner(f"Converting {len(uploaded_files)} files..."):
                try:
                    files = [
                        ("files", (f.name, f.getbuffer()))
                        for f in uploaded_files
                    ]
                    response = requests.post(
                        "http://localhost:8000/api/upload/multiple",
                        files=files,
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success(f"✅ Successfully converted {result['summary']['successful']} files")
                        
                        if result['summary']['failed'] > 0:
                            st.warning(f"⚠️ {result['summary']['failed']} files failed")
                        
                        # Summary
                        st.subheader("📊 Conversion Summary")
                        summary_data = {
                            'Total Files': result['summary']['total_files'],
                            'Successful': result['summary']['successful'],
                            'Failed': result['summary']['failed'],
                            'File Types': str(result['summary']['file_types'])
                        }
                        st.dataframe(pd.DataFrame([summary_data]), use_container_width=True)
                        
                        # Individual files
                        st.subheader("📋 Converted Files")
                        for idx, file_result in enumerate(result['files'], 1):
                            with st.expander(f"📄 {file_result['file_name']} ({file_result['file_type']})"):
                                st.json(file_result['data'])
                                
                                json_str = json.dumps(file_result['data'], indent=2)
                                st.download_button(
                                    label="Download JSON",
                                    data=json_str,
                                    file_name=f"{file_result['file_name']}.json",
                                    mime="application/json",
                                    key=f"dl_{idx}"
                                )
                    
                    else:
                        st.error(f"Upload failed: {response.text}")
                
                except requests.exceptions.Timeout:
                    st.error("⏱️ Request timeout - files may be too large")
                except Exception as e:
                    st.error(f"Error: {str(e)}")


with tab3:
    st.subheader("Upload & Analyze")
    st.write("Upload file and send directly to SAFARI AI analyzer")
    
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["pdf", "docx", "doc", "xlsx", "xls", "jpg", "jpeg", "png", "bmp", "tiff", "csv"],
            key="analyze_file"
        )
    
    with col2:
        analysis_type = st.selectbox(
            "Analysis Type",
            ["general", "budget", "procurement", "expense", "cross_channel"]
        )
    
    if uploaded_file is not None:
        if st.button("🚀 Upload & Analyze"):
            with st.spinner("Converting and analyzing..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getbuffer())}
                    params = {"analysis_type": analysis_type}
                    
                    response = requests.post(
                        "http://localhost:8000/api/upload/analyze",
                        files=files,
                        params=params,
                        timeout=30
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("✅ File converted!")
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("File", result.get('file_name'))
                        with col2:
                            st.metric("Type", result.get('file_type'))
                        with col3:
                            st.metric("Analysis", analysis_type)
                        
                        st.subheader("📋 JSON Data Ready for Analysis")
                        st.json(result.get('json_data', {}))
                        
                        st.info(f"Next Step: {result.get('next_step', 'Send to analyzer')}")
                        
                        # Download JSON
                        json_str = json.dumps(result.get('json_data', {}), indent=2)
                        st.download_button(
                            label="📥 Download JSON",
                            data=json_str,
                            file_name=f"{uploaded_file.name}.json",
                            mime="application/json"
                        )
                    
                    else:
                        st.error(f"Failed: {response.text}")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")


with tab4:
    st.subheader("📖 About File Upload & Conversion")
    
    st.markdown("""
    ### Supported Formats
    
    ✅ **PDF** (.pdf)
    - Text extraction from all pages
    - Metadata preservation
    - Perfect for reports, budgets, and documents
    
    ✅ **Word Documents** (.docx, .doc)
    - Paragraph extraction
    - Table extraction as structured data
    - Style and formatting info
    
    ✅ **Excel Spreadsheets** (.xlsx, .xls)
    - All sheets converted to records
    - Column names and data types
    - Perfect for budget and procurement data
    
    ✅ **Images** (.jpg, .png, .bmp, .tiff)
    - OCR text extraction
    - Image metadata (dimensions, format)
    - Great for invoices and documents with images
    
    ✅ **CSV Files** (.csv)
    - All rows and columns preserved
    - Data type detection
    - Null value tracking
    
    ### How It Works
    
    1. **Upload** your file through the interface
    2. **Convert** to JSON format automatically
    3. **Download** JSON or send to analyzer
    4. **Analyze** using SAFARI AI models
    
    ### JSON Structure
    
    Each file is converted to a JSON object with:
    - **data**: The extracted content
    - **metadata**: File info (size, format, etc.)
    - **file_name**: Original filename
    - **file_type**: PDF/WORD/EXCEL/IMAGE/CSV
    
    """)
    
    # Show supported formats from backend
    if st.button("🔄 Refresh Supported Formats"):
        try:
            response = requests.get("http://localhost:8000/api/upload/supported-formats")
            if response.status_code == 200:
                formats = response.json()
                st.json(formats)
        except:
            st.error("Could not fetch formats from backend")


# Footer
st.divider()
st.markdown("""
---
**SAFARI AI File Upload Center** | Convert any document to JSON for intelligent analysis
""")
