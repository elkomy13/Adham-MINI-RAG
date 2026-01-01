from ..LLMinterface import LLMInterface
from openai import OpenAI
import logging
from ..LLMEnums import OpenAIEnums
from typing import List, Union



class OpenAIProvider(LLMInterface):

    def __init__(self, api_key: str, api_url: str = None,
                  default_input_max_characters: int = 1000,
                  default_generation_max_output_tokens: int = 1000,
                  default_generation_temperature: float = 0.1):
         # api_url is we can use openai to send messages to another provider like ollama or others
        self.api_key = api_key
        self.api_url = api_url
        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature


        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None # each embedding model has specific size


        self.client = OpenAI(api_key=self.api_key,
                              base_url=self.api_url)
        
        self.enums = OpenAIEnums
        
        self.logger = logging.getLogger(__name__)
        

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                      temperature: float = None):
        
        if not self.client:
            self.logger.error("OpenAI client is not initialized.")
            return None
        
        if not self.generation_model_id:
            self.logger.error("Generation model is not set.")
            return None
        
        # create completion
        max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
        temperature = temperature if temperature else self.default_generation_temperature
        chat_history.append(self.construct_prompt(prompt, OpenAIEnums.USER.value))

        response = self.client.chat.completions.create(
            model=self.generation_model_id,
            messages=chat_history,
            max_tokens=max_output_tokens,
            temperature=temperature
        )

        if not response or not response.choices or not response.choices[0].message or len(response.choices) == 0:
            self.logger.error("Error while generating text from OpenAI.")
            return None
        
        return response.choices[0].message.content #

    def embed_text(self, text: Union[str, List[str]], document_type: str = None):
        
        if not self.client:
            self.logger.error("OpenAI client is not initialized.")
            return None
        
        if isinstance(text,str):
            text= [text]
        
        if not self.embedding_model_id:
            self.logger.error("Embedding model is not set.")
            return None
        
        # create embeddings
        response = self.client.embeddings.create(
            input=text,
            model=self.embedding_model_id
        )

        if len(response.data) == 0 or not response.data[0].embedding or not response or not response.data :
            self.logger.error("Failed to get embeddings from OpenAI response.")
            return None
        return [f.embedding for f in response.data]      
    

    def process_text(self, text: str):
        '''
         process the input text to make sure it is within the limit of the model
        '''
        if len(text) > self.default_input_max_characters:
            self.logger.warning(f"Input text exceeds the maximum character limit of {self.default_input_max_characters}. Truncating the text.")
            return text[:self.default_input_max_characters].strip()
        return text


    def construct_prompt(self, prompt: str, role: str):

        return {"role": role, "content": prompt}
    



