import json
import os
from dotenv import load_dotenv
from typing import Dict, List, Any

class Config:
    def __init__(self):
        # Load environment variables
        load_dotenv()

        # Load configuration from JSON
        with open('config.json', 'r', encoding='utf-8') as f:
            self.config = json.load(f)

    @property
    def email_recipients(self) -> List[str]:
        return self.config['email_recipients']

    @property
    def smtp_server(self) -> str:
        return self.config['smtp_server']

    @property
    def smtp_port(self) -> int:
        return self.config['smtp_port']

    @property
    def sender_name(self) -> str:
        return self.config['sender_name']

    @property
    def certifications_file(self) -> str:
        return self.config['certifications_file']

    @property
    def history_file(self) -> str:
        return self.config['history_file']

    @property
    def search_queries(self) -> Dict[str, str]:
        return self.config['search_queries']

    # API Keys from environment variables
    @property
    def perplexity_api_key(self) -> str:
        key = os.getenv('PERPLEXITY_API_KEY')
        if not key:
            raise ValueError("PERPLEXITY_API_KEY not found in environment variables")
        return key

    @property
    def gemini_api_key(self) -> str:
        key = os.getenv('GEMINI_API_KEY')
        if not key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        return key

    @property
    def email_user(self) -> str:
        email = os.getenv('EMAIL_USER')
        if not email:
            raise ValueError("EMAIL_USER not found in environment variables")
        return email

    @property
    def email_password(self) -> str:
        password = os.getenv('EMAIL_PASSWORD')
        if not password:
            raise ValueError("EMAIL_PASSWORD not found in environment variables")
        return password

    @property
    def github_token(self) -> str:
        return os.getenv('GITHUB_TOKEN', '')

# Global config instance
config = Config()