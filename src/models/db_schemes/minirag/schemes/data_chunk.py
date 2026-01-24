'''
this file is table (chunks) in postgresql database
'''

from pydantic import BaseModel
from .minirag_base import SQLALchemyBase
from sqlalchemy import Column, Integer, String, DateTime,func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy import Index
import uuid


class DataChunk(SQLALchemyBase):

    __tablename__ = "chunks"

    chunk_id =  Column(Integer, primary_key=True, autoincrement=True)
    chunk_uuid = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    chunk_text = Column(String, nullable=False)
    chunk_metadata = Column(JSONB, nullable=True)
    chunk_order = Column(Integer, nullable=False) 

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    chunk_section_type = Column(String, nullable=False, default="No section")
    programs_chunks = Column(JSONB, nullable=True, comment="Tier-based chunks with program headers")

    

    chunk_project_id = Column(Integer, ForeignKey("projects.project_id"), nullable=False)
    # chunk_project_uuid = Column(UUID(as_uuid=True), ForeignKey("projects.project_uuid"), nullable=False)

    chunk_asset_id = Column(Integer, ForeignKey("assets.asset_id"), nullable=False)
    # chunk_asset_uuid = Column(UUID(as_uuid=True), ForeignKey("assets.asset_uuid"), nullable=False)

    project = relationship("Project", back_populates="chunks")
    asset = relationship("Asset", back_populates="chunks") 


    __table_args__ = (

        Index('ix_chunk_project_id', chunk_project_id),
        # Index('ix_chunk_project_uuid', chunk_project_uuid),
        Index('ix_chunk_asset_id', chunk_asset_id),
        # Index('ix_chunk_asset_uuid', chunk_asset_uuid),
    )



    
'''
create a vector database schema to make sure that all the results of any vector database (faiss or qdrant or chroma) will have the same format when returned to the user.
'''
from typing import Optional, Dict, Any

class RetrievedDocument(BaseModel):
    text: str
    score: float
    metadata: Optional[Dict[str, Any]] = None
