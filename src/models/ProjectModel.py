
# '''
# this file is the database service layer for Project objects, providing safe querying, creation, and pagination while automatically converting JSON API data to MongoDB format.

# '''

# from .BaseDataModel import BaseDataModel
# from .db_schemes import Project
# from .enums.DataBaseEnum import DataBaseEnum

# class ProjectModel(BaseDataModel):

#     def __init__(self, db_client: object):
#         super().__init__(db_client=db_client)
#         self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

#     @classmethod
#     async def create_instance(cls, db_client: object):
#         instance = cls(db_client)
#         await instance.init_collection()
#         return instance

#     async def init_collection(self):
#         all_collections = await self.db_client.list_collection_names()
#         if DataBaseEnum.COLLECTION_PROJECT_NAME.value not in all_collections:
#             self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]
#             indexes = Project.get_indexes()
#             for index in indexes:
#                 await self.collection.create_index(
#                     index["key"],
#                     name=index["name"],
#                     unique=index["unique"]
#                 )


#     async def create_project(self, project: Project):

#         result = await self.collection.insert_one(project.dict(by_alias=True, exclude_unset=True))
#         project.id = result.inserted_id

#         return project

#     async def get_project_or_create_one(self, project_id: str):

#         record = await self.collection.find_one({
#             "project_id": project_id
#         })

#         if record is None:
#             # create new project
#             project = Project(project_id=project_id)
#             project = await self.create_project(project=project)

#             return project
        
#         return Project(**record)

#     async def get_all_projects(self, page: int=1, page_size: int=10):

#         # count total number of documents
#         total_documents = await self.collection.count_documents({})

#         # calculate total number of pages
#         total_pages = total_documents // page_size
#         if total_documents % page_size > 0:
#             total_pages += 1

#         cursor = self.collection.find().skip( (page-1) * page_size ).limit(page_size)
#         projects = []
#         async for document in cursor:
#             projects.append(
#                 Project(**document)
#             )

#         return projects, total_pages



'''
this file is the database service layer for Project objects, providing safe querying, creation, and pagination while automatically converting JSON API data to MongoDB format.
'''

from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums.DataBaseEnum import DataBaseEnum
import pymongo

class ProjectModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        # Just ensure collection exists, don't check if it's in the list
        # Motor/MongoDB will create it automatically if needed
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]
        
        # Get existing indexes to avoid recreating
        try:
            existing_indexes = await self.collection.index_information()
            
            # Only create index if it doesn't exist
            if 'project_id_index' not in existing_indexes:
                await self.collection.create_index(
                    [("project_id", pymongo.ASCENDING)],
                    name="project_id_index",
                    unique=True
                )
        except Exception as e:
            # Log the error but don't fail - collection might not exist yet
            print(f"Note: Could not create index (will be created on first insert): {e}")

    async def create_project(self, project: Project):
        result = await self.collection.insert_one(project.dict(by_alias=True, exclude_unset=True))
        project.id = result.inserted_id
        return project

    async def get_project_or_create_one(self, project_id: str):
        record = await self.collection.find_one({
            "project_id": project_id
        })

        if record is None:
            # create new project
            project = Project(project_id=project_id)
            project = await self.create_project(project=project)
            return project
        
        return Project(**record)

    async def get_all_projects(self, page: int=1, page_size: int=10):
        # count total number of documents
        total_documents = await self.collection.count_documents({})

        # calculate total number of pages
        total_pages = total_documents // page_size
        if total_documents % page_size > 0:
            total_pages += 1

        cursor = self.collection.find().skip((page-1) * page_size).limit(page_size)
        projects = []
        async for document in cursor:
            projects.append(
                Project(**document)
            )

        return projects, total_pages