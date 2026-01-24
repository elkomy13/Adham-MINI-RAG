'''
This file defines the FastAPI route (API endpoint) that push the vectors to the database, get info about this data like the metadata and search and find the similar texts to the vector
'''



from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
import logging
from models import ProjectModel

from routes.schemes.nlp import PushRequest
from routes.schemes.nlp import SearchRequest

from controllers.NLPController import NLPController

from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
import json
from tqdm.auto import tqdm

logger = logging.getLogger('uvicorn.error')

nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1", "nlp"],
)


@nlp_router.post("/index/push/{project_id}")
async def push_vectors_to_db(request: Request, project_id: int, push_request: PushRequest):
    """
    get chunks of specific project then creates the embeddings and Push it into vector database.
    """
    project_model = await ProjectModel.create_instance(request.app.db_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)

    chunk_model = await ChunkModel.create_instance(request.app.db_client)
    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"Project with id {project_id} not found."}
        )

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client,
        template_parser = request.app.template_parser
    )

    has_records=True
    page_no=1
    inserted_items_count=0
    idx=0

    collection_name =  nlp_controller.create_collection_name(project_id=project.project_id)


    _ = await request.app.vectordb_client.create_collection(
        collection_name = collection_name,
        embedding_size = request.app.embedding_client.embedding_size,
        do_reset = push_request.do_reset
    )

    # setup batching

    '''
    Adding a progress bar to monitor the process on indexing the chunks in the vector db 
    this mean if the 10 chunk's vectors add to the vector db the bar moves forward 10 steps and so on
    until finishing indexing all the chunk's vectors
    '''

    total_chunks_count = await chunk_model.get_total_chunks_count(project_id=project.project_id)
    progress_bar = tqdm(total=total_chunks_count, desc = "vector indexing...", position=0)


    while(has_records):

        page_chunks= await chunk_model.get_project_chunks(project_id=project.project_id, page_no=page_no)

        # print("page_chunks to be indexed: ", page_chunks)
        
        if len(page_chunks)>0:
            page_no+=1

        if not page_chunks or len(page_chunks)==0:
            has_records=False
            # print("No chunks to process. Exiting loop.")
            break

        chunks_ids = [c.chunk_id for c in page_chunks]
        logger.info(f"Processing page {page_no}: {len(page_chunks)} chunks, chunk_ids: {chunks_ids}")
        idx += len(page_chunks)

        is_inserted = await nlp_controller.index_into_vector_db(
            project=project,
            chunks=page_chunks,
            chunk_ids=chunks_ids
            )
        
        
        if not is_inserted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": f"Failed to push vectors into vector database for project id {project_id}."}
            )
        
        progress_bar.update(len(page_chunks))
        
        inserted_items_count+=len(page_chunks)
        
    return JSONResponse(
        content={
            "signal": "SUCCESS",
            "inserted_items_count": inserted_items_count
        }
    )
    
    

@nlp_router.get("/index/info/{project_id}")
async def get_vector_db_collection_info(request: Request, project_id: int):
    """
    get vector db collection info for the specified project
    """
    project_model = await ProjectModel.create_instance(request.app.db_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)

    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"Project with id {project_id} not found."}
        )

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client,
        template_parser = request.app.template_parser
    )

    collection_info = await nlp_controller.get_vector_db_collection_info(project=project)


    

    return JSONResponse(
        content={
            "signal": "SUCCESS",
            "collection_info": collection_info
        }
    )


@nlp_router.post("/index/search/{project_id}")
async def search_similar_texts(request: Request, project_id: int, search_request: SearchRequest):
    """
    search similar texts in vector db for the specified project with optional price filtering
    """
    project_model = await ProjectModel.create_instance(request.app.db_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)

    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"Project with id {project_id} not found."}
        )

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client,
        template_parser = request.app.template_parser
    )

    # Use hybrid search with price filtering if price is provided
    results = await nlp_controller.search_by_price_and_text(
        project=project,
        text=search_request.text,
        price=search_request.price, 
        limit=search_request.limit
    )

    return JSONResponse(
        content={
            "signal": "SUCCESS",
            "results": json.loads(
                json.dumps(results, default = lambda o: o.__dict__)
            ) if results else []
        }
    )



## endpoint for question answering by make the LLM using the docs in the vector db to answer the question
@nlp_router.post("/index/answer/{project_id}")
async def answer_rag(request: Request, project_id: int, search_request: SearchRequest):

    project_model = await ProjectModel.create_instance(request.app.db_client)

    project = await project_model.get_project_or_create_one(project_id=project_id)

    if not project:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"Project with id {project_id} not found."}
        )

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        embedding_client=request.app.embedding_client,
        generation_client=request.app.generation_client,
        template_parser = request.app.template_parser
    )


    answer, full_prompt, chat_history = await nlp_controller.answer_rag_question(
        project=project,
        query=search_request.text,
        price = search_request.price,
        limit=search_request.limit
    )
    if not answer:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"message": f"Failed to generate answer for project id {project_id}."}
        )
    
    return JSONResponse(
        content={
            "signal": "SUCCESS",
            "answer": answer,
            "full_prompt": full_prompt,
            # "chat_history": chat_history
        }
    )   
