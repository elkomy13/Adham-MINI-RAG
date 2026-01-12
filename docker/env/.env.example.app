APP_NAME="mini-RAG"
APP_VERSION="0.1"

FILE_ALLOWED_TYPES=["application/pdf","text/plain","text/csv"]
FILE_MAX_SIZE=10  # means 10 MB
FILE_DEFAULT_CHUNK_SIZE=512000 # 512KB






##################LLM Config###############

GENERATION_BACKEND="OPENAI"
EMBEDDING_BACKEND="OPENAI"
# we can have different backends for generation and embedding also we can swap them

OPENAI_API_KEY="not used"  ## this the key for the openai models but we will not use it anymore we will use ollama models

OPENAI_API_URL=""   ## this will be the local ollama server url'
 
COHERE_API_KEY=""


GENERATION_MODEL_URL="${OPENAI_API_URL}/api/chat"
GENERATION_MODEL_ID_LITERAL =["gpt-4o-mini", "gemma2:9b"]
GENERATION_MODEL_ID="gemma2:9b"


EMBEDDING_MODEL_URL="${OPENAI_API_URL}/api/embeddings"
EMBEDDING_MODEL_ID="granite-embedding:278m"
EMBEDDING_MODEL_SIZE= 768




INPUT_DEFAULT_MAX_CHARACTERS=1024
GENERATION_DEFAULT_MAX_TOKENS=200
GENERATION_DEFAULT_TEMPERATURE=0.1


################VectorDB Config###############
VECTOR_DB_BACKEND_LITERAL = ["QDRANT", "PGVECTOR"]
VECTOR_DB_BACKEND="PGVECTOR"
VECTOR_DB_PATH="qdrant_db"
VECTOR_DB_DISTANCE_METHOD="cosine"
VECTOR_DB_PGVEC_INDEX_THRESHOLD = 300 # should be a large number


################Templates Configs###############
PRIMARY_LANG= "ar"
DEFAULT_LANG= "ar"



