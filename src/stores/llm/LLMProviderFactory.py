'''
this like a semsar that call the right llm provider based on the config 
then we will just write the name of the provider we want and it will return the right provider instance
'''
from .providers import CoHereProvider, OpenAIProvider, OllamaProvider, VLLMProvider
from .LLMEnums import LLMEnums

class LLMProviderFactory:

    def __init__(self, config: dict):
        self.config = config

    def create(self,provider_name: str):
        if provider_name == LLMEnums.OPENAI.value:
            return OpenAIProvider(
                api_key=getattr(self.config, "OPENAI_API_KEY", None),
                api_url=getattr(self.config, "OPENAI_API_URL", None),
                default_input_max_characters=getattr(self.config, "INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=getattr(self.config, "GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=getattr(self.config, "GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        elif provider_name == LLMEnums.COHERE.value:
            return CoHereProvider(
                api_key=getattr(self.config, "COHERE_API_KEY", None),
                default_input_max_characters=getattr(self.config, "INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=getattr(self.config, "GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=getattr(self.config, "GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        elif provider_name == LLMEnums.OLLAMA.value:
            return OllamaProvider(
                api_key=getattr(self.config, "OLLAMA_API_KEY", None),
                api_url=getattr(self.config, "OLLAMA_API_URL", None),
                default_input_max_characters=getattr(self.config, "INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=getattr(self.config, "GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=getattr(self.config, "GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        elif provider_name == LLMEnums.VLLM.value:
            return VLLMProvider(
                api_key=getattr(self.config, "VLLM_API_KEY", None),
                api_url=getattr(self.config, "VLLM_API_URL", None),
                default_input_max_characters=getattr(self.config, "INPUT_DEFAULT_MAX_CHARACTERS", 1000),
                default_generation_max_output_tokens=getattr(self.config, "GENERATION_DEFAULT_MAX_TOKENS", 1000),
                default_generation_temperature=getattr(self.config, "GENERATION_DEFAULT_TEMPERATURE", 0.1)
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider_name}") 