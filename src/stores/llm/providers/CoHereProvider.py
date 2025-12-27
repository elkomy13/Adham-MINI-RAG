from ..LLMinterface import LLMInterface
import logging
import time
from typing import List

import cohere

from ..LLMEnums import CoHereEnums
from ..LLMEnums import DocumentTypeEnum

class CoHereProvider(LLMInterface):
    def __init__(self, api_key: str,
                 default_input_max_characters: int = 1000,
                 default_generation_max_output_tokens: int = 1000,
                 default_generation_temperature: float = 0.1):
        

        self.api_key = api_key
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None  # each embedding model has specific size
        
        self.client = cohere.Client(api_key=self.api_key)

        self.enums = CoHereEnums

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                      temperature: float = None):

        if not self.client:
            self.logger.error("Cohere client is not initialized.")
            return None

        if not self.generation_model_id:
            self.logger.error("Generation model is not set.")
            return None

        # create completion
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temperature = temperature if temperature else self.default_generation_temperature



        response = self.client.chat(
            model=self.generation_model_id,
            chat_history=chat_history,

            message=self.process_text(prompt),

            max_tokens=max_output_tokens,
            temperature=temperature
        )

        if not response or not response.text:
            self.logger.error("No response received from Cohere.")
            return None
    

        return response.text
    
    def embed_text(self, text: str, document_type: str = None):

        if not self.client:
            self.logger.error("Cohere client is not initialized.")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model is not set.")
            return None

        input_type = CoHereEnums.DOCUMENT.value 
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CoHereEnums.QUERY.value

        max_retries = 3
        retry_count = 0
        wait_time = 1  # Initial wait time in seconds

        while retry_count < max_retries:
            try:
                response = self.client.embed(
                    texts=[self.process_text(text)],
                    model=self.embedding_model_id,
                    input_type=input_type,
                    embedding_types=["float"]
                )

                if response is None or response.embeddings is None:
                    self.logger.error("No response or embeddings from Cohere.")
                    return None

                if not hasattr(response.embeddings, "float") or response.embeddings.float is None:
                    self.logger.error("Float embeddings not found in Cohere response.")
                    return None

                return response.embeddings.float[0]  # because we sent only one text
            
            except Exception as e:
                if "rate" in str(e).lower() or "429" in str(e):
                    retry_count += 1
                    if retry_count < max_retries:
                        self.logger.warning(f"Rate limited by Cohere API. Retrying in {wait_time}s... (attempt {retry_count}/{max_retries})")
                        time.sleep(wait_time)
                        wait_time *= 2  # Exponential backoff
                    else:
                        self.logger.error(f"Rate limit exceeded after {max_retries} retries: {str(e)}")
                        raise
                else:
                    self.logger.error(f"Error during embedding: {str(e)}")
                    raise

    def embed_texts_batch(self, texts: List[str], document_type: str = None, batch_size: int = 96):
        """
        Embed multiple texts in batches to respect API rate limits.
        Cohere's embed API can handle up to 96 texts per request.
        
        Args:
            texts: List of texts to embed
            document_type: Type of document (QUERY or DOCUMENT)
            batch_size: Number of texts to embed per API call (max 96 for Cohere)
        
        Returns:
            List of embeddings for each text
        """
        if not self.client:
            self.logger.error("Cohere client is not initialized.")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model is not set.")
            return None

        input_type = CoHereEnums.DOCUMENT.value 
        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = CoHereEnums.QUERY.value

        all_embeddings = []
        
        # Process texts in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            processed_batch = [self.process_text(text) for text in batch]
            
            max_retries = 3
            retry_count = 0
            wait_time = 1

            while retry_count < max_retries:
                try:
                    response = self.client.embed(
                        texts=processed_batch,
                        model=self.embedding_model_id,
                        input_type=input_type,
                        embedding_types=["float"]
                    )

                    if response is None or response.embeddings is None:
                        self.logger.error("No response or embeddings from Cohere.")
                        return None

                    if not hasattr(response.embeddings, "float") or response.embeddings.float is None:
                        self.logger.error("Float embeddings not found in Cohere response.")
                        return None

                    all_embeddings.extend(response.embeddings.float)
                    break
                
                except Exception as e:
                    if "rate" in str(e).lower() or "429" in str(e):
                        retry_count += 1
                        if retry_count < max_retries:
                            self.logger.warning(f"Rate limited by Cohere API. Retrying in {wait_time}s... (attempt {retry_count}/{max_retries})")
                            time.sleep(wait_time)
                            wait_time *= 2
                        else:
                            self.logger.error(f"Rate limit exceeded after {max_retries} retries: {str(e)}")
                            raise
                    else:
                        self.logger.error(f"Error during embedding batch: {str(e)}")
                        raise

        return all_embeddings
    
    def process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()
    
    def construct_prompt(self, prompt: str, role: str):
        return {"role": role, "message": self.process_text(prompt)}