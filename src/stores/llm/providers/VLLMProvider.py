from ..LLMinterface import LLMInterface
import logging
from openai import OpenAI
from ..LLMEnums import VLLMEnums
from typing import List, Union

import requests
import json


class VLLMProvider(LLMInterface):

    def __init__(self, api_key: str, api_url: str = None,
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

        # vLLM is OpenAI-compatible, so we can use the OpenAI client
        self.client = OpenAI(
            api_key=self.api_key or "EMPTY",  # vLLM doesn't require API key by default
            base_url=self.api_url
        )
        
        self.enums = VLLMEnums
        self.logger = logging.getLogger(__name__)
        

    def set_generation_model(self, model_id: str, model_url: str = None):
        """
        Set the generation model
        For vLLM, model_url is optional as the client uses base_url
        """
        self.generation_model_id = model_id
        self.generation_model_url = model_url or f"{self.api_url}/chat/completions"

    def set_embedding_model(self, model_id: str, embedding_size: int, model_url: str = None):
        """
        Set the embedding model
        For vLLM, model_url is optional as the client uses base_url
        """
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model_url = model_url or f"{self.api_url}/embeddings"


    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                      temperature: float = None):
        """
        Generate text using vLLM's OpenAI-compatible chat completions endpoint
        """
        if not self.client:
            self.logger.error("vLLM client is not initialized.")
            return None
        
        if not self.generation_model_id:
            self.logger.error("Generation model is not set.")
            return None
        
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temperature = temperature if temperature else self.default_generation_temperature
        
        # Build messages list
        messages = chat_history + [self.construct_prompt(prompt, self.enums.USER.value)]

        try:
            response = self.client.chat.completions.create(
                model=self.generation_model_id,
                messages=messages,
                max_tokens=max_output_tokens,
                temperature=temperature
            )

            if not response or not response.choices or len(response.choices) == 0:
                self.logger.error("Error while generating text from vLLM.")
                return None
            
            return response.choices[0].message.content
            
        except Exception as e:
            self.logger.error(f"Error calling vLLM generation API: {str(e)}")
            return None


    def embed_text(self, text: Union[str, List[str]], document_type: str = None):
        """
        Generate embeddings using vLLM's OpenAI-compatible embeddings endpoint
        """
        if not self.client:
            self.logger.error("vLLM client is not initialized.")
            return None
        
        if isinstance(text, str):
            text = [text]
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model is not set.")
            return None
        
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.embedding_model_id
            )

            if not response or not response.data or len(response.data) == 0:
                self.logger.error("Failed to get embeddings from vLLM response.")
                return None
                
            return [embedding.embedding for embedding in response.data]
            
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