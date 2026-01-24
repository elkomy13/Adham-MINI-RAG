from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnum import DistanceMethodEnums, PgVectorTableSchemeEnums, PgVetorIndexTypeEnums, PgVectorDistanceMethodEnums
from models.db_schemes import RetrievedDocument
from typing import List
import logging
from sqlalchemy.sql import text as sql_text
import json


'''
each project will have it is pgvector table (collection) that stored the documents embeddings inside it

so if i have a project 1 and upload inside it 2 pdfs (assets) so asset 1 ( pdf 1) will have a collection and 
asset 2 (pdf) will have a collection and both of them will have the same project id
'''


class PGVectorProvider(VectorDBInterface):
    def __init__(self, db_client:str, default_vector_size:int = 786,
                  distance_method: str = None,
                  index_threshold: int = 100):
        
        self.db_client = db_client
        
        self.default_vector_size = default_vector_size 
        self.pgvector_table_prefix = PgVectorTableSchemeEnums._PREFIX.value
        self.index_threshold = index_threshold

        if distance_method == DistanceMethodEnums.COSINE.value:
            distance_method = PgVectorDistanceMethodEnums.COSINE.value
        elif distance_method == DistanceMethodEnums.DOT.value:
            distance_method = PgVectorDistanceMethodEnums.DOT.value

        self.distance_method = distance_method

        '''
        ensure that every collection name will have the same suffix
        '''
        self.default_index_name = lambda collection_name : f"{collection_name}_vector_idx"

        self.logger = logging.getLogger("fastapi")



    async def connect(self):
        '''
        we already make the connection in the init while making this line
        self.db_client = db_client this will take the db_client that in the main and connect to it directly
        but here we will make sure to install the vector extension, This is required for pgvector data type
        '''
        async with self.db_client() as session:
            try:
                # Check if vector extension already exists
                result = await session.execute(sql_text(
                    "SELECT 1 FROM pg_extension WHERE extname = 'vector'"
                ))
                extension_exists = result.scalar_one_or_none()
                
                if not extension_exists:
                    # Only create if it doesn't exist
                    await session.execute(sql_text("CREATE EXTENSION vector"))
                    await session.commit()
            except Exception as e:
                # If extension already exists or any other error, just log and continue
                self.logger.warning(f"Vector extension setup: {str(e)}")
                await session.rollback()

    

    # async def connect(self):


    #     async with self.db_client() as session:
    #         async with session.begin():
    #             await session.execute(sql_text(
    #                 "CREATE EXTENSION IF NOT EXISTS vector"
    #             ))
    #             await session.commit()

    async def disconnect(self):
        pass


    async def is_collection_exists(self, collection_name) -> bool:
        record = None
        async with self.db_client() as session:
            async with session.begin():
                list_tbl = sql_text(f'SELECT * FROM pg_tables WHERE tablename = :collection_name')
                results = await session.execute(list_tbl, {"collection_name": collection_name})
                record = results.scalar_one_or_none()

        return record


    async def list_all_collections(self) -> List:

        '''
        the collection will have a prefix after it is name like wethaq.pdf_pgvector
        '''
        records =[]
        async with self.db_client() as session:
            async with session.begin():

                list_tbl = sql_text('SELECT tablename FROM pg_tables WHERE tablename LIKE :prefix')

                results = await session.execute(list_tbl, {"prefix": self.pgvector_table_prefix})
                records = results.scalars.all()

        return records
    
    async def get_collection_info(self, collection_name) -> dict:

        '''
        here we will return the metadata of that collection (pgvector table)
        and also how many rows in this collection
        '''
        async with self.db_client() as session:
            async with session.begin():
                table_info_sql = sql_text(
                    f'''
                    SELECT schemaname, tablename, tableowner, tablespace, hasindexes
                    from pg_tables
                    where tablename = :collection_name
                    '''
                )

                count_sql = sql_text(f'select count(*) from {collection_name}')

                table_info = await session.execute(table_info_sql, {'collection_name':collection_name})
              
                record_count = await session.execute(count_sql)

                table_data = table_info.fetchone()
                # table data should have (<schemaname>, <tablename>, <tableowner>, <tablespace>, <hasindexes>)
                
                if not table_data:
                    return None

                return{
                    "table_info":{
                        "schemaname": table_data[0],
                        "tablename": table_data[1],
                        "tableowner": table_data[2],
                        "tablespace": table_data[3],
                        "hasindexes": table_data[4],
                    },
                    "record_count": record_count.scalar_one()
                }


    async def delete_collection(self, collection_name):
        async with self.db_client() as session:
            async with session.begin():
                self.logger.info(f"deleting collection name {collection_name}")

                delete_sql = sql_text(f"drop table if exists {collection_name}")
                await session.execute(delete_sql)
                await session.commit()

        return True
    

    async def create_collection(self, collection_name, embedding_size, do_reset = False):


        if do_reset:
            _ = await self.delete_collection(collection_name=collection_name)

        is_collection_existed = await self.is_collection_exists(collection_name=collection_name)
        if not is_collection_existed:
            self.logger.info(f"Creating collection name {collection_name}")


            async with self.db_client() as session:
                async with session.begin():
                                          
                    create_sql = sql_text(
                        f'CREATE TABLE {collection_name} ('
                            f'{PgVectorTableSchemeEnums.ID.value} bigserial PRIMARY KEY,'
                            f'{PgVectorTableSchemeEnums.TEXT.value} text, '
                            f'{PgVectorTableSchemeEnums.VECTOR.value} vector({embedding_size}), '
                            f'{PgVectorTableSchemeEnums.METADATA.value} jsonb DEFAULT \'{{}}\', '
                            f'{PgVectorTableSchemeEnums.CHUNK_ID.value} integer, '
                            f'FOREIGN KEY ({PgVectorTableSchemeEnums.CHUNK_ID.value}) REFERENCES chunks(chunk_id)'
                        ')'
                    )
                    await session.execute(create_sql)
                    await session.commit()
            
            return True

        return False
    


    async def is_index_existed(self, collection_name: str) -> bool:

        index_name = self.default_index_name(collection_name)
        async with self.db_client() as session:
            async with session.begin():
                check_sql  =  sql_text(f"""
                                        select 1 
                                       from pg_indexes
                                       where tablename = :collection_name
                                       and indexname = :index_name
                                       """)
                results = await session.execute(check_sql,{
                    "collection_name":collection_name,
                    "index_name":index_name
                })

        return bool(results.scalar_one_or_none())
    

    async def create_vector_index(self, collection_name: str, index_type: str = PgVetorIndexTypeEnums.HNSW.value):

        # check if index not existed
        is_index_existed = await self.is_index_existed(collection_name)
        if not is_index_existed:
            async with self.db_client() as session:
                async with session.begin():
                    count_sql = sql_text(f"""
                                        select count(*) from {collection_name}
                                         """)
                    result =  await session.execute(count_sql)
                    record_count = result.scalar_one()

                    if record_count < self.index_threshold:
                        return False
                    
                    """
                    here we will apply the indexing on the column name vector that inside the desired table (collection_name)
                    by passing the index type hnsw or ivfflat and the distance method that will be used either cosine or dot
                    """
                    self.logger.info(f"start creating index for this collection name{collection_name}")
                    index_name  = self.default_index_name(collection_name)
                    create_index_sql =  sql_text(f"""
                                                create index {index_name} on {collection_name}
                                                using {index_type} ( {PgVectorTableSchemeEnums.VECTOR.value} {self.distance_method} )
                                                 """)
                    

                    await session.execute(create_index_sql)


                    self.logger.info(f"end creat index for this collection name{collection_name}")



        else:
            return False
        

    async def reset_vector_index(self, collection_name: str, 
                                    index_type: str = PgVetorIndexTypeEnums.HNSW.value) -> bool:
        

        """
        in this method i made it if we want to delete the index and apply another index
        """
        index_name = self.default_index_name(collection_name)
        async with self.db_client() as session:
            async with session.begin():
                drop_sql = sql_text(f'DROP INDEX IF EXISTS {index_name}')
                await session.execute(drop_sql)
        
        return await self.create_vector_index(collection_name=collection_name, index_type=index_type)







    async def insert_one(self, collection_name, text, vector, metadata = None, record_id = None):
        '''
        record id here is the chunk_id
        '''
        is_collection_existed = await self.is_collection_exists(collection_name=collection_name)

        if not is_collection_existed:
            self.logger.info(f"can not insert new row to non existed collection {collection_name}")

            return False
        
        if not record_id:
            self.logger.info(f"can not insert new row without chunk_id")
            return False

        
        async with self.db_client() as session:
            async with session.begin():
                insert_sql = sql_text(f'INSERT INTO {collection_name} '
                        f'({PgVectorTableSchemeEnums.TEXT.value}, {PgVectorTableSchemeEnums.VECTOR.value}, {PgVectorTableSchemeEnums.METADATA.value}, {PgVectorTableSchemeEnums.CHUNK_ID.value}) '
                        'VALUES (:text, :vector, :metadata, :chunk_id)'
                        )
                
                metadata_json = json.dumps(metadata, ensure_ascii=False) if metadata is not None else "{}"


                await session.execute(insert_sql, {
                    'text': text,
                    # the vector is a list [0,1,2,3 ] but postgresql needs it string
                    # so we convert each element in the list to str 
                    'vector': "["+ ','.join([str(v) for v in vector ]) +"]",
                    'metadata': metadata_json,
                    'chunk_id': record_id
                })
                await session.commit()

        await self.create_vector_index(collection_name=collection_name)


        return True
    



    async def insert_many(self, collection_name, texts, vectors, metadata = None, record_ids = None, batch_size = 50):
        is_collection_existed = await self.is_collection_exists(collection_name=collection_name)

        if not is_collection_existed:
            self.logger.info(f"can not insert new row to non existed collection {collection_name}")

            return False

        if record_ids is None or len(record_ids)==0:
            self.logger.error(f"record_ids is None - cannot insert without chunk IDs")
            return False
        
        
        
        # we know that each chunk must have a vector
        # so we check here if number of vectors is equal to number of chunk_ids
        if len(vectors) != len(record_ids):
            self.logger.error(f"Mismatch: vectors count ({len(vectors)}) != chunk_ids count ({len(record_ids)})")
            return False
        

        # make sure that we have a metadata the same number of texts
        
        if not metadata or len(metadata) == 0:
            metadata = [None] * len(texts)

            
        

        async with self.db_client() as session:
            async with session.begin():
                for i in range(0, len(texts), batch_size):
                    batch_texts = texts[i:i+batch_size]
                    batch_vectors = vectors[i:i+batch_size]
                    batch_metadata = metadata[i:i+batch_size]
                    batch_record_ids = record_ids[i:i+batch_size]

                    values = []

                    for _text, _vector, _metadata, _record_id in zip(batch_texts, batch_vectors, batch_metadata, batch_record_ids):
                        
                        metadata_json = json.dumps(_metadata, ensure_ascii=False) if _metadata is not None else "{}"
                        values.append({
                            'text': _text,
                            'vector': "[" + ",".join([ str(v) for v in _vector ]) + "]",
                            'metadata': metadata_json,
                            'chunk_id': _record_id
                        })
                    
                    batch_insert_sql = sql_text(f'INSERT INTO {collection_name} '
                                    f'({PgVectorTableSchemeEnums.TEXT.value}, '
                                    f'{PgVectorTableSchemeEnums.VECTOR.value}, '
                                    f'{PgVectorTableSchemeEnums.METADATA.value}, '
                                    f'{PgVectorTableSchemeEnums.CHUNK_ID.value}) '
                                    f'VALUES (:text, :vector, :metadata, :chunk_id)')
                    
                    await session.execute(batch_insert_sql, values)

        await self.create_vector_index(collection_name=collection_name)

      

        return True
    


    async def search_by_vector(self, collection_name, vector, top_k):

        '''
        search by vector and return the most similar text with it is score and metadata
        '''

        is_collection_existed = await self.is_collection_exists(collection_name=collection_name)

        if not is_collection_existed:
            self.logger.info(f"can not search in non existed collection {collection_name}")

            return False
        
        vector = "[" + ','.join([str(v) for v in vector]) + "]"
        async with self.db_client() as session:
            async with session.begin():
                search_sql = sql_text(f'SELECT {PgVectorTableSchemeEnums.TEXT.value} as text, 1 - ({PgVectorTableSchemeEnums.VECTOR.value} <=> :vector) as score, {PgVectorTableSchemeEnums.METADATA.value} as metadata'
                                      f' FROM {collection_name}'
                                      ' ORDER BY score DESC '
                                      f'LIMIT {top_k}'
                                      )
                
                result = await session.execute(search_sql, {"vector": vector})

                records = result.fetchall()

                return [
                    RetrievedDocument(
                        text=record.text,
                        score=record.score,
                        metadata=record.metadata if record.metadata else {}
                    )
                    for record in records
                ]


        





    




        






