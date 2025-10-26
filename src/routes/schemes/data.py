'''
defines a Pydantic model called ProcessRequest, which is used to validate and structure the data coming from API requests — specifically, requests related to processing uploaded files (like chunking them in your mini-RAG pipeline).

Automatically convert incoming JSON requests into a strongly typed Python object

why this?

If you don’t use a Pydantic model (like ProcessRequest), FastAPI will give you the raw JSON data from the request — just a Python dictionary,
Now you have to:

Check manually that file_id exists.

Check that chunk_size is an integer.

Add default values if something is missing.

Handle wrong types, e.g. if someone sends "chunk_size": "abc".

That’s a lot of manual work and error-prone code. 

but if using FastAPI + Pydantic automatically:

Reads the JSON from the HTTP request.

Converts it into a Python object (ProcessRequest).

Checks that every field matches the expected type.

Fills in default values for missing optional fields.

Rejects invalid data with a clear error response (e.g., HTTP 422)
'''


from pydantic import BaseModel
from typing import Optional

class ProcessRequest(BaseModel):
    file_id: str = None
    chunk_size: Optional[int] = 100
    overlap_size: Optional[int] = 20
    do_reset: Optional[int] = 0

    '''
        When do_reset = 0 → Don’t reset
        → Continue processing with existing data, cache, embeddings, or progress.

        When do_reset = 1 →  Do reset
        → Clear old data, start from scratch, rebuild embeddings, re-chunk the file, or re-index the document.
'''