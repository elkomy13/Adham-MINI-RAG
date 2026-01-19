"""Hybrid Controller combining RAG with Knowledge Graph"""

from typing import List, Dict, Optional, Any
from stores.graphdb.neo4j_provider import Neo4jProvider, InsuranceGraphQueries
from models.db_schemes import Project


class GraphController:
    """
    Hybrid controller that combines:
    - RAG (vector similarity search from documents)
    - Knowledge Graph (structured insurance data)
    """
    
    def __init__(self):
        # self.nlp_controller = nlp_controller
        self.graph_provider = Neo4jProvider()
        self.graph_queries = InsuranceGraphQueries(self.graph_provider)
    
    # async def query(
    #     self, 
    #     query_text: str,
    #     project: Project,
    #     use_graph: bool = True,
    #     use_rag: bool = True,
    #     car_price: Optional[float] = None,
    #     rag_limit: int = 5
    # ) -> Dict[str, Any]:
    #     """
    #     Hybrid query that combines graph and RAG results
        
    #     Args:
    #         query_text: User's question
    #         project: The project to query (for RAG)
    #         use_graph: Whether to query knowledge graph
    #         use_rag: Whether to use RAG (vector search)
    #         car_price: Optional car price for insurance calculations
    #         rag_limit: Number of documents to retrieve from RAG
        
    #     Returns:
    #         Combined results from both sources
    #     """
    #     results = {
    #         "query": query_text,
    #         "graph_results": None,
    #         "rag_results": None,
    #         "combined_answer": None
    #     }
        
    #     # Get structured data from knowledge graph
    #     if use_graph:
    #         results["graph_results"] = self._query_graph(query_text, car_price)
        
    #     # Get unstructured data from RAG
    #     if use_rag:
    #         results["rag_results"] = await self._query_rag(query_text, project, rag_limit)
        
    #     # Combine results
    #     results["combined_answer"] = await self._combine_results(
    #         query_text,
    #         results["graph_results"],
    #         results["rag_results"]
    #     )
        
    #     return results
    
    async def _query_graph(self, query_text: str) -> Dict:
        """Query the knowledge graph"""
        graph_data = {
            "programs": []
        }
        
        # Detect query intent
        query_lower = query_text.lower()
        
        # If asking about programs/options
        if any(word in query_lower for word in ['برنامج', 'برامج', 'program', 'خيار', 'option', "بنزين"]):
            graph_data["programs"] = await self.graph_queries.get_insurance_programs()
        
        return graph_data
    
#     async def _query_rag(self, query_text: str, project: Project, limit: int = 5) -> Dict:
#         """Query the RAG system (vector database)"""
#         try:
#             # Use the existing NLP controller's search method
#             search_results = await self.nlp_controller.search_vector_db_collection(
#                 project=project,
#                 text=query_text,
#                 limit=limit
#             )
            
#             if not search_results:
#                 return {"error": "No relevant documents found"}
            
#             # Format the results
#             formatted_results = {
#                 "documents": [
#                     {
#                         "text": doc.text,
#                         "metadata": doc.metadata if hasattr(doc, 'metadata') else {},
#                         "score": doc.score if hasattr(doc, 'score') else None
#                     }
#                     for doc in search_results
#                 ],
#                 "count": len(search_results)
#             }
            
#             return formatted_results
            
#         except Exception as e:
#             return {"error": f"RAG query failed: {str(e)}"}
    
#     async def _combine_results(
#         self, 
#         query: str,
#         graph_results: Optional[Dict],
#         rag_results: Optional[Dict]
#     ) -> str:
#         """
#         Combine and synthesize results from both sources
#         Uses LLM to create a coherent answer
#         """
#         context_parts = []
        
#         # Add graph results to context
#         if graph_results:
#             if graph_results.get("programs"):
#                 context_parts.append("البرامج المتاحة:")
#                 for prog in graph_results["programs"]:
#                     context_parts.append(f"- {prog.get('name', '')}: {prog.get('description', '')}")
            
#             if graph_results.get("calculation"):
#                 context_parts.append("\nحسابات التأمين:")
#                 for calc in graph_results["calculation"]:
#                     context_parts.append(f"""
# البرنامج: {calc.get('program_name', 'غير محدد')}
# سعر السيارة: {calc['car_price']:,.0f} جنيه
# نسبة التأمين: {calc['insurance_rate']*100}%
# قيمة التأمين: {calc['insurance_amount']:,.0f} جنيه
# الرسوم الثابتة: {calc['fixed_fee']:,.0f} جنيه
# الإجمالي: {calc['total_cost']:,.0f} جنيه
# الفئة السعرية: {calc['tier_description']}
# """)
            
