from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from src.models.agent_state import AgentState
from src.models.schemas import AnalyzedRequirements
from src.utils.config import Config
from typing import Dict, Any

def requirements_analyzer_node(state: AgentState) -> Dict[str, Any]:
    """
    Agent 1: Analyze requirements from user prompt
    """
    messages = state.get("messages", [])
    messages.append("Agent 1: Analyzing requirements")
    
    llm = ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=0.7
    )
    
    prompt = state["request"].prompt
    
    system_prompt = """You are a requirements analyzer for AI image generation.
    Extract structured requirements from the user's natural language prompt.
    
    Return a JSON object with:
    - subject: Main subject/object to generate
    - style: Visual style desired
    - mood: Emotional tone
    - technical_specs: Object with preferred_lighting, preferred_angle, color_preferences, composition_notes
    - raw_prompt: The original user prompt
    
    Be specific and detailed. If something is not mentioned, make reasonable inferences based on context."""
    
    chain = llm | JsonOutputParser()
    
    result = chain.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Analyze this prompt: {prompt}")
    ])
    
    result["raw_prompt"] = prompt
    
    analyzed = AnalyzedRequirements(**result)
    messages.append(f"Requirements analyzed: {analyzed.subject}, {analyzed.style}, {analyzed.mood}")
    
    return {
        "analyzed_requirements": analyzed,
        "messages": messages
    }
