import streamlit as st
import traceback
import pandas as pd
from config import DEFAULT_MODEL, SUPPORTED_MODELS, get_api_key, set_api_key
from services.document_service import DocumentService
from services.llm_service import LLMService
from services.report_generator import ReportGenerator
from parsers.ocr_parser import OCRParser
from ui.components import inject_css, render_header, render_metadata_grid, render_tesseract_warning

# 1. Page Configuration (Must be first Streamlit call)
st.set_page_config(
    page_title="Multimodal Document Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Session State Initialization
if "document_data" not in st.session_state:
    st.session_state.document_data = None
if "summary_data" not in st.session_state:
    st.session_state.summary_data = None
if "insight_data" not in st.session_state:
    st.session_state.insight_data = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "last_uploaded_file" not in st.session_state:
    st.session_state.last_uploaded_file = None
if "api_key_valid" not in st.session_state:
    st.session_state.api_key_valid = None

# 3. Inject CSS Styles
inject_css()

# 4. Sidebar configuration
with st.sidebar:
    st.markdown("### ⚙️ Settings & Configuration")
    
    # API Key management
    env_key = get_api_key()
    has_env_key = bool(env_key.strip())
    
    if has_env_key:
        st.info("🔑 API Key loaded from environment.")
        api_key_input = st.text_input(
            "Override Groq API Key",
            type="password",
            placeholder="Enter key to override...",
            help="Your environment API key is active. Enter a key here to override it."
        )
        effective_key = api_key_input.strip() if api_key_input.strip() else env_key
    else:
        api_key_input = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Enter your Groq API key to activate the analyzer."
        )
        effective_key = api_key_input.strip()
        
    # Set the effective key in environment for LLM Service
    if effective_key:
        set_api_key(effective_key)
        
    # Reset connection test if the effective key has changed
    if "last_effective_key" not in st.session_state:
        st.session_state.last_effective_key = None
        
    if st.session_state.last_effective_key != effective_key:
        st.session_state.api_key_valid = None
        st.session_state.last_effective_key = effective_key
    
    # Model Selection
    selected_model = st.selectbox(
        "Select Model",
        options=list(SUPPORTED_MODELS.keys()),
        format_func=lambda x: SUPPORTED_MODELS[x],
        index=0,
        help="Llama 3.3 70B is recommended for complex reasoning and document understanding."
    )
    
    st.markdown("---")
    
    # System Status Indicators
    st.markdown("### 🟢 System Status")
    
    # Test LLM Service connection
    if effective_key:
        try:
            llm_test = LLMService(api_key=effective_key)
            # Basic connection test caching (simple test to avoid querying too much)
            if st.session_state.api_key_valid is None:
                st.session_state.api_key_valid = llm_test.test_connection(model=selected_model)
                
            if st.session_state.api_key_valid:
                st.success("Groq Connection: ONLINE")
            else:
                st.error("Groq Connection: FAILED (Check API Key)")
        except Exception:
            st.error("Groq Client: ERROR")
            st.session_state.api_key_valid = False
    else:
        st.warning("Groq Key: MISSING")
        st.session_state.api_key_valid = False
        
    # Tesseract OCR status
    ocr_available = OCRParser.is_available()
    if ocr_available:
        st.success("Tesseract OCR: READY")
    else:
        st.warning("Tesseract OCR: UNAVAILABLE")
        
    st.markdown("---")
    st.markdown(
        "<div style='font-size: 0.8rem; text-align: center; color: #64748b;'>"
        "Multimodal Document Analyzer v1.0.0<br>Powered by Groq & PyMuPDF"
        "</div>",
        unsafe_allow_html=True
    )

# 5. Main Application Header
render_header()

# Render OCR Warning in main body if unavailable
if not ocr_available:
    render_tesseract_warning()

# 6. File Uploader Layout
st.markdown("### 📥 Upload Document")
uploaded_file = st.file_uploader(
    "Choose a file to analyze",
    type=["pdf", "docx", "txt", "png", "jpg", "jpeg", "tiff", "bmp", "webp"],
    help="Upload PDFs, Word files, text files, or image scans."
)

