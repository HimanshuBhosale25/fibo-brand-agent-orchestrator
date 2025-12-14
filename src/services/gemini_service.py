import google.generativeai as genai
from src.utils.config import Config
import json
from typing import Dict, Any

class GeminiService:
    def __init__(self):
        genai.configure(api_key=Config.GOOGLE_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def generate_json(self, prompt: str, schema_description: str) -> Dict[str, Any]:
        """
        Generate structured JSON output from Gemini
        
        Args:
            prompt: The user prompt to process
            schema_description: Description of expected JSON structure
        
        Returns:
            Parsed JSON dictionary
        """
        system_prompt = f"""You are a JSON generation assistant. 
        You must respond ONLY with valid JSON matching this schema:
        {schema_description}
        
        Do not include any explanation, markdown formatting, or code blocks.
        Return only raw JSON."""
        
        full_prompt = f"{system_prompt}\n\nUser request: {prompt}"
        
        response = self.model.generate_content(full_prompt)
        
        # Clean response and parse JSON
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            response_text = response_text.split('```')[1]
            if response_text.startswith('json'):
                response_text = response_text[4:]
        
        return json.loads(response_text)
    
    def analyze_text(self, prompt: str, instruction: str) -> str:
        """
        General text analysis/generation
        
        Args:
            prompt: The text to analyze
            instruction: What to do with the text
        
        Returns:
            Generated text response
        """
        full_prompt = f"{instruction}\n\nText: {prompt}"
        response = self.model.generate_content(full_prompt)
        return response.text.strip()
