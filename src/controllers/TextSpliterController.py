from logging import Logger
from .BaseController import BaseController
from typing import Dict
import re
from models.db_schemes.minirag.schemes import DataChunk
# from models.enumrations.QueryEnum import QueryEnum

class TextSpliterController(BaseController):
    def __init__(self):
        super().__init__()
        # programes names patterns
        self.programs_sections = {
            'البرنامج الأول': r'البرنامج الأول - مع تحمل توكيل',
            'البرنامج الثاني': r'البرنامج الثاني - لا يتحمل توكيل',
            'السيارات الكهربائية ': r'تأمين السيارات الكهربائية',
            'أسعار خاصة': r'الأسعار الخاصة ببعض الماركات',
        }
        
        
        
        self.logger =Logger("uvicorn")
        
    
    def identify_sections(self, text) -> Dict[str, str]:
        # step1: split texts into lines
        lines = text.split('\n')
        sections = {}
        current_section = None
        
        # step2: loop through each line and group by sections
        for line in lines:
            lower_line = line.lower().strip()
            
            # check if this line is a section header
            section_found = False
            for section_name, pattern in self.programs_sections.items():
                if re.search(pattern, lower_line, re.IGNORECASE):
                    # Start a new section
                    current_section = section_name
                    if current_section not in sections:
                        sections[current_section] = []
                    section_found = True
                    break
            
            # if it's not a header and we have a current section, add the line to it
            if not section_found and current_section is not None and line.strip():
                sections[current_section].append(line)
        
        for sec in sections:
            print(f"Section: {sec}")
        # step3: join all lines for each section
        return {k: "\n".join(v).strip() for k, v in sections.items() if v}
    

    def split_text_chunks (self,text:str,project_id:int,asset_id:int):
        # step1: split programs into sections 
        print("text (file content): ", text)
        sections =self.identify_sections(text =text)
        
        if len(sections) == 0 or not sections:
            return self.logger.info("number of chunks = 0")
        
        chunks =[
                DataChunk(
                    chunk_section_type =section_name,
                    chunk_text=section_text,
                    chunk_metadata =[],
                    chunk_order= idx,
                    chunk_project_id =project_id,
                    chunk_asset_id =asset_id
                )
                for idx ,(section_name ,section_text) in enumerate(sections.items())
            ]
        
        print("chunks (file sections) : ", chunks)
        
        return chunks
        
            
            
            
                
                
        
        