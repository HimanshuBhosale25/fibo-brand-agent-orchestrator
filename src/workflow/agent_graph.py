from langgraph.graph import StateGraph, END
from src.models.agent_state import AgentState
from src.agents.requirements_analyzer import requirements_analyzer_node
from src.agents.json_generator import json_generator_node
from src.agents.brand_validator import brand_validator_node
from src.agents.quality_analyzer import quality_analyzer_node
from src.agents.fibo_generator import fibo_generator_node
from src.utils.config import Config

def should_refine(state: AgentState) -> str:
    """
    Conditional edge: Determine if we should refine or generate
    """
    if state.get("ready_for_generation", False):
        return "generate"
    
    if state.get("current_iteration", 1) >= Config.MAX_REFINEMENT_ITERATIONS:
        return "generate"
    
    return "refine"


def create_agent_workflow():
    """
    Create the LangGraph workflow for multi-agent image generation
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("analyze_requirements", requirements_analyzer_node)
    workflow.add_node("generate_json", json_generator_node)
    workflow.add_node("validate_brand", brand_validator_node)
    workflow.add_node("analyze_quality", quality_analyzer_node)
    workflow.add_node("generate_image", fibo_generator_node)
    
    # Define the flow
    workflow.set_entry_point("analyze_requirements")
    
    # Linear flow through first 3 agents
    workflow.add_edge("analyze_requirements", "generate_json")
    workflow.add_edge("generate_json", "validate_brand")
    workflow.add_edge("validate_brand", "analyze_quality")
    
    # Conditional edge: refine or generate
    workflow.add_conditional_edges(
        "analyze_quality",
        should_refine,
        {
            "refine": "generate_json",  # Loop back to regenerate JSON
            "generate": "generate_image"
        }
    )
    
    # End after generation
    workflow.add_edge("generate_image", END)
    
    return workflow.compile()
