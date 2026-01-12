
'''
This file table (chunks) in mongodb database that defines the DataChunk model using Pydantic and converts the json format to mongoDB format.
let me explain using example:

when the data is recieved from the API it will be in json format:
{
  "id": "ABC123",     <-- type is string
  "chunk_text": "Updated"
}
This json format needs to be converted to mongoDB format like this:
{
  "_id": "ABC123",   <-- note the key is now "_id" instead of "id and the type is ObjectId
  "chunk_text": "Updated"
}
we made this conversion using Field(..., alias="_id") in the DataChunk model below.

so why we need this conversion?
because our API will be sending and receiving data in json format, but our database (MongoDB) uses a different format (with ObjectId and _id).
'''


from pydantic import BaseModel, Field, validator
from typing import Optional
from bson.objectid import ObjectId

class DataChunk(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    chunk_text: str = Field(..., min_length=1)
    chunk_metadata: dict
    chunk_order: int = Field(..., gt=0)
    chunk_project_id: ObjectId

    class Config:
        arbitrary_types_allowed = True
    
    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [
                    ("chunk_project_id", 1)
                ],
                "name": "chunk_project_id_index_1",
                "unique": False
            }
        ]
    



'''
create a vector database schema to make sure that all the results of any vector database (faiss or qdrant or chroma) will have the same format when returned to the user.
'''
class RetrievedDocument(BaseModel):
    text: str
    score: float
