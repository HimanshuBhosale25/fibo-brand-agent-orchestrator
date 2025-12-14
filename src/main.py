from src.workflow.agent_graph import create_agent_workflow
from src.models.schemas import GenerationRequest, GenerationResult, ValidationResult
from src.models.agent_state import AgentState
from src.utils.config import Config
from datetime import datetime
from typing import Dict, Any, List
import uuid

class BrandAgentOrchestrator:
    """
    Main orchestrator for the multi-agent FIBO generation system
    """
    
    def __init__(self):
        Config.validate()
        self.workflow = create_agent_workflow()
    
    def generate(self, request: GenerationRequest) -> Dict[str, Any]:
        """
        Execute the multi-agent workflow to generate images
        
        Args:
            request: GenerationRequest with prompt and optional brand guidelines
        
        Returns:
            Dictionary with generation results and metadata
        """
        initial_state: AgentState = {
            "request": request,
            "analyzed_requirements": None,
            "generated_params": None,
            "validation_result": None,
            "quality_analysis": None,
            "refined_params": None,
            "current_iteration": 1,
            "ready_for_generation": False,
            "generated_image_path": None,
            "saved_params_path": None,
            "messages": [],
            "errors": []
        }
        
        print(f"\nStarting multi-agent workflow for: {request.prompt}\n")
        
        # Execute workflow
        final_state = self.workflow.invoke(initial_state)
        
        # Print execution log
        print("\nExecution Log:")
        for msg in final_state.get("messages", []):
            print(f"  - {msg}")
        
        if final_state.get("errors"):
            print("\nErrors:")
            for error in final_state.get("errors", []):
                print(f"  - {error}")
        
        # Prepare response
        result = {
            "generation_id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "image_path": final_state.get("generated_image_path"),
            "params_path": final_state.get("saved_params_path"),
            "final_params": final_state.get("refined_params").model_dump() if final_state.get("refined_params") else None,
            "validation_result": final_state.get("validation_result").model_dump() if final_state.get("validation_result") else None,
            "quality_analysis": final_state.get("quality_analysis"),
            "iterations": final_state.get("current_iteration", 1) - 1,
            "messages": final_state.get("messages", []),
            "errors": final_state.get("errors", []),
            "success": final_state.get("generated_image_path") is not None
        }
        
        return result
    
    def generate_batch(self, request: GenerationRequest) -> List[Dict[str, Any]]:
        """
        Generate multiple variants
        
        Args:
            request: GenerationRequest with num_variants specified
        
        Returns:
            List of generation results
        """
        results = []
        num_variants = request.num_variants
        
        print(f"\nGenerating {num_variants} variants...")
        
        for i in range(num_variants):
            print(f"\n{'='*60}")
            print(f"Variant {i+1}/{num_variants}")
            print(f"{'='*60}")
            
            result = self.generate(request)
            results.append(result)
        
        return results


def main():
    """
    Example usage
    """
    orchestrator = BrandAgentOrchestrator()
    
    # Example 1: Simple generation
    request = GenerationRequest(
        prompt="A professional product photo of a luxury watch on a marble surface, dramatic lighting, high-end commercial photography style",
        num_variants=1
    )
    
    result = orchestrator.generate(request)
    
    if result["success"]:
        print(f"\n\nSuccess! Image saved to: {result['image_path']}")
        print(f"Parameters saved to: {result['params_path']}")
        print(f"Completed in {result['iterations']} iterations")
    else:
        print(f"\n\nGeneration failed. Errors: {result['errors']}")


if __name__ == "__main__":
    main()
