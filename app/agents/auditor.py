import os
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

async def run_audit(slides_content: List[str]):
    # Initializing inside the function ensures the .env is loaded first
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-pro", 
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
    context = "\n".join(slides_content)
    prompt = f"Act as a VC Auditor. Find flaws and 'Investment Killers' in this deck:\n\n{context}"
    
    response = await llm.ainvoke([
        SystemMessage(content="You are a ruthless but fair VC Partner."),
        HumanMessage(content=prompt)
    ])
    return response.content