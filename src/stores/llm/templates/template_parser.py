import  os



class TemplateParser:

    def __init__(self, language: str=None , default_language='ar'):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.default_language = default_language
        self.language = None

        self.set_language(language)
    

    def set_language(self, language: str):
        if not language:
            self.language = self.default_language
        
        
        language_path = os.path.join(self.current_path, 'locales', language) # G:\LLM Tasks\Adham-MINI-RAG\src\stores\llm\templates\locales\ar
        if language and os.path.exists(language_path):
            self.language = language

        else:
            self.language = self.default_language


    def get(self, group:str, key:str, vars: dict={}):

        if not group or not key:
            return None
        
        # group = ar/rag.py
        # key = sytem_prompt, document_prompt, footer_prompt
        # vars = chunk_text, doc_num
        group_path = os.path.join(self.current_path, 'locales', self.language, f"{group}.py")
        targeted_language = self.language
        if not os.path.exists(group_path):
            group_path = os.path.join(self.current_path, 'locales', self.default_language, f"{group}.py") 
            targeted_language = self.default_language
        if not os.path.exists(group_path):
            return None
        
        # Import group module ( rag.py )
        module = __import__(f"stores.llm.templates.locales.{targeted_language}.{group}", fromlist={group})


        if not module:
            return None
        
        # after we import the rag.py of ar or en, then we save the attributes that inside the rag.py like
        # system_prompt , document_prompt, footer_prompt
        # then we should substitute the variables that inside the Template like doc_num and chunk_text so we make a substitute with the vars
        
        key_attribute = getattr(module, key)
        return key_attribute.substitute(vars)