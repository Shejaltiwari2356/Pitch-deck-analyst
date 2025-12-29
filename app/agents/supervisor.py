import os
from typing import Literal
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()

# 1. Define the Structured Output for Routing
class RouteResponse(BaseModel):
    """The supervisor's decision on which agent should handle the next step."""
    next: Literal["Auditor", "Researcher", "Persona_VC", "FINISH"] = Field(
        description="The next specialist to invoke. Select 'FINISH' only when the audit, market research, and persona interrogation are all complete."
    )
    reasoning: str = Field(
        description="A brief explanation of why this agent was chosen."
    )

class VC_Supervisor:
    def __init__(self):
        # We use Gemini 1.5 Pro for high-level reasoning and decision making
        self.model = ChatGoogleGenerativeAI(
            model="gemini-2.5-pro",
            temperature=0,
            streaming=False
        )
        # Force the model to output the specific RouteResponse structure
        self.planner = self.model.with_structured_output(RouteResponse)

    async def invoke_supervisor(self, state):
        """
        Decision-making node that evaluates the 'OverallState'.
        """
        system_prompt = (
            "You are the Managing Director of an Elite Venture Capital firm. "
            "Your goal is to ensure a startup is 100% investment-round ready. "
            "\n\nSPECIALISTS UNDER YOUR COMMAND:"
            "\n1. Auditor: Best for finding internal logic gaps, 'hockey stick' revenue flaws, and jargon."
            "\n2. Researcher: Best for 'Competitor Ghosting' and real-time market fact-checking via Tavily."
            "\n3. Persona_VC: Best for simulating a 'Skeptic', 'Technologist', or 'Financial Hawk' to grill the founder."
            "\n\nGUIDELINES:"
            "\n- If a new deck is uploaded, start with the Auditor."
            "\n- If the Auditor has flagged issues, send it to the Researcher to see if the market data contradicts the founder."
            "\n- Once internal and external audits are done, send it to Persona_VC for the final interrogation."
            "\n- Only return 'FINISH' when you have a complete audit, market report, and Q&A session."
        )

        # We pass the message history to the supervisor so it knows what has been done
        messages = [SystemMessage(content=system_prompt)] + state["messages"]
        
        # The supervisor makes the routing decision
        decision = await self.planner.ainvoke(messages)
        
        # In LangGraph, we return the decision which is then used in a conditional edge
        return {
            "next_step": decision.next,
            "messages": [HumanMessage(content=f"Supervisor Decision: {decision.reasoning}", name="Supervisor")]
        }