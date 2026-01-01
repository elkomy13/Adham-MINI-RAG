from enum import Enum

class VectorDBEnum(Enum):
    QDRANT = "QDRANT"
    PGVECTOR = "PGVECTOR"



class DistanceMethodEnums(Enum):
    COSINE = "cosine"
    DOT = "dot"





class PgVectorTableSchemeEnums(Enum):
    ID= 'id' 
    TEXT = 'text'
    VECTOR = 'vector'
    CHUNK_ID = 'chunk_id'
    METADATA = 'metadata'
    _PREFIX = 'pgvector'  # it is not a column we will use it as namespacing beside the column names like columnname_prefix

class PgVectorDistanceMethodEnums(Enum):
    COSINE = "vector_cosine_ops"
    DOT = "vector_l2_ops"

class PgVetorIndexTypeEnums(Enum):
    HNSW = 'hnsw'
    IVFFLAT = 'ivfflat'