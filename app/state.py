from typing import Annotated, TypedDict, List, Dict, Any
import operator

class StartupAnalysis(TypedDict):
    file_path: str
    startup_name: str
    audit_results: str
    market_intel: str
    readiness_score: float

class OverallState(TypedDict):
    input_file_paths: List[str]
    final_analyses: Annotated[List[StartupAnalysis], operator.add]
    comparative_report: str