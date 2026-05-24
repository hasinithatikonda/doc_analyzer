import os
import streamlit as st
from typing import Dict, Any, List

def inject_css():
    """Reads the custom CSS stylesheet and injects it into the Streamlit session."""
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Fallback inline basic styles if styles.css is missing
        st.markdown(
            """
            <style>
            .main-header { font-size: 2.5rem; font-weight: 800; background: linear-gradient(135deg, #4f46e5, #7c3aed); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-align: center; }
            .sub-header { color: #64748b; text-align: center; font-size: 1.1rem; }
            </style>
            """,
            unsafe_allow_html=True
        )

def render_header():
    """Renders the beautiful gradient header and subtitle."""
    st.markdown("<h1 class='main-header'>Multimodal Document Analyzer</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Extract insights, chat with your files, and generate reports using Groq Llama 3.3</p>", unsafe_allow_html=True)

def render_metadata_grid(metadata: Dict[str, Any], ocr_used: bool):
    """Renders the file statistics/metadata in a beautiful grid of metrics."""
    st.markdown("### 📊 Document Metadata")
    
    # Select key metrics to display in boxes
    file_name = metadata.get("File Name", "Unknown")
    file_size = metadata.get("File Size", "0 B")
    file_format = metadata.get("File Extension", "Unknown")
    word_count = metadata.get("Word Count", 0)
    page_count = metadata.get("Page Count", "N/A")
    
    ocr_status_badge = (
        "<span class='status-badge status-badge-success'>✨ OCR Active</span>"
        if ocr_used else
        "<span class='status-badge' style='background-color:#e2e8f0; color:#475569;'>⚡ Digital Text</span>"
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(
            f"""
            <div class="stat-item">
                <div class="stat-value">{file_format}</div>
                <div class="stat-label">File Format</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            f"""
            <div class="stat-item">
                <div class="stat-value">{file_size}</div>
                <div class="stat-label">File Size</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            f"""
            <div class="stat-item">
                <div class="stat-value">{word_count:,}</div>
                <div class="stat-label">Word Count</div>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
    st.markdown(
        f"""
        <div class="glass-card" style="margin-top: 1rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <strong>File Name:</strong> <code>{file_name}</code>
                {ocr_status_badge}
            </div>
            <div style="margin-top: 0.5rem; font-size: 0.9rem; color: #64748b;">
                <strong>Pages:</strong> {page_count} | 
                <strong>Metadata Extracted:</strong> {len(metadata)} fields
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_tesseract_warning():
    """Renders a beautiful troubleshooting card helping users set up Tesseract OCR."""
    st.markdown(
        """
        <div class="glass-card" style="border-left: 5px solid #eab308; background-color: rgba(254, 243, 199, 0.15);">
            <h4 style="color:#b45309; margin-top:0;">⚠️ OCR Functionality Limited (Tesseract Not Found)</h4>
            <p style="font-size:0.9rem; margin-bottom:1rem;">
                Tesseract OCR is not installed or added to your system's PATH. 
                Images and scanned PDF pages cannot have their text extracted. 
                <strong>Regular text PDFs, DOCX, and TXT files will still parse perfectly.</strong>
            </p>
            <div style="font-size:0.85rem; background:rgba(255,255,255,0.7); padding:1rem; border-radius:8px;">
                <strong>How to enable OCR:</strong>
                <ol style="margin-top:0.5rem; padding-left:1.2rem;">
                    <li>Download the Windows Tesseract Installer from <a href="https://github.com/UB-Mannheim/tesseract/wiki" target="_blank">UB-Mannheim Wiki</a>.</li>
                    <li>Run the installer and note the install folder (typically <code>C:\\Program Files\\Tesseract-OCR</code>).</li>
                    <li>Add that path to your system environment variables (PATH), or restart this application after installing. The analyzer will attempt to auto-detect it.</li>
                </ol>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_chat_bubble(message: str, role: str):
    """Renders a chat message inside a beautiful speech bubble matching user or assistant styles."""
    bubble_class = "chat-bubble-user" if role == "user" else "chat-bubble-assistant"
    align_style = "display: flex; justify-content: flex-end;" if role == "user" else "display: flex; justify-content: flex-start;"
    
    st.markdown(
        f"""
        <div style="{align_style} width: 100%; margin-bottom: 0.75rem;">
            <div class="chat-bubble {bubble_class}">
                <div>{message}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
