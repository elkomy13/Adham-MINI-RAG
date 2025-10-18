'''
This file defines the FastAPI route (API endpoint) that handles uploading PDF files to your mini-RAG backend.
'''


from fastapi import FastAPI, APIRouter, Depends, UploadFile,status # UploadFile : FastAPI’s class for handling uploaded files asynchronously.

from fastapi.responses import JSONResponse

import os

from helpers import Settings,get_settings

from controllers.DataController import DataController
from controllers.ProjectController import ProjectController
from controllers.ProcessController import ProcessController

from .schemes.data import ProcessRequest


import aiofiles # enables asynchronous (non-blocking) file saving.

from models import ResponseSignal

'''
The logging module is a built-in Python module for writing logs (diagnostic messages).

You can think of logs as “print statements for developers,” but much more powerful — because they can be saved, filtered, and formatted automatically.
'''
import logging

# getting the same logger instance that Uvicorn (the FastAPI server) uses to show errors and messages in your console.
# so any any log will appear in the terminal where the FastAPI runs
logger =logging.getLogger('uvicorn.error')

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["api_v1", "data"],
)

@data_router.post("/upload/{project_id}")

async def upload_data(project_id:str, file:UploadFile, app_setting:Settings=Depends(get_settings)):


    # validate the uploaded file

    data_controller = DataController()

    is_valid, result_signal = data_controller.validate_upload_file(file=file)

    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": result_signal
            }
        )
    
    # get the project path and use it to get the file path

    project_dir_path= ProjectController().get_project_path(project_id=project_id)

    file_path, file_id = data_controller.generate_unique_filepath(
        orig_file_name=file.filename,
        project_id= project_id
    )

    '''
    Uses aiofiles to avoid blocking other requests.

    Reads the file in chunks of size FILE_DEFAULT_CHUNK_SIZE 512 KB.

    Efficient and safe for large PDFs.
    '''

    try:



        async with aiofiles.open(file_path, "wb") as f:

            while chunk:= await file.read(app_setting.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)

    except Exception as e:

        logger.error(f"Error while uploading file: {e}")

        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "signal": ResponseSignal.FILE_UPLOAD_FAILED.value
                }
            )
    
    # the file path all the validations and uploaded succefully
    return JSONResponse(
        content={
            "signal": ResponseSignal.FILE_UPLOAD_SUCCESS.value,
            "file_id": file_id,
            "file_path": file_path
        }
    )



@data_router.post("/process/{project_id}")
async def process_endpounts(project_id:str, process_request: ProcessRequest):

    file_id = process_request.file_id
    chunk_size= process_request.chunk_size
    overlap_size=process_request.overlap_size

    process_controller = ProcessController(project_id=project_id)

    file_content= process_controller.get_file_content(file_id=file_id)

    file_chunks = process_controller.process_file_content(
        file_content=file_content,
        file_id=file_id,
        chunk_size=chunk_size,
        overlap_size=overlap_size
    )

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.PROCESSING_FAILED.value
            }
        )

    return file_chunks
