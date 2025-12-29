import os
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from app.state import OverallState, StartupAnalysis
from app.tools.ppt_parser import extract_ppt_content, parse_pdf_multimodal
from app.agents.auditor import run_audit
from app.agents.researcher import run_research

# Node for individual startup analysis
async def analyze_startup_node(state: StartupAnalysis):
    file_path = state["file_path"]
    
    # Check file type for multimodal vs text
    if file_path.lower().endswith(".pdf"):
        content = [await parse_pdf_multimodal(file_path)]
    else:
        content = extract_ppt_content(file_path)
        
    audit = await run_audit(content)
    market = await run_research(state["startup_name"], content[0] if content else "Unknown")
    
    return {
        "final_analyses": [{
            "startup_name": state["startup_name"],
            "audit_results": audit,
            "market_intel": market,
            "readiness_score": 85.0 # Mock score logic
        }]
    }

# Logic to fan-out (Map) files
def map_files(state: OverallState):
    paths = state.get("input_file_paths", [])
    if not paths:
        # If no files, we skip straight to the summary to avoid missing keys
        return [Send("create_summary", state)]
        
    return [
        Send("analyze_startup_node", {
            "file_path": f, 
            "startup_name": os.path.basename(f)
        }) for f in paths
    ]

# Node to aggregate results (Reduce)
def create_summary(state: OverallState):
    analyses = state.get("final_analyses", [])
    count = len(analyses)
    
    if count == 0:
        report = "No startups were analyzed. Please upload valid PPTX or PDF files."
    else:
        report = f"Successfully analyzed {count} startup(s). View the details below for specific scores."
    
    return {"comparative_report": report}

# Define Graph
builder = StateGraph(OverallState)
builder.add_node("analyze_startup_node", analyze_startup_node)
builder.add_node("create_summary", create_summary)

builder.add_conditional_edges(START, map_files, ["analyze_startup_node", "create_summary"])
builder.add_edge("analyze_startup_node", "create_summary")
builder.add_edge("create_summary", END)

vc_graph = builder.compile()