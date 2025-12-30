''''
first table (project) in postgresql database
'''


from .minirag_base import SQLALchemyBase
from sqlalchemy import Column, Integer, String, DateTime,func
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.orm import relationship
from sqlalchemy import Index



class Project(SQLALchemyBase):
    # steps to create table in postgresql database using sqlalchemy
    

    # step 1 : define table name 
    __tablename__ = "projects"

    # step 2: define columns
    '''
    here we define two columns:
    - project_id: which is not secured one.
    - project_uuid: which is secured one using UUID.
    in real application we will use project_uuid only to identify the project instead of project_id
    but i create both of them for practice
    '''
    project_id =  Column(Integer, primary_key=True, autoincrement=True)
    project_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    chunks = relationship("DataChunk", back_populates="project")
    assets = relationship("Asset", back_populates="project") 
