from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from src.models.agent_state import AgentState
from src.models.schemas import FIBOJsonParams
from src.utils.config import Config
from typing import Dict, Any
import json

def quality_analyzer_node(state: AgentState) -> Dict[str, Any]:
    """
    Agent 4: Analyze quality and suggest improvements (self-improving loop)
    """
    messages = state.get("messages", [])
    iteration = state.get("current_iteration", 1)
    messages.append(f"Agent 4: Analyzing quality (iteration {iteration})")
    
    llm = ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=0.7
    )
    
    requirements = state["analyzed_requirements"]
    current_params = state["refined_params"]
    
    system_prompt = """You are a quality analyzer for AI image generation.
    Evaluate if the parameters will produce the desired output.
    
    Return JSON with:
    - quality_score: float 0.0-1.0 (>0.8 means ready for generation)
    - alignment_with_requirements: string explanation
    - improvements_needed: array of specific improvements
    - refined_params: object with improved parameters (only if quality_score < 0.8)
    - ready_for_generation: boolean (true if quality_score >= 0.8)
    """
    
    user_prompt = f"""Original Requirements:
    Subject: {requirements.subject}
    Style: {requirements.style}
    Mood: {requirements.mood}
    
    Current Parameters (Iteration {iteration}):
    {json.dumps(current_params.model_dump(), indent=2)}
    
    Analyze quality and suggest improvements if needed."""
    
    chain = llm | JsonOutputParser()
    
    result = chain.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])
    
    quality_score = result.get("quality_score", 0.9)
    ready = result.get("ready_for_generation", quality_score >= Config.QUALITY_THRESHOLD)
    
    final_params = current_params
    if not ready and "refined_params" in result and iteration < Config.MAX_REFINEMENT_ITERATIONS:
        try:
            improved = {**current_params.model_dump(), **result["refined_params"]}
            final_params = FIBOJsonParams(**improved)
            messages.append(f"Quality score: {quality_score:.2f} - Refining parameters")
        except:
            messages.append("Could not apply refinements - using current params")
            ready = True
    else:
        messages.append(f"Quality score: {quality_score:.2f} - Ready for generation")
        ready = True
    
    return {
        "quality_analysis": result,
        "refined_params": final_params,
        "ready_for_generation": ready,
        "current_iteration": iteration + 1,
        "messages": messages
    }
