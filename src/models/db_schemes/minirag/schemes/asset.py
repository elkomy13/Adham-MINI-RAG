'''
this file is table (assets) in postgresql database
'''

from .minirag_base import SQLALchemyBase
from sqlalchemy import Column, Integer, String, DateTime,func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import Index
import uuid


class Asset(SQLALchemyBase):

    __tablename__ = "assets"

    asset_id =  Column(Integer, primary_key=True, autoincrement=True)
    asset_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    asset_type = Column(String, nullable=False)
    asset_name = Column(String, nullable=False)
    asset_size = Column(Integer, nullable=False)
    asset_config = Column(JSONB, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    
    '''
    asset project_id is foreign key that reference to project_id in projects table
    syntanx = ForeignKey("table_name.column_name")
    '''
    asset_project_id = Column(Integer, ForeignKey("projects.project_id"), nullable=False) 

    # asset_project_uuid = Column(UUID(as_uuid=True), ForeignKey("projects.project_uuid"), nullable=False)

    project = relationship("Project", back_populates="assets") # make a relationship with Project table 
    chunks = relationship("DataChunk", back_populates="asset")


    '''
    we want to make index on asset_project_id to make the query faster
    as when we want to get all assets for a project we will use asset_project_id to filter the assets
    '''

    __table_args__ = (

        Index('ix_asset_project_id', asset_project_id),
        # Index('ix_asset_project_uuid', asset_project_uuid),
        Index('ix_asset_type', asset_type)

    )