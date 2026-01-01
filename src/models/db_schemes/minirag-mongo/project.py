# '''
# This file defines a Pydantic model for a Project, which includes validation for the project_id field
# that ensures it is alphanumeric. It also handles the conversion between JSON format and MongoDB format
# by using Field(..., alias="_id") for the id field.
# '''

# from pydantic import BaseModel, Field,validator
# from typing import Optional
# from bson.objectid import ObjectId


# class Project(BaseModel):
#     id: Optional[ObjectId] = Field(None, alias="_id")
#     project_id: str = Field(..., min_length=1)

#     @validator('project_id')
#     def validate_project_id(cls, value):
#         if not value.isalnum():
#             raise ValueError('project_id must be alphanumeric')
        
#         return value

#     class Config:
#         arbitrary_types_allowed = True
    

    
#     @classmethod
#     def get_indexes(cls):
#         return [
#             {
#                 "key": [
#                     ("chunk_project_id", 1)
#                 ],
#                 "name": "chunk_project_id_index_1",
#                 "unique": False
#             }
#         ]


'''

This file table (project) in mongodb database that defines a Pydantic model for a Project, which includes validation for the project_id field
that ensures it is alphanumeric. It also handles the conversion between JSON format and MongoDB format
by using Field(..., alias="_id") for the id field.
'''

from pydantic import BaseModel, Field, validator
from typing import Optional
from bson.objectid import ObjectId


class Project(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    project_id: str = Field(..., min_length=1)

    @validator('project_id')
    def validate_project_id(cls, value):
        if not value.isalnum():
            raise ValueError('project_id must be alphanumeric')
        
        return value

    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True  # Add this for Pydantic v2 compatibility
    
    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [
                    ("project_id", 1)  # ✅ Changed from chunk_project_id to project_id
                ],
                "name": "project_id_index",  # ✅ Better name
                "unique": True  # ✅ Changed to True since project_id should be unique
            }
        ]