''''
ProcessingController is responsible for reading, loading, and chunking uploaded files before they are used in your RAG pipeline (e.g., for embedding or vector storage).
'''


from controllers.BaseController import BaseController
from controllers.ProjectController import ProjectController
from controllers.DataController import DataController

import os

from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter # Efficient chunking tool from LangChain that splits text recursively to ensure chunks don’t break words or paragraphs.
from models import ProcessingEnum


from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders import PyMuPDFLoader

from dataclasses import dataclass

from typing import List


@dataclass
class Document:
    page_content: str
    metadata: dict

class ProcessController(BaseController):

    def __init__(self, project_id:str):
        super().__init__()

        self.project_id=project_id

        self.project_path =ProjectController().get_project_path(project_id=project_id)

    def get_file_extension(self, file_id:str):

        return os.path.splitext(file_id)[-1]
    
    def get_file_loader(self, file_id:str):

        file_ext = self.get_file_extension(file_id=file_id)

        file_path = os.path.join(
            self.project_path,
            file_id
        )

        if file_ext == ProcessingEnum.TXT.value:
            return TextLoader(file_path, encoding="utf-8")
        
        if file_ext == ProcessingEnum.PDF.value:
            return PyMuPDFLoader(file_path)
        
        return None


    '''
    Uses the correct loader (from above) to read the file into memory.

    Returns a list of Document objects, where each document has:
    {
    "page_content": "...actual text...",
    "metadata": {... info like page number or file path ...}
    }
    '''

    def get_file_content(self, file_id:str):

        loader= self.get_file_loader(file_id=file_id)

        return loader.load()
    

    '''
    Creates a text splitter that:

    Cuts large text into smaller chunks (e.g., 100 characters each),

    Keeps a small overlap (20 characters) to preserve context.

    Extracts all the text and metadata from the Document list.

    Uses LangChain’s create_documents() to build new smaller documents.

    Returns a list of chunked documents, ready to:

    Generate embeddings 

    Insert into a vector database 

    Use in RAG retrieval or semantic search 
    '''
    
    def process_file_content(self, file_content:list, file_id:str, chunk_size: int=100, overlap_size:  int=20):


        text_splitter= RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap_size,
            length_function=len,

        )

        file_content_text=[
            rec.page_content
            for rec in file_content
        ]

        file_content_metadata = [
            rec.metadata
            for rec in file_content
        ]

        chunks= text_splitter.create_documents(
            file_content_text,
            metadatas=file_content_metadata
        )

        return chunks
    


    
   