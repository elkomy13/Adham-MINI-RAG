'''
this controller act as handler for all the projects in my app like if the user uplaod two pdf files so the projectcontroller will handle this as 
Each project = a separate context with its own files, embeddings, and data.
so project_id=proj_001 for AI PDF will have files like: /assets/files/proj_001/AI.pdf, /assets/files/proj_001/embeddings.json
project_id = proj_002 for finance.pdf /assets/files/proj_002/finance.pdf, /assets/files/proj_002/embeddings.json

so when a new user uploads a PDF, i will Generate a new project ID (e.g. proj_12345)
and Use ProjectController to create that directory

'''

from controllers.BaseController import BaseController

from fastapi import UploadFile

from models import ResponseSignal

import os

class ProjectController(BaseController):

    def __init__(self):
        super().__init__()

    def get_project_path(self,project_id:str):

        project_dir = os.path.join(
            self.files_dir,
            str(project_id)
        )

        if not os.path.exists(project_dir):
            os.makedirs(project_dir)
        
        return project_dir
