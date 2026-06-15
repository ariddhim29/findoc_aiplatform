import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Configuration
import os
API_BASE_URL = os.getenv("API_BASE_URL", "http://financial-docs-api:8000/api")

# Page configuration — must be the first Streamlit call
st.set_page_config(
    page_title="Financial Document AI Platform",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for styled message boxes
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: bold; color: #1f77b4; }
    .upload-section { background-color: #f0f2f6; padding: 2rem; border-radius: 10px; }
    .chat-message { padding: 1rem; border-radius: 10px; margin-bottom: 1rem; }
    .user-message { background-color: #e3f2fd; border-left: 4px solid #1f77b4; color: #000; }
    .assistant-message { background-color: #f1f8e9; border-left: 4px solid #4caf50; color: #000; }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", [
    "Upload Documents",
    "Document List",
    "Query Documents",
    "Financial Summary"
])


def upload_document_page():
    st.markdown('<div class="main-header">📤 Upload Financial Documents</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload a PDF financial document (invoice, bank statement, P&L report, GST filing)",
        type=['pdf'],
        help="Supported formats: PDF only"
    )

    if uploaded_file:
        st.success(f"File selected: {uploaded_file.name}")

        if st.button("Upload & Process", type="primary"):
            with st.spinner("Uploading document..."):
                files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                try:
                    response = requests.post(f"{API_BASE_URL}/upload", files=files)
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"Document uploaded! ID: {result['document_id']}")

                        st.info("Starting document processing...")
                        process_response = requests.post(
                            f"{API_BASE_URL}/process/{result['document_id']}"
                        )
                        if process_response.status_code == 200:
                            st.success("Processing started! Check the Document List page for status.")
                        else:
                            st.warning("Upload successful, but processing failed to start.")
                    else:
                        st.error(f"Upload failed: {response.text}")
                except Exception as e:
                    st.error(f"Error uploading document: {str(e)}")


def document_list_page():
    st.markdown('<div class="main-header">📋 Document List</div>', unsafe_allow_html=True)

    try:
        response = requests.get(f"{API_BASE_URL}/documents")
        if response.status_code == 200:
            documents = response.json()

            if not documents:
                st.info("No documents uploaded yet.")
                return

            df_data = []
            for doc in documents:
                df_data.append({
                    "ID": doc['id'][:8] + "...",
                    "File Name": doc['file_name'],
                    "Type": doc['document_type'],
                    "Status": doc['status'],
                    "Upload Date": datetime.fromisoformat(doc['upload_date']).strftime("%Y-%m-%d %H:%M")
                })

            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)

            st.subheader("Document Details")
            selected_doc = st.selectbox(
                "Select a document to view details",
                options=documents,
                format_func=lambda x: f"{x['file_name']} ({x['status']})"
            )

            if selected_doc:
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Status", selected_doc['status'])
                    st.metric("Document Type", selected_doc['document_type'])
                with col2:
                    st.metric("Upload Date", datetime.fromisoformat(
                        selected_doc['upload_date']).strftime("%Y-%m-%d"))
                    if selected_doc['processed_date']:
                        st.metric("Processed Date", datetime.fromisoformat(
                            selected_doc['processed_date']).strftime("%Y-%m-%d"))

                if st.button("View Extracted Data"):
                    detail_response = requests.get(f"{API_BASE_URL}/documents/{selected_doc['id']}")
                    if detail_response.status_code == 200:
                        detail = detail_response.json()
                        st.json(detail['extracted_data'])
        else:
            st.error(f"Failed to fetch documents: {response.text}")
    except Exception as e:
        st.error(f"Error fetching documents: {str(e)}")


def query_documents_page():
    st.markdown('<div class="main-header">🔍 Query Documents</div>', unsafe_allow_html=True)
    st.subheader("Ask questions about your financial documents")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(
                f'<div class="chat-message user-message"><strong>You:</strong> {message["content"]}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="chat-message assistant-message"><strong>AI:</strong> {message["content"]}</div>',
                unsafe_allow_html=True
            )

    query = st.text_input("Enter your question:", key="query_input")

    col1, col2 = st.columns([1, 5])
    with col1:
        n_results = st.number_input("Top K results", min_value=1, max_value=10, value=5)

    if st.button("Ask", type="primary") and query:
        st.session_state.chat_history.append({"role": "user", "content": query})

        with st.spinner("Searching documents..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/query",
                    json={"query": query, "n_results": n_results}
                )

                if response.status_code == 200:
                    result = response.json()
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result['answer']
                    })

                    if result['sources']:
                        st.subheader("Sources")
                        for i, source in enumerate(result['sources'], 1):
                            with st.expander(f"Source {i} (Relevance: {source['relevance']:.2f})"):
                                st.text(source['text'])
                                st.json(source['metadata'])

                    st.rerun()
                else:
                    st.error(f"Query failed: {response.text}")
            except Exception as e:
                st.error(f"Error querying documents: {str(e)}")

    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()


def financial_summary_page():
    st.markdown('<div class="main-header">📊 Financial Summary</div>', unsafe_allow_html=True)

    try:
        response = requests.get(f"{API_BASE_URL}/summary")
        if response.status_code == 200:
            summary = response.json()

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Documents", summary['total_documents'])
            with col2:
                st.metric("Total Invoices", summary['total_invoices'])
            with col3:
                st.metric("Total Invoice Amount", f"${summary['total_invoice_amount']:,.2f}")
            with col4:
                st.metric("Total Transactions", summary['total_transactions'])

            st.subheader("Documents by Type")
            doc_types = summary['documents_by_type']
            if doc_types:
                df_types = pd.DataFrame(list(doc_types.items()), columns=['Type', 'Count'])
                st.bar_chart(df_types.set_index('Type'))
            else:
                st.info("No documents to display.")
        else:
            st.error(f"Failed to fetch summary: {response.text}")
    except Exception as e:
        st.error(f"Error fetching summary: {str(e)}")


# Page routing
if page == "Upload Documents":
    upload_document_page()
elif page == "Document List":
    document_list_page()
elif page == "Query Documents":
    query_documents_page()
elif page == "Financial Summary":
    financial_summary_page()