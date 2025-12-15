from src.workflow.agent_graph import create_agent_workflow
from src.models.schemas import GenerationRequest, GenerationResult, ValidationResult
from src.models.agent_state import AgentState
from src.utils.config import Config
from src.utils.metrics import ProductionMetrics
from src.agents.brand_dna_extractor import BrandDNAExtractor
from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid


class BrandAgentOrchestrator:
    """
    Main orchestrator for the multi-agent FIBO generation system
    """
    
    def __init__(self):
        Config.validate()
        self.workflow = create_agent_workflow()
        self.brand_dna_extractor = BrandDNAExtractor()
    
    def extract_brand_dna(self, image_paths: List[str], brand_name: str) -> Dict[str, Any]:
        """
        Extract brand DNA from example images
        
        Args:
            image_paths: List of paths to brand images
            brand_name: Name to save profile as
            
        Returns:
            Extracted brand DNA dictionary
        """
        brand_dna = self.brand_dna_extractor.extract_from_images(image_paths)
        profile_path = self.brand_dna_extractor.save_brand_profile(brand_dna, brand_name)
        
        return {
            "brand_name": brand_name,
            "brand_dna": brand_dna,
            "profile_path": profile_path
        }
    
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
            "current_iteration": 0,
            "ready_for_generation": False,
            "generated_image_path": None,
            "saved_params_path": None,
            "messages": [],
            "errors": []
        }
        
        print(f"\nStarting multi-agent workflow for: {request.prompt}\n")
        
        # Execute workflow
        final_state = self.workflow.invoke(initial_state)
        
        # Calculate production metrics
        generation_time = 0
        if final_state.get("generated_image_path"):
            generation_time = 60  # Default fallback
            for msg in final_state.get("messages", []):
                if "generated in" in msg.lower():
                    import re
                    match = re.search(r'(\d+\.?\d*)s', msg)
                    if match:
                        generation_time = float(match.group(1))
                        break
        
        metrics = ProductionMetrics.calculate_metrics(
            num_images=1,
            generation_time_seconds=generation_time,
            iterations=final_state.get("current_iteration", 1) - 1,
            brand_compliance_score=0.95 if final_state.get("validation_result") and final_state.get("validation_result").is_valid else 0.7
        )
        
        # Print execution log
        print("\nExecution Log:")
        for msg in final_state.get("messages", []):
            print(f"  - {msg}")
        
        if final_state.get("errors"):
            print("\nErrors:")
            for error in final_state.get("errors", []):
                print(f"  - {error}")
        
        # Print metrics
        print("\n" + ProductionMetrics.format_metrics_report(metrics))
        
        # Prepare response
        result = {
            "generation_id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "image_path": final_state.get("generated_image_path"),
            "image_path_16bit": final_state.get("generated_image_path", "").replace(".png", "_16bit.tiff") if final_state.get("generated_image_path") else None,
            "params_path": final_state.get("saved_params_path"),
            "final_params": final_state.get("refined_params").model_dump() if final_state.get("refined_params") else None,
            "validation_result": final_state.get("validation_result").model_dump() if final_state.get("validation_result") else None,
            "quality_analysis": final_state.get("quality_analysis"),
            "iterations": final_state.get("current_iteration", 1) - 1,
            "messages": final_state.get("messages", []),
            "errors": final_state.get("errors", []),
            "metrics": metrics,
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
    
    def generate_with_brand_dna(
        self, 
        prompt: str, 
        brand_name: str,
        brand_image_paths: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate image using extracted or existing brand DNA
        
        Args:
            prompt: Generation prompt
            brand_name: Brand profile name
            brand_image_paths: Optional images to extract DNA from (if profile doesn't exist)
            
        Returns:
            Generation result with brand consistency
        """
        # Try to load existing profile
        try:
            brand_dna = self.brand_dna_extractor.load_brand_profile(brand_name)
            print(f"Loaded existing brand profile: {brand_name}")
        except FileNotFoundError:
            if brand_image_paths:
                print(f"Brand profile not found, extracting from images...")
                extraction_result = self.extract_brand_dna(brand_image_paths, brand_name)
                brand_dna = extraction_result["brand_dna"]
            else:
                raise ValueError(f"Brand profile '{brand_name}' not found and no images provided for extraction")
        
        # Create request with brand guidelines
        request = GenerationRequest(
            prompt=prompt,
            brand_guidelines=brand_dna,
            num_variants=1
        )
        
        return self.generate(request)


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
        print(f"16-bit version: {result['image_path_16bit']}")
        print(f"Parameters saved to: {result['params_path']}")
        print(f"Completed in {result['iterations']} iterations")
    else:
        print(f"\n\nGeneration failed. Errors: {result['errors']}")


if __name__ == "__main__":
    main()
