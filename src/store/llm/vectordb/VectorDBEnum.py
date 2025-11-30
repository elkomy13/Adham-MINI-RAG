from enum import Enum

class VectorDBEnum(Enum):
    QDRANT = "QDRANT"



class DistanceMethodEnums(Enum):
    COSINE_SIMILARITY = "cosine"
    DOT_PRODUCT = "dot"