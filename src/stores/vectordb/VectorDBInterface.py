from abc import ABC, abstractmethod
from typing import List
from models.db_schemes import RetrievedDocument

# this interface is working with any vector database and not for QdrantDB only





class VectorDBInterface(ABC):

    @abstractmethod
    def connect(self):
        pass


    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def is_collection_exists(self, collection_name: str) -> bool:
        pass

    @abstractmethod
    def list_all_collections(self) -> List:
        pass
    
    @abstractmethod
    def create_collection(self, collection_name: str, embedding_size: int, do_reset: bool = False):
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str):
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str) -> dict:
        pass



    # metadata is data about the data we use it when we want to retrieve specific data to know more about this data

    @abstractmethod
    def insert_one(self, collection_name:str, text:str, vector: list,
                   metadata: dict = None, record_id: str = None):
        pass



# add here a batch size parameter to control how many records to insert at once, so if the user wants to insert 1000 recordds we will split them into 50 records per batch
    @abstractmethod
    def insert_many(self, collection_name:str, texts: list, vectors: list,
                    metadata: dict = None, record_ids: list = None, batch_size: int=50):
        
        pass


    @abstractmethod
    def search_by_vector(self, collection_name: str, vector: list, top_k: int) -> List[RetrievedDocument]:
        pass