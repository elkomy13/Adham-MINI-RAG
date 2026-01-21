from ..LLMinterface import LLMInterface
import logging
from ..LLMEnums import VLLMEnums
from typing import List, Union

import requests
import json


class VLLMProvider(LLMInterface):

    def __init__(self, api_key: str = None, api_url: str = None,
                  default_input_max_characters: int = 1000,
                  default_generation_max_output_tokens: int = 1000,
                  default_generation_temperature: float = 0.1):
        """
        Initialize vLLM Provider
        api_url should point to your vLLM server, e.g., "http://localhost:8000/v1"
        """
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None
        self.generation_model_url = None
        self.embedding_model_id = None
        self.embedding_model_url = None
        self.embedding_size = None
        
        self.enums = VLLMEnums
        self.logger = logging.getLogger(__name__)
        

    def set_generation_model(self, model_id: str, model_url: str = None):
        """
        Set the generation model
        """
        self.generation_model_id = model_id
        self.generation_model_url = model_url or f"{self.api_url}/chat/completions"

    def set_embedding_model(self, model_id: str, embedding_size: int, model_url: str = None):
        """
        Set the embedding model
        """
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model_url = model_url or f"{self.api_url}/embeddings"


    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                      temperature: float = None):
        """
        Generate text using vLLM's OpenAI-compatible chat completions endpoint
        """
        if not self.generation_model_url:
            self.logger.error("Generation model URL is not set.")
            return None
        
        if not self.generation_model_id:
            self.logger.error("Generation model is not set.")
            return None
        
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temperature = temperature if temperature else self.default_generation_temperature
        
        # Build messages list
        messages = chat_history + [self.construct_prompt(prompt, self.enums.USER.value)]

        payload = {
            "model": self.generation_model_id,
            "messages": messages,
            "max_tokens": max_output_tokens,
            "temperature": temperature
        }

        try:
            res = requests.post(self.generation_model_url, json=payload)
            res.raise_for_status()
            
            data = res.json()
            
            if not data or "choices" not in data or len(data["choices"]) == 0:
                self.logger.error("Error while generating text from vLLM.")
                return None
            
            return data["choices"][0]["message"]["content"]
            
        except requests.exceptions.JSONDecodeError as e:
            self.logger.error(f"Failed to decode vLLM JSON response: {res.text}")
            return None
        except Exception as e:
            self.logger.error(f"Error calling vLLM generation API: {str(e)}")
            return None


    def embed_text(self, text: Union[str, List[str]], document_type: str = None):
        """
        Generate embeddings using vLLM's OpenAI-compatible embeddings endpoint
        """
        if not self.embedding_model_url:
            self.logger.error("Embedding model URL is not set.")
            return None
        
        if isinstance(text, str):
            text = [text]
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model is not set.")
            return None
        
        payload = {
            "input": text,
            "model": self.embedding_model_id
        }
        
        try:
            res = requests.post(self.embedding_model_url, json=payload)
            res.raise_for_status()
            
            data = res.json()
            
            if not data or "data" not in data or len(data["data"]) == 0:
                self.logger.error("Failed to get embeddings from vLLM response.")
                return None
                
            return [embedding["embedding"] for embedding in data["data"]]
            
        except requests.exceptions.JSONDecodeError as e:
            self.logger.error(f"Failed to decode vLLM embedding JSON: {res.text}")
            return None
        except Exception as e:
            self.logger.error(f"Error calling vLLM embedding API: {str(e)}")
            return None


    def process_text(self, text: str):
        """
        Process the input text to make sure it is within the limit of the model
        """
        if len(text) > self.default_input_max_characters:
            self.logger.warning(
                f"Input text exceeds the maximum character limit of {self.default_input_max_characters}. "
                f"Truncating the text."
            )
            return text[:self.default_input_max_characters].strip()
        return text


    def construct_prompt(self, prompt: str, role: str):
        """
        Construct a message in OpenAI format
        """
        return {"role": role, "content": prompt}