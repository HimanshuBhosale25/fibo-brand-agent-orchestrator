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
    Incorporates brand guidelines if provided
    """
    messages = state.get("messages", [])
    messages.append("Agent 2: Generating FIBO JSON parameters")
    
    llm = ChatGoogleGenerativeAI(
        model=Config.GEMINI_MODEL,
        google_api_key=Config.GOOGLE_API_KEY,
        temperature=0.7
    )
    
    requirements = state["analyzed_requirements"]
    brand_guidelines = state["request"].brand_guidelines
    
    system_prompt = """You are a FIBO parameter generation expert.
    Convert creative requirements into precise FIBO JSON parameters.
    
    FIBO-specific parameters you MUST set:
    - prompt: Detailed, specific description (be very descriptive)
    - negative_prompt: What to avoid
    - num_inference_steps: 8 (use exactly 8 for testing)
    - guidance_scale: 2.0-5.0 (higher = more adherence to prompt)
    - camera_angle: Options: 'eye-level', 'low-angle', 'high-angle', 'bird-eye-view', 'worm-eye-view'
    - fov: Options: 'wide', 'normal', 'telephoto', 'ultra-wide'
    - color_palette: Array of 3-5 color names or hex codes
    - lighting: Options: 'natural', 'studio', 'dramatic', 'soft', 'golden-hour', 'blue-hour'
    - composition: Options: 'rule-of-thirds', 'centered', 'symmetrical', 'asymmetrical', 'leading-lines'
    
    If brand guidelines are provided, you MUST incorporate:
    - Use the brand's color palette
    - Match the brand's lighting style
    - Follow the brand's camera angle preference
    - Apply the brand's composition style
    - Infuse the brand's personality into the prompt
    - Include brand signature elements in the prompt description
    
    Return ONLY valid JSON matching this exact structure."""
    
    # Build user prompt with brand context
    user_prompt_parts = [f"""Requirements:
Subject: {requirements.subject}
Style: {requirements.style}
Mood: {requirements.mood}
Technical Specs: {json.dumps(requirements.technical_specs)}
"""]
    
    if brand_guidelines:
        user_prompt_parts.append(f"""
BRAND GUIDELINES (MUST INCORPORATE):
Colors: {', '.join(brand_guidelines.get('color_palette', [])[:5])}
Lighting: {brand_guidelines.get('lighting', 'N/A')}
Camera: {brand_guidelines.get('camera_angle', 'N/A')}
Composition: {brand_guidelines.get('composition', 'N/A')}
Brand Style: {brand_guidelines.get('brand_style', 'N/A')}
Brand Mood: {brand_guidelines.get('brand_mood', 'N/A')}
Personality: {', '.join(brand_guidelines.get('brand_personality', []))}
""")
        
        # Add signature elements to prompt guidance
        sig_elements = brand_guidelines.get('signature_elements', {})
        if sig_elements:
            user_prompt_parts.append(f"""
Brand Signature Elements (include in prompt description):
Logos/Symbols: {', '.join(sig_elements.get('logos_symbols', [])[:3])}
Patterns: {', '.join(sig_elements.get('patterns_textures', [])[:3])}
""")
    
    user_prompt_parts.append("\nGenerate optimal FIBO parameters that incorporate all brand elements.")
    user_prompt = "\n".join(user_prompt_parts)
    
    chain = llm | JsonOutputParser()
    
    result = chain.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ])
    
    # Override with brand DNA if provided
    if brand_guidelines:
        if 'color_palette' not in result or not result['color_palette']:
            result['color_palette'] = brand_guidelines.get('color_palette', [])[:5]
        
        if 'lighting' not in result or not result['lighting']:
            result['lighting'] = brand_guidelines.get('lighting', 'studio')
        
        if 'camera_angle' not in result or not result['camera_angle']:
            result['camera_angle'] = brand_guidelines.get('camera_angle', 'eye-level')
        
        if 'composition' not in result or not result['composition']:
            result['composition'] = brand_guidelines.get('composition', 'centered')
        
        if 'fov' not in result or not result['fov']:
            result['fov'] = brand_guidelines.get('fov', 'normal')
        
        messages.append(f"Brand DNA applied: {brand_guidelines.get('brand_style', 'N/A')}")
    
    result["seed"] = random.randint(0, 2147483647)
    result["num_inference_steps"] = 8
    
    params = FIBOJsonParams(**result)
    
    param_summary = f"camera_angle={params.camera_angle}, lighting={params.lighting}, fov={params.fov}, colors={params.color_palette[:3] if params.color_palette else 'none'}"
    messages.append(f"FIBO params generated: {param_summary}")
    
    return {
        "generated_params": params,
        "messages": messages
    }
