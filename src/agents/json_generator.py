from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from src.models.agent_state import AgentState
from src.models.schemas import FIBOJsonParams
from src.utils.config import Config
from typing import Dict, Any
import json
import random

def json_generator_node(state: AgentState) -> Dict[str, Any]:
    """
    Agent 2: Generate FIBO JSON parameters from analyzed requirements
    """
    messages = state.get("messages", [])
    messages.append("Agent 2: Generating FIBO JSON parameters")
    
    llm = ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=0.7
    )
    
    requirements = state["analyzed_requirements"]
    
    system_prompt = """You are a FIBO parameter generation expert.
    Convert creative requirements into precise FIBO JSON parameters.
    
    FIBO-specific parameters you MUST set:
    - prompt: Detailed, specific description (be very descriptive)
    - negative_prompt: What to avoid
    - num_inference_steps: 25-40 (higher = better quality)
    - guidance_scale: 2.0-5.0 (higher = more adherence to prompt)
    - camera_angle: Options: 'eye-level', 'low-angle', 'high-angle', 'bird-eye-view', 'worm-eye-view'
    - fov: Options: 'wide', 'normal', 'telephoto', 'ultra-wide'
    - color_palette: Array of 3-5 color names or hex codes
    - lighting: Options: 'natural', 'studio', 'dramatic', 'soft', 'golden-hour', 'blue-hour'
    - composition: Options: 'rule-of-thirds', 'centered', 'symmetrical', 'asymmetrical', 'leading-lines'
    
    Return ONLY valid JSON matching this exact structure."""
    
    user_prompt = f"""Requirements:
    Subject: {requirements.subject}
    Style: {requirements.style}
    Mood: {requirements.mood}
    Technical Specs: {json.dumps(requirements.technical_specs)}
    
    Generate optimal FIBO parameters for this."""
    
    chain = llm | JsonOutputParser()
    
    result = chain.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])
    
    result["seed"] = random.randint(0, 2147483647)
    
    params = FIBOJsonParams(**result)
    messages.append(f"FIBO params generated: camera_angle={params.camera_angle}, lighting={params.lighting}, fov={params.fov}")
    
    return {
        "generated_params": params,
        "messages": messages
    }