# 7. File Upload State Handler
if uploaded_file is not None:
    file_name = uploaded_file.name
    file_bytes = uploaded_file.read()
    
    # Reset session state elements if a brand new file is uploaded
    if st.session_state.last_uploaded_file != file_name:
        st.session_state.document_data = None
        st.session_state.summary_data = None
        st.session_state.insight_data = None
        st.session_state.chat_history = []
        st.session_state.last_uploaded_file = file_name
        
    # Parse document if not already parsed
    if st.session_state.document_data is None:
        with st.spinner("🔍 Reading document structures and parsing text... Please wait."):
            try:
                st.session_state.document_data = DocumentService.parse_document(file_bytes, file_name)
                st.toast("✅ File parsed successfully!", icon="📄")
            except Exception as e:
                st.error(f"Failed parsing document: {str(e)}")
                st.code(traceback.format_exc(), language="python")
                st.stop()
                
    # Document parsing succeeded, fetch main document metrics
    doc_data = st.session_state.document_data
    text = doc_data["text"]
    metadata = doc_data["metadata"]
    tables = doc_data["tables"]
    ocr_used = doc_data["ocr_used"]
    
    # Handle empty files
    if not text.strip():
        st.error("The document contains no readable text. If this is a scanned file or image, please make sure Tesseract OCR is installed.")
        st.stop()
        
    # Render layout metrics
    render_metadata_grid(metadata, ocr_used)
    
    # Validate API Key before proceeding to analysis
    if not st.session_state.api_key_valid:
        st.info("⚠️ Please enter a valid Groq API Key in the sidebar to run the automated summary, chat, and entity extractors.")
        st.stop()
        
    # 8. Lazy-load AI Summaries and Insights
    if st.session_state.summary_data is None or st.session_state.insight_data is None:
        with st.spinner("🤖 Prompting Llama 3.3 for summaries, critical insights, and key entities..."):
            try:
                llm = LLMService(api_key=effective_key)
                # Query summaries and insights in parallel (synchronously sequence for simplicity)
                st.session_state.summary_data = llm.summarize_document(text, model=selected_model)
                st.session_state.insight_data = llm.extract_insights_and_entities(text, model=selected_model)
                st.toast("⚡ AI Analysis loaded!", icon="🧠")
            except Exception as e:
                st.error(f"Error communicating with Groq API: {str(e)}")
                st.stop()
                
    summary_data = st.session_state.summary_data
    insight_data = st.session_state.insight_data
    
    # 9. Main Action Tabs
    tab_summary, tab_chat, tab_insights, tab_text, tab_export = st.tabs([
        "📝 Executive Summary",
        "💬 Interactive Chat",
        "🧠 Insights & Entities",
        "🔍 Document Explorer",
        "📤 Export Report"
    ])
    
    # --- TAB 1: EXECUTIVE SUMMARY ---
    with tab_summary:
        st.markdown(
            f"""
            <div class="glass-card">
                <span style="font-size: 0.85rem; font-weight: bold; color: #4338ca; text-transform: uppercase;">{summary_data.get('document_type', 'Document')}</span>
                <h3 style="margin-top: 0.2rem; margin-bottom: 0.8rem; color: #1e1b4b;">Executive Summary</h3>
                <p style="font-size: 1.05rem; line-height: 1.6; color: #334155;">{summary_data.get('summary', 'Summary not available.')}</p>
                <div style="margin-top: 1rem; font-size: 0.9rem; color: #64748b;">
                    <strong>Tone of Voice:</strong> <span class="status-badge" style="background-color: #f1f5f9; color: #475569;">{summary_data.get('tone', 'Informative')}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("### 📌 Key Takeaways")
        takeaways = summary_data.get("takeaways", [])
        if takeaways:
            for item in takeaways:
                label = item.get("takeaway") or item.get("point") or item.get("description") or str(item) if isinstance(item, dict) else str(item)
                st.markdown(f"✅ {label}")
        else:
            st.info("No key takeaways identified.")
            
    # --- TAB 2: INTERACTIVE CHAT ---
    with tab_chat:
        st.markdown("### 💬 Chat with your Document")
        st.markdown("Ask specific questions about details, clauses, or figures. Answers are grounded directly in the document.")
        
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for chat in st.session_state.chat_history:
                with st.chat_message(chat["role"]):
                    st.write(chat["content"])
                    
        # Handle chat query submission
        if question := st.chat_input("Ask a question about the document..."):
            # Render user query instantly
            with chat_container:
                with st.chat_message("user"):
                    st.write(question)
                    
            # Record in state
            st.session_state.chat_history.append({"role": "user", "content": question})
            
            # Generate response from Groq
            with st.spinner("Thinking..."):
                try:
                    llm = LLMService(api_key=effective_key)
                    answer = llm.chat_with_document(
                        document_text=text,
                        question=question,
                        history=st.session_state.chat_history[:-1], # pass previous turns
                        model=selected_model
                    )
                    
                    with chat_container:
                        with st.chat_message("assistant"):
                            st.write(answer)
                            
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})
                    st.rerun()
                except Exception as e:
                    st.error(f"Chat error: {str(e)}")

    # --- TAB 3: INSIGHTS & ENTITIES ---
    with tab_insights:
        col_ins, col_act = st.columns(2)
        
        with col_ins:
            st.markdown("### 🧠 Critical Insights")
            insights = insight_data.get("insights", [])
            if insights:
                for item in insights:
                    label = item.get("insight") or item.get("finding") or item.get("description") or str(item) if isinstance(item, dict) else str(item)
                    st.markdown(
                        f"""
                        <div class="glass-card" style="border-left: 4px solid #7c3aed;">
                            {label}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                st.info("No specific business insights extracted.")
                
        with col_act:
            st.markdown("### 📋 Actions & Milestones")
            action_items = insight_data.get("action_items", [])
            if action_items:
                for idx, item in enumerate(action_items):
                    if isinstance(item, dict):
                        task = item.get("task") or item.get("description") or item.get("action") or str(item)
                        assignee = item.get("assignee") or item.get("responsible")
                        deadline = item.get("deadline") or item.get("due_date") or item.get("due")
                        
                        label = task
                        meta = []
                        if assignee and assignee.lower() not in ["unassigned", "none", "n/a"]:
                            meta.append(f"👤 {assignee}")
                        if deadline and deadline.lower() not in ["no deadline", "none", "n/a"]:
                            meta.append(f"📅 {deadline}")
                        if meta:
                            label += " (" + ", ".join(meta) + ")"
                    else:
                        label = str(item)
                        
                    st.checkbox(label, key=f"action_{idx}")
            else:
                st.info("No actionable next-steps identified in this document.")
                
        st.markdown("---")
        st.markdown("### 🏷️ Identified Key Entities")
        entities = insight_data.get("entities", [])
        if entities:
            # Format entities to a pandas dataframe for sleek representation
            ent_df = pd.DataFrame(entities)
            # Standardize columns names
            ent_df.columns = [col.capitalize() for col in ent_df.columns]
            st.dataframe(ent_df, use_container_width=True, hide_index=True)
        else:
            st.info("No key entities (Organizations, People, Locations, Metrics) identified.")
            
        # Display extracted document tables if any exist
        if tables:
            st.markdown("---")
            st.markdown("### 📅 Extracted Document Tables")
            for t in tables:
                page_label = f"Page {t.get('page')}, " if "page" in t else ""
                st.markdown(f"**Table {t.get('table_index')}** ({page_label}Raw Data)")
                
                # Format to dataframe
                table_data = t.get("data", [])
                if table_data:
                    try:
                        # Use first row as header if size aligns
                        headers = table_data[0]
                        rows = table_data[1:]
                        if len(headers) == len(rows[0]) if rows else True:
                            df = pd.DataFrame(rows, columns=headers)
                        else:
                            df = pd.DataFrame(table_data)
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    except Exception:
                        st.write(table_data)
                st.markdown("")

    # --- TAB 4: DOCUMENT EXPLORER ---
    with tab_text:
        st.markdown("### 🔍 Raw Extracted Text")
        st.markdown("Search and inspect the raw text extracted from the document.")
        
        # Simple search filter
        search_query = st.text_input("Filter text by query", placeholder="Type a keyword to find...")
        
        if search_query:
            filtered_lines = [
                line for line in text.splitlines() 
                if search_query.lower() in line.lower()
            ]
            st.markdown(f"Found **{len(filtered_lines)}** matching lines:")
            if filtered_lines:
                st.code("\n".join(filtered_lines[:100]), language="text")
                if len(filtered_lines) > 100:
                    st.warning("Output truncated. Only showing first 100 matches.")
            else:
                st.info("No matches found.")
        else:
            # Render complete document scroll box
            st.text_area("Extracted Document Stream", value=text, height=450, disabled=True)
            
    # --- TAB 5: EXPORT REPORT ---
    with tab_export:
        st.markdown("### 📤 Download Compiled Reports")
        st.markdown("Export all structured summaries, entity registers, and action items as local files.")
        
        # Pre-compile the files in session
        md_content = ReportGenerator.generate_markdown(file_name, summary_data, insight_data)
        html_content = ReportGenerator.generate_html(file_name, summary_data, insight_data)
        
        col_md, col_html = st.columns(2)
        
        with col_md:
            st.markdown(
                """
                <div class="glass-card" style="text-align: center;">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📝</div>
                    <h4>Markdown Format</h4>
                    <p style="font-size: 0.85rem; color:#64748b; margin-bottom: 1.5rem;">
                        Best for copy-pasting into Notion, Obsidian, GitHub, or documentation portals.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.download_button(
                label="📥 Download Markdown Report",
                data=md_content,
                file_name=f"analysis_report_{file_name.replace('.', '_')}.md",
                mime="text/markdown",
                use_container_width=True
            )
            
        with col_html:
            st.markdown(
                """
                <div class="glass-card" style="text-align: center;">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🌐</div>
                    <h4>HTML Format</h4>
                    <p style="font-size: 0.85rem; color:#64748b; margin-bottom: 1.5rem;">
                        Printable format. Open directly in any web browser and Save as PDF.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.download_button(
                label="📥 Download HTML Report",
                data=html_content,
                file_name=f"analysis_report_{file_name.replace('.', '_')}.html",
                mime="text/html",
                use_container_width=True
            )
else:
    # Render empty-state dashboard
    st.markdown(
        """
        <div class="glass-card" style="text-align: center; padding: 4rem 2rem; margin-top: 1rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">📄</div>
            <h3 style="color: #1e1b4b; margin-top:0;">No Document Uploaded</h3>
            <p style="color: #64748b; max-width: 600px; margin: 0 auto 2rem auto; font-size: 1.05rem;">
                Select a PDF, DOCX, TXT file, or image from your computer to analyze. 
                We will parse the text, structure any tables, perform OCR if scanned, 
                and run summaries using Groq.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
