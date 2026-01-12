from ..LLMinterface import LLMInterface
from openai import OpenAI
import logging
from ..LLMEnums import OpenAIEnums
from typing import List, Union

import requests

import json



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

        self.generation_model_url = None

        self.embedding_model_id = None

        self.embedding_model_url = None

        self.embedding_size = None # each embedding model has specific size


        self.client = OpenAI(api_key=self.api_key,
                              base_url=self.api_url)
        
        self.enums = OpenAIEnums
        
        self.logger = logging.getLogger(__name__)
        

    def set_generation_model(self, model_id: str, model_url: str):
        self.generation_model_id = model_id
        self.generation_model_url = model_url

    def set_embedding_model(self, model_id: str, embedding_size: int, model_url: str):
        self.embedding_model_id = model_id
        self.embedding_size = embedding_size
        self.embedding_model_url = model_url

    # def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
    #                   temperature: float = None):
        
    #     if not self.client:
    #         self.logger.error("OpenAI client is not initialized.")
    #         return None
        
    #     if not self.generation_model_id:
    #         self.logger.error("Generation model is not set.")
    #         return None
        
    #     # create completion
    #     max_output_tokens = max_output_tokens if max_output_tokens else self.default_generation_max_output_tokens
    #     temperature = temperature if temperature else self.default_generation_temperature
    #     chat_history.append(self.construct_prompt(prompt, OpenAIEnums.USER.value))

    #     response = self.client.chat.completions.create(
    #         model=self.generation_model_id,
    #         messages=chat_history,
    #         max_tokens=max_output_tokens,
    #         temperature=temperature
    #     )

    #     if not response or not response.choices or not response.choices[0].message or len(response.choices) == 0:
    #         self.logger.error("Error while generating text from OpenAI.")
    #         return None
        
    #     return response.choices[0].message.content 






    def generate_text(self, prompt: str, chat_history: list = [], max_output_tokens: int = None,
                    temperature: float = None):
        
        if not self.generation_model_url:
            self.logger.error("Generation model URL is not set.")
            return None

        payload = {
            "model": self.generation_model_id,
            "messages": chat_history + [self.construct_prompt(prompt, OpenAIEnums.USER.value)],
            "temperature": temperature or self.default_generation_temperature,
            "max_tokens": max_output_tokens or self.default_generation_max_output_tokens
        }

        res = requests.post(self.generation_model_url, json=payload)

        full_content = ""
        
        try:
            # Try to parse normally first
            data = res.json()
            full_content = data.get("message", {}).get("content", "")
        except requests.exceptions.JSONDecodeError:
            # If streaming/multi-JSON, parse line by line
            for line in res.text.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    # Accumulate content pieces
                    content = data.get("message", {}).get("content")
                    if content:
                        full_content += content
                except json.JSONDecodeError:
                    continue

        return full_content








    def embed_text(self, text, document_type=None):
        if isinstance(text, str):
            text = [text]

        vectors = []

        for chunk in text:
            payload = {
                "model": self.embedding_model_id,
                "prompt": chunk
            }

            try:
                res = requests.post(self.embedding_model_url, json=payload)
                res.raise_for_status()  # Raise exception for bad status codes
                
                data = res.json()
                # print(f"the data is {data}")
                
                embedding = data.get("embedding")
                if embedding is None:
                    self.logger.error(f"No embedding found in response: {data}")
                    return None  # Fail fast rather than partial results
                    
                vectors.append(embedding)
                
            except requests.exceptions.JSONDecodeError as e:
                self.logger.error(f"Failed to decode embedding JSON: {res.text}")
                return None
            except Exception as e:
                self.logger.error(f"Failed to get embedding: {str(e)}")
                return None

        return vectors



    # def embed_text(self, text: Union[str, List[str]], document_type: str = None):
        
    #     if not self.client:
    #         self.logger.error("OpenAI client is not initialized.")
    #         return None
        
    #     if isinstance(text,str):
    #         text= [text]
        
    #     if not self.embedding_model_id:
    #         self.logger.error("Embedding model is not set.")
    #         return None
        
    #     # create embeddings
    #     response = self.client.embeddings.create(
    #         input=text,
    #         model=self.embedding_model_id
    #     )

    #     if len(response.data) == 0 or not response.data[0].embedding or not response or not response.data :
    #         self.logger.error("Failed to get embeddings from OpenAI response.")
    #         return None
    #     return [f.embedding for f in response.data]      
    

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
    



