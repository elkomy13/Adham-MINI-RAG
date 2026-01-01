from ..LLMinterface import LLMInterface
import logging
import time
from typing import List

import cohere

from ..LLMEnums import CoHereEnums
from ..LLMEnums import DocumentTypeEnum

from typing import List, Union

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
    

    
    
    def embed_text(self, text: Union[str, List[str]] , document_type: str = None):

        """
        enhance the embedding logic from embedding only one text to embedding many text in one api request 
        this will decrease the number of tokens and speed up the process
        """

        if not self.client:
            self.logger.error("Cohere client is not initialized.")
            return None
        
        # if the text that send is not a list of text and only one text
        # convert this one text into a list of one text
        if isinstance(text, str):
            text =  [text]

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
                    texts=[self.process_text(t) for t in text ],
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

                return [f for f in response.embeddings.float] 
            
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


    # def embed_text(self, text: Union[str, List[str]], document_type: str = None):
    #     if not self.client:
    #         self.logger.error("CoHere client was not set")
    #         return None
        
    #     if isinstance(text, str):
    #         text = [text]
        
    #     if not self.embedding_model_id:
    #         self.logger.error("Embedding model for CoHere was not set")
    #         return None
        
    #     input_type = CoHereEnums.DOCUMENT
    #     if document_type == DocumentTypeEnum.QUERY:
    #         input_type = CoHereEnums.QUERY

    #     response = self.client.embed(
    #         model = self.embedding_model_id,
    #         texts = [ self.process_text(t) for t in text ],
    #         input_type = input_type,
    #         embedding_types=['float'],
    #     )

    #     if not response or not response.embeddings or not response.embeddings.float:
    #         self.logger.error("Error while embedding text with CoHere")
    #         return None
        
    #     return [ f for f in response.embeddings.float ]

    
    def process_text(self, text: str) -> str:
        return text[:self.default_input_max_characters].strip()
    
    def construct_prompt(self, prompt: str, role: str):
        return {"role": role, "message": prompt}