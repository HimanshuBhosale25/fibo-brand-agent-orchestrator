from src.models.agent_state import AgentState
from src.services.fibo_service import FIBOService
from src.utils.config import Config
from typing import Dict, Any
import json
from datetime import datetime


def fibo_generator_node(state: AgentState) -> Dict[str, Any]:
    """
    Final node: Generate image using FIBO with validated parameters
    """
    messages = state.get("messages", [])
    messages.append("FIBO Generator: Creating image")
    
    fibo_service = FIBOService()
    params = state["refined_params"]
    
    try:
        result = fibo_service.generate_image(params)
        
        image_path_8bit = result['image_path_8bit']
        image_path_16bit = result.get('image_path_16bit')
        generation_time = result.get('generation_time', 0)
        
        messages.append(f"Image generated in {generation_time}s")
        messages.append(f"8-bit: {image_path_8bit}")
        if image_path_16bit:
            messages.append(f"16-bit: {image_path_16bit}")
        
        # Save JSON parameters for reproducibility
        generation_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        params_path = fibo_service.save_json_params(params, generation_id)
        messages.append(f"Parameters saved: {params_path}")
        
        return {
            "generated_image_path": image_path_8bit,  
            "saved_params_path": params_path,
            "messages": messages,
            "errors": []
        }
        
    except Exception as e:
        error_msg = f"FIBO generation failed: {str(e)}"
        errors = state.get("errors", [])
        errors.append(error_msg)
        messages.append(error_msg)
        
        return {
            "generated_image_path": None,
            "saved_params_path": None,
            "messages": messages,
            "errors": errors
        }
