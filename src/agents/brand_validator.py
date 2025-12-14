from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from src.models.agent_state import AgentState
from src.models.schemas import ValidationResult
from src.utils.config import Config
from typing import Dict, Any
import json

def brand_validator_node(state: AgentState) -> Dict[str, Any]:
    """
    Agent 3: Validate generated parameters against brand guidelines
    """
    messages = state.get("messages", [])
    messages.append("Agent 3: Validating brand compliance")
    
    params = state["generated_params"]
    brand_guidelines = state["request"].brand_guidelines
    
    if not brand_guidelines:
        validation = ValidationResult(
            is_valid=True,
            issues=[],
            suggestions=["No brand guidelines provided - using generated parameters as-is"],
            validated_params=params
        )
        messages.append("Basic validation passed (no brand guidelines)")
    else:
        llm = ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            google_api_key=Config.GOOGLE_API_KEY,
            temperature=0.7
        )
        
        system_prompt = """You are a brand compliance validator.
        Check if the generated parameters align with brand guidelines.
        
        Return JSON with:
        - is_valid: boolean
        - issues: array of compliance issues found
        - suggestions: array of improvement suggestions
        - corrections: object with corrected parameters if needed (color_palette, lighting, etc.)
        """
        
        user_prompt = f"""Brand Guidelines:
        {json.dumps(brand_guidelines)}
        
        Generated Parameters:
        {json.dumps(params.model_dump())}
        
        Validate compliance and suggest corrections if needed."""
        
        chain = llm | JsonOutputParser()
        
        result = chain.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        validated_params = params.model_copy()
        if not result["is_valid"] and "corrections" in result:
            corrections = result["corrections"]
            for key, value in corrections.items():
                if hasattr(validated_params, key):
                    setattr(validated_params, key, value)
        
        validation = ValidationResult(
            is_valid=result["is_valid"],
            issues=result.get("issues", []),
            suggestions=result.get("suggestions", []),
            validated_params=validated_params
        )
        
        status = "Passed" if validation.is_valid else "Issues found and corrected"
        messages.append(f"Brand validation: {status}")
    
    return {
        "validation_result": validation,
        "refined_params": validation.validated_params,
        "messages": messages
    }
