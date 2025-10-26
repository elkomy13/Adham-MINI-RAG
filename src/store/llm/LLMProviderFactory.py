'''
this like a semsar that call the right llm provider based on the config 
then we will just write the name of the provider we want and it will return the right provider instance
'''
from .providers import CoHereProvider, OpenAIProvider
from .LLMEnums import LLMEnums
class LLMProviderFactory:

    def __init__(self, config: dict):
        self.config = config

    def create(self,provider_name: str):
        if provider_name == LLMEnums.OPENAI.value:
            return OpenAIProvider(
                api_key=self.config.get("OPENAI_API_KEY"),
                api_url=self.config.get("OPENAI_API_URL"),
                default_input_max_characters=self.config.get("INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=self.config.get("GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=self.config.get("GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        elif provider_name == LLMEnums.COHERE.value:
            return CoHereProvider(
                api_key=self.config.get("COHERE_API_KEY"),
                default_input_max_characters=self.config.get("INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=self.config.get("GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=self.config.get("GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider_name}") 