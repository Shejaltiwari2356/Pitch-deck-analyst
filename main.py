import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from app.graph import vc_graph

load_dotenv()

st.title("🛡️ VC Agentic Auditor")

uploaded_files = st.file_uploader("Upload Decks", accept_multiple_files=True, type=['pptx', 'pdf'])

if st.button("Run Audit"):
    if uploaded_files:
        os.makedirs("data/uploads", exist_ok=True)
        paths = []
        for f in uploaded_files:
            p = f"data/uploads/{f.name}"; paths.append(p)
            with open(p, "wb") as save_f: save_f.write(f.getbuffer())
        
        result = asyncio.run(vc_graph.ainvoke({
            "input_file_paths": paths, 
            "final_analyses": [],
            "comparative_report": ""
        }))

        st.info(result.get("comparative_report"))
        for item in result.get("final_analyses", []):
            with st.expander(f"⭐ {item['startup_name']}"):
                st.write(item['audit_results'])
                st.markdown(item['market_intel'])