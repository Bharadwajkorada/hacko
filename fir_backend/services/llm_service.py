import os
import json
from groq import Groq
from core.config import settings
from typing import Dict, Any

class LLMService:
    def __init__(self):
        # We will use Groq for fast inference. 
        # For a hackathon, hardcoding or using env is fine. 
        self.api_key = settings.LLM_API_KEY
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        
        self.incident_prompt_path = os.path.join(os.path.dirname(__file__), '../prompts/incident_prompt.txt')
        self.fir_prompt_path = os.path.join(os.path.dirname(__file__), '../prompts/fir_prompt.txt')

    def _read_prompt(self, path: str) -> str:
        with open(path, 'r') as f:
            return f.read()

    def analyze_incident(self, description: str) -> Dict[str, Any]:
        if not self.client:
            # Mock response if API key is not set
            return {
                "incident_type": "Mocked Type (API Key Missing)",
                "immediate_steps": ["Ensure your safety", "Contact local authorities"],
                "safety_guidance": "Stay calm and do not confront the suspect.",
                "requires_fir": True
            }

        prompt_template = self._read_prompt(self.incident_prompt_path)
        prompt = prompt_template.format(user_input=description)

        response = self.client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful legal assistant that strictly outputs valid JSON."},
                {"role": "user", "content": prompt}
            ],
            model="llama3-8b-8192",
            temperature=0.1,
            response_format={"type": "json_object"}
        )

        try:
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"Failed to parse LLM response: {e}")
            return {
                "incident_type": "Unknown",
                "immediate_steps": ["Error parsing AI response. Please contact police directly."],
                "safety_guidance": "",
                "requires_fir": True
            }

    def generate_fir_narrative(self, fir_data: dict) -> str:
        if not self.client:
            return "This is a mocked FIR narrative since the LLM API key was not provided. " + fir_data.get('description', '')

        prompt_template = self._read_prompt(self.fir_prompt_path)
        
        # Safely replace missing info with 'Not provided'
        data_kwargs = {
            "incident_type": fir_data.get("incident_type", "Not specified"),
            "location": fir_data.get("location", "Not specified"),
            "incident_time": str(fir_data.get("incident_time", "Not specified")),
            "description": fir_data.get("description", ""),
            "suspect_details": fir_data.get("suspect_details", "None provided"),
            "witness_details": fir_data.get("witness_details", "None provided")
        }
        
        prompt = prompt_template.format(**data_kwargs)

        response = self.client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are an expert legal drafter."},
                {"role": "user", "content": prompt}
            ],
            model="llama3-8b-8192",
            temperature=0.3
        )

        return response.choices[0].message.content.strip()

llm_service = LLMService()
