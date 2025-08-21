#!/usr/bin/env python3
"""
Simple Perplexity Sonar API wrapper
"""

import os
import requests
import yaml
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class PerplexitySonarAPI:
    def __init__(self, api_key=None, prompts_path='prompts.yaml'):
        """Initialize the API client"""
        self.api_key = api_key or os.getenv('PERPLEXITY_API_KEY')
        self.prompts_path = prompts_path
        if not self.api_key:
            raise ValueError("API key is required. Set PERPLEXITY_API_KEY environment variable.")
        
        self.base_url = "https://api.perplexity.ai"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Load prompts from YAML file
        self.prompts = self._load_prompts()
    
    def _load_prompts(self):
        """Load prompts from prompts file"""
        try:
            with open(self.prompts_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            print("Warning: prompts file not found. Using default prompts.")
            return {}
        except yaml.YAMLError as e:
            print(f"Warning: Error parsing prompts file: {e}. Using default prompts.")
            return {}
    
    def research_lead(self, message, model="sonar", search_focus="web", search_recency_filter=None):
        """Send a chat message using Sonar API"""
        endpoint = f"{self.base_url}/chat/completions"
        
        # Get system message from prompts file, fallback to default if not found
        system_message = self.prompts.get('research_lead', {}).get('system_message', 
            "You are a professional sales lead research assistant. Research the provided lead information.")
        
        # Get JSON schema from prompts file, fallback to default if not found
        json_schema = self.prompts.get('research_lead', {}).get('json_schema', {
            "schema": {
                "type": "object",
                "properties": {
                    "quick_bio": {"type": "string", "description": "Brief professional background"},
                    "lead_signal": {"type": "string", "enum": ["low", "medium", "high"]},
                    "relevant_experience": {"type": "string", "description": "Relevant experience"}
                },
                "required": ["quick_bio", "lead_signal", "relevant_experience"]
            }
        })
        
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": message}
            ],
            "search_focus": search_focus,
            "response_format": {
                "type": "json_schema", 
                "json_schema": json_schema
            }
        }
        
        if search_recency_filter:
            payload["search_recency_filter"] = search_recency_filter
        
        try:
            response = requests.post(endpoint, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error during chat: {e}")
            return None

    def generate_outreach_message(self, model, lead_data):
        """Generate an outreach message for the lead"""
        endpoint = f"{self.base_url}/chat/completions"

        # Get system message from prompts file, fallback to default if not found
        system_message = self.prompts.get('outreach_message', {}).get('system_message',
            "You are a professional sales executive. Generate a personalized outreach message based on the lead data.")
        
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_message},
                {"role": "user", "content": lead_data}
            ],
            "disable_search": True
        }
        
        try:
            response = requests.post(endpoint, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error during chat: {e}")
            return None