#             if graph_results.get("search_results"):
#                 context_parts.append("\nنتائج البحث في قاعدة البيانات:")
#                 for result in graph_results["search_results"]:
#                     context_parts.append(f"- {result.get('name', '')}: {result.get('description', '')}")
        
#         # Add RAG results to context
#         if rag_results and not rag_results.get("error"):
#             context_parts.append("\nمعلومات إضافية من المستندات:")
#             if "documents" in rag_results:
#                 for idx, doc in enumerate(rag_results["documents"], 1):
#                     context_parts.append(f"\nمستند {idx}:")
#                     context_parts.append(doc["text"][:500])  # Limit text length
        
#         # Combine all context
#         combined_context = "\n".join(context_parts)
        
#         # If no context available, return a message
#         if not combined_context.strip():
#             return "عذراً، لم أتمكن من العثور على معلومات كافية للإجابة على سؤالك."
        
#         # Generate final answer using LLM
#         prompt = f"""
# بناءً على المعلومات التالية، أجب على السؤال بشكل شامل ودقيق:

# السؤال: {query}

# المعلومات المتاحة:
# {combined_context}

# قدم إجابة واضحة ومنظمة تجمع بين المعلومات المنظمة والمعلومات الوصفية.
# """
        
#         try:
#             # Build chat history for the generation
#             system_prompt = "أنت مساعد ذكي متخصص في التأمين على السيارات. مهمتك الإجابة على أسئلة العملاء بناءً على المعلومات المتاحة."
            
#             chat_history = [
#                 self.nlp_controller.generation_client.construct_prompt(
#                     prompt=system_prompt,
#                     role=self.nlp_controller.generation_client.enums.SYSTEM.value
#                 )
#             ]
            
#             # Generate the final answer
#             final_answer = self.nlp_controller.generation_client.generate_text(
#                 prompt=prompt,
#                 chat_history=chat_history
#             )
            
#             return final_answer
            
#         except Exception as e:
#             # Fallback: return the combined context directly
#             return f"المعلومات المتاحة:\n\n{combined_context}"
    
    # async def answer_hybrid_question(
    #     self,
    #     query: str,
    #     project: Project,
    #     car_price: Optional[float] = None,
    #     rag_limit: int = 5
    # ) -> Dict[str, Any]:
    #     """
    #     Convenience method similar to NLPController.answer_rag_question
    #     but uses both RAG and Knowledge Graph
        
    #     Args:
    #         query: User's question
    #         project: The project to query
    #         car_price: Optional car price for calculations
    #         rag_limit: Number of RAG documents to retrieve
            
    #     Returns:
    #         Dict with answer, graph_data, rag_data, and full_context
    #     """
    #     # Get hybrid results
    #     results = await self.query(
    #         query_text=query,
    #         project=project,
    #         use_graph=True,
    #         use_rag=True,
    #         car_price=car_price,
    #         rag_limit=rag_limit
    #     )
        
    #     return {
    #         "answer": results["combined_answer"],
    #         "graph_data": results["graph_results"],
    #         "rag_data": results["rag_results"],
    #         "query": query
    #     }
    
    # def calculate_insurance(
    #     self, 
    #     car_price: float, 
    #     program_id: Optional[str] = None
    # ) -> Dict:
    #     """
    #     Calculate insurance cost for a specific car
        
    #     Args:
    #         car_price: Price of the car
    #         program_id: Optional specific program, otherwise calculates for all
        
    #     Returns:
    #         Dictionary with calculation results
    #     """
    #     if program_id:
    #         return self.graph_queries.calculate_insurance_cost(program_id, car_price)
        
    #     # Calculate for all programs
    #     results = {}
    #     for pid in ['first_program', 'second_program']:
    #         calc = self.graph_queries.calculate_insurance_cost(pid, car_price)
    #         if calc:
    #             program_info = self.graph_queries.get_complete_program_info(pid)
    #             results[pid] = {
    #                 **calc,
    #                 "program_name": program_info.get('program_name', ''),
    #                 "agency_deductible": program_info.get('agency_deductible', 0)
    #             }
        
    #     return results
    
    # def get_program_comparison(self) -> Dict:
    #     """Get a comparison of all available programs"""
    #     programs = []
        
    #     for program_id in ['first_program', 'second_program']:
    #         info = self.graph_queries.get_complete_program_info(program_id)
    #         if info:
    #             programs.append(info)
        
    #     return {"programs": programs}
    
    # def __del__(self):
        # """Cleanup graph connection"""
        # if hasattr(self, 'graph_provider'):
        #     self.graph_provider.close()