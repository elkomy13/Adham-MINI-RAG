'''
here we will have the controller for NLP related operations
'''


from controllers.BaseController import BaseController
from controllers.GraphController import GraphController

from models.db_schemes import Project, DataChunk
from typing import List
from stores.llm.LLMEnums import DocumentTypeEnum
from stores.llm.templates.template_parser import TemplateParser
import json

class NLPController(BaseController):

    def __init__(self,template_parser, vectordb_client, embedding_client, generation_client):
        super().__init__()

        self.vectordb_client = vectordb_client
        self.embedding_client = embedding_client
        self.generation_client = generation_client
        self.template_parser =  template_parser




    def create_collection_name(self, project_id: str) -> str:
        return f"collection_{self.vectordb_client.default_vector_size}_{project_id}".strip()
    

    async def reset_vector_db_collection(self, project:Project):
        '''
        reset the vector db collection for the specified project 
        like when the our pdf is updated and added new content 
        so we can't modify the existing vectors 
        because the existing embeddings will be different when added a new content
        so we will reset the collection and re-add all the new embeddings again
        '''


        collection_name = self.create_collection_name(project_id=project.project_id)

        return await self.vectordb_client.delete_collection(collection_name=collection_name)

    

    async def get_vector_db_collection_info(self, project:Project) -> dict:
        '''
        get the vector db collection info for the specified project
        '''


        collection_name = self.create_collection_name(project_id=project.project_id)
        collection_info = await self.vectordb_client.get_collection_info(collection_name=collection_name)

        return json.loads(
            json.dumps(collection_info, default = lambda o: o.__dict__)
                          )


    async def index_into_vector_db(self, project:Project, chunks: List[DataChunk],
                             chunk_ids: List[int], 
                             do_reset: bool=False):
        '''
        index the given text and its embedding into the vector db for the specified project
        '''

        #step 1 get the collection name

        collection_name = self.create_collection_name(project_id=project.project_id)

        #step 2 get the texts and metadatas from the chunks and create the embeddings for the texts

        texts = [chunk.chunk_text for chunk in chunks]
        metadatas = [chunk.chunk_metadata for chunk in chunks]

        # Use batch embedding to respect API rate limits
        vectors = self.embedding_client.embed_text(texts, document_type=DocumentTypeEnum.DOCUMENT.value)


        #step 3 create the collection if not exists

        _ = await self.vectordb_client.create_collection(
            collection_name=collection_name,
            embedding_size=self.embedding_client.embedding_size,
            do_reset=do_reset
        )




        #step 4 insert into vector db

        _= await self.vectordb_client.insert_many(
            collection_name=collection_name,
            texts=texts,
            vectors=vectors,
            metadata=metadatas,
            record_ids=chunk_ids
        )


        return True



    async def search_vector_db_collection(self, project:Project, text: str, limit: int=5):
        # step 1: get the collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # step 2: create the embedding for the search text
        vectors = self.embedding_client.embed_text(
            text=text,
            document_type=DocumentTypeEnum.QUERY.value
        )
        if not vectors or len(vectors) == 0:
            return False
        
        query_vector =  None 

        if isinstance(vectors, list) and len(vectors) > 0 :
            query_vector = vectors[0]

        if not query_vector:
            return False

        # step 3: search the vector db for the similar texts
        search_results = await self.vectordb_client.search_by_vector(
            collection_name=collection_name,
            vector=query_vector,
            top_k=limit
        )

        if not search_results:
            return False

        # step 4: return the search results
        return search_results
    







    async def format_benzene_program(self, graph_data: dict) -> str:
        
        output = []
        output.append("## بيانات برامج التأمين المتاحة")
        output.append("")
        
        try:
            programs = graph_data.get('programs', [])
            
            if not programs:
                return "لا توجد بيانات متاحة"
            
            main_program = programs[0].get('main_program', {})
            program_type = main_program.get('type', 'غير محدد')
            sub_programs = main_program.get('programs', [])
            
            output.append(f"**نوع السيارة:** {program_type}")
            output.append("")
            output.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
            output.append("")
            
            for idx, program in enumerate(sub_programs, 1):
                program_name = program.get('name', f'البرنامج {idx}')
                agency_deductible = program.get('agency_deductible', 0)
                tiers = program.get('tiers', [])
                
                output.append(f"### {program_name}")
                output.append("")
                
                # عرض تحمل التوكيل
                if agency_deductible > 0:
                    output.append(f"**تحمل التوكيل:** {int(agency_deductible * 100)}% من قيمة فاتورة التوكيل")
                else:
                    output.append("**تحمل التوكيل:** لا يوجد (الشركة تتحمل 100%)")
                
                output.append("")
                output.append("**الشرائح السعرية:**")
                output.append("")
                
                # عرض الشرائح كنص
                for tier_idx, tier in enumerate(tiers, 1):
                    min_price = f"{tier.get('min_price', 0):,}"
                    max_price = f"{tier.get('max_price', 0):,}"
                    insurance_rate = f"{tier.get('insurance_rate', 0) * 100:.2f}%"
                    fixed_fee = tier.get('fixed_fee', 0)
                    personal_accidents = f"{tier.get('personal_accidents', 0):,}"
                    civil_liability = f"{tier.get('civil_liability', 0):,}"
                    road_dangers = tier.get('road_dangers_km', 0)
                    
                    output.append(f"**شريحة {tier_idx}: من {min_price} إلى {max_price} جنيه**")
                    output.append(f"  • نسبة التأمين: {insurance_rate}")
                    output.append(f"  • الرسوم الثابتة: {fixed_fee} جنيه")
                    output.append(f"  • الحوادث الشخصية: {personal_accidents} جنيه")
                    output.append(f"  • المسئولية المدنية: {civil_liability} جنيه")
                    output.append(f"  • تغطية أخطار الطريق: {road_dangers} كم")
                    output.append("")
                
                output.append("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
                output.append("")
            
        except Exception as e:
            return f"خطأ في معالجة البيانات: {str(e)}"
        
        return "\n".join(output)






    async def answer_rag_question(self, project:Project, query: str, limit: int=10) -> str:

        answer, full_prompt, chat_history = None, None, None
        
        graph_controller = GraphController()


        # step 1 : retrieve the relevant documents from the vector db
        retrieved_documents = await self.search_vector_db_collection(
            project=project,
            text=query,
            limit=limit
        )

        if not retrieved_documents or len(retrieved_documents) == 0:
            return answer, full_prompt, chat_history
        

        document_prompts = "\n".join([
            self.template_parser.get("rag", "document_prompt",
                                {
                                    "doc_num":idx+1,
                                    "chunk_text":self.generation_client.process_text(doc.text),
  
                                                            
            })

            for idx, doc in enumerate(retrieved_documents)
        ])

        


        graph_data = await graph_controller._query_graph( query_text = query )


        formated_graph_data =  await self.format_benzene_program(graph_data)

        print("formated_graph_data : ", formated_graph_data)


        graph_prompt = self.template_parser.get('rag', "graph_prompt",
                                                 {
                                        "graph_data": formated_graph_data
                                    }
                            )


        

        # step 2: build the llm prompt(tempelete) ( prompt engineering )
        system_prompt = self.template_parser.get("rag", "system_prompt")




        footer_prompt = self.template_parser.get('rag', "footer_prompt",
                                                 {
                                        "query": query
                                    }
                            )
        

        chat_history = [
            self.generation_client.construct_prompt(
                prompt = system_prompt,
                role = self.generation_client.enums.SYSTEM.value
            )
        ]

        full_prompt = "\n\n".join([
            document_prompts,
            # graph_prompt,
            footer_prompt,
        ])

        print("document_prompts : ", document_prompts)
        answer= self.generation_client.generate_text(
            prompt=full_prompt,
            chat_history=chat_history
        )

        return answer, full_prompt, chat_history



    







        
