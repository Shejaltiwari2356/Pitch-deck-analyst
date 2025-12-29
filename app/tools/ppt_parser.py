import os
import base64
from typing import List
from pptx import Presentation
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

def extract_ppt_content(file_path: str) -> List[str]:
    """Extracts text from PPTX slides."""
    if not os.path.exists(file_path): return []
    try:
        prs = Presentation(file_path)
        return [f"Slide {i+1}: " + " ".join([s.text for s in slide.shapes if hasattr(s, 'text')]) 
                for i, slide in enumerate(prs.slides)]
    except: return []

async def parse_pdf_multimodal(file_path: str) -> str:
    """Gemini 2.5 Pro 'sees' the PDF content."""
    # Using your exact .env key name here
    api_key = os.getenv("GOOGLE_API_KEY")
    model = ChatGoogleGenerativeAI(model="gemini-2.5-pro", google_api_key=api_key)
    
    with open(file_path, "rb") as f:
        doc_data = base64.b64encode(f.read()).decode("utf-8")

    message = HumanMessage(content=[
        {"type": "text", "text": "Analyze this deck. Describe all charts, graphs, and text."},
        {"type": "image_url", "image_url": {"url": f"data:application/pdf;base64,{doc_data}"}}
    ])
    response = await model.ainvoke([message])
    return response.content