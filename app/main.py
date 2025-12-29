import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from app.graph import vc_graph

load_dotenv()

st.set_page_config(page_title="VC Agentic Auditor", layout="wide")
st.title("🛡️ VC Agentic Auditor (Multi-Startup)")

uploaded_files = st.file_uploader("Upload Pitch Decks", accept_multiple_files=True, type=['pptx', 'pdf'])

if st.button("Audit All Startups"):
    if uploaded_files:
        # Ensure directory exists
        os.makedirs("data/uploads", exist_ok=True)
        
        paths = []
        for f in uploaded_files:
            p = f"data/uploads/{f.name}"
            with open(p, "wb") as save_f:
                save_f.write(f.getbuffer())
            paths.append(p)
        
        with st.status("Analyzing Decks in Parallel...", expanded=True) as status:
            # Initialize state keys to avoid KeyErrors
            initial_state = {
                "input_file_paths": paths, 
                "final_analyses": [],
                "comparative_report": "Initializing report..."
            }
            result = asyncio.run(vc_graph.ainvoke(initial_state))
            status.update(label="Analysis Complete!", state="complete")

        st.header("Comparative Report")
        # Safe access using .get()
        report_text = result.get("comparative_report", "Report generation failed. Please check logs.")
        st.info(report_text)

        for item in result.get("final_analyses", []):
            with st.expander(f"Analysis: {item['startup_name']}"):
                st.subheader("Auditor Critique")
                st.write(item.get('audit_results', 'No audit available.'))
                st.subheader("Market Intel")
                st.markdown(item.get('market_intel', 'No market research available.'))
    else:
        st.warning("Please upload at least one file.")