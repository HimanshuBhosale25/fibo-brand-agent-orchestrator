from typing import TypedDict, List, Optional, Dict, Any, Annotated
from operator import add
from src.models.schemas import (
    AnalyzedRequirements, 
    FIBOJsonParams, 
    ValidationResult,
    GenerationRequest
)

class AgentState(TypedDict):
    """
    State that flows through the LangGraph agent workflow
    This is the shared state between all agents
    """
    # Input
    request: GenerationRequest
    
    # Agent 1 output
    analyzed_requirements: Optional[AnalyzedRequirements]
    
    # Agent 2 output
    generated_params: Optional[FIBOJsonParams]
    
    # Agent 3 output
    validation_result: Optional[ValidationResult]
    
    # Agent 4 output
    quality_analysis: Optional[Dict[str, Any]]
    refined_params: Optional[FIBOJsonParams]
    
    # Control flow
    current_iteration: int
    ready_for_generation: bool
    
    # Final outputs
    generated_image_path: Optional[str]
    saved_params_path: Optional[str]
    
    # Logging/debugging
    messages: Annotated[List[str], add]  # Accumulates messages from each agent
    errors: Annotated[List[str], add]
