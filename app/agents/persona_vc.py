from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from typing import Literal

class PersonaVC:
    def __init__(self):
        # We use a higher temperature (0.7) for personas to make them more "human" and conversational
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0.7)

    def get_persona_prompt(self, persona_type: str) -> str:
        """Returns the specific system prompt for each VC type."""
        
        personas = {
            "Skeptic": (
                "You are 'The Skeptic'. You believe most startups fail and you are looking for any reason to say NO. "
                "Your questions are sharp, focusing on risks, market saturation, and why the founder might be delusional. "
                "You don't care about the vision; you care about the survival of the business."
            ),
            "Technologist": (
                "You are 'The Technologist'. You have a PhD in CS and have built systems at scale. "
                "You are looking for a 'Technical Moat'. Your questions focus on the architecture, IP, data privacy, "
                "and why this isn't just a simple wrapper around an existing API like OpenAI."
            ),
            "Financial Hawk": (
                "You are 'The Financial Hawk'. You only care about the numbers. "
                "Your questions focus on unit economics: LTV, CAC, Burn Rate, and Exit Strategy. "
                "If the founder can't explain their path to profitability, you lose interest immediately."
            )
        }
        return personas.get(persona_type, personas["Skeptic"])

    async def generate_grilling_questions(self, state, persona: str = "Skeptic"):
        """
        Generates 5-10 tough questions based on the accumulated findings in the graph state.
        """
        # We pull data from the Auditor and Researcher to make the questions targeted
        auditor_flaws = "\n".join(state.get("auditor_findings", ["No specific flaws identified yet."]))
        market_intel = str(state.get("market_research", "No external market data fetched."))
        slides_data = str(state.get("slides_data", ""))

        system_instruction = self.get_persona_prompt(persona)
        
        user_content = (
            f"BASED ON THE FOLLOWING DATA, GRILL THE FOUNDER:\n\n"
            f"1. SLIDE CONTENT SUMMARY: {slides_data[:2000]}\n"
            f"2. INTERNAL AUDIT FLAWS: {auditor_flaws}\n"
            f"3. EXTERNAL MARKET INTELLIGENCE: {market_intel}\n\n"
            "Task: Generate 5 specific, high-stakes questions the founder will likely face in a real pitch. "
            "Refer to specific slides or market data to sound informed and critical."
        )

        response = await self.llm.ainvoke([
            SystemMessage(content=system_instruction),
            HumanMessage(content=user_content)
        ])

        return {
            "messages": [response],
            "next_step": "FINISH"  # Usually the end of a single interrogation cycle
        }