"""Neo4j Graph Database Provider for Insurance Knowledge Graph"""

from typing import List, Dict, Optional, Any
from langchain_community.graphs import Neo4jGraph
from helpers.config import get_settings
from .graph_queries import InsuranceQueries, AdvancedInsuranceQueries


class Neo4jProvider:
    """Provider for Neo4j graph database operations"""
    
    def __init__(self):
        settings = get_settings()
        self.graph = Neo4jGraph(
            url=settings.NEO4J_URI,
            username=settings.NEO4J_USERNAME,
            password=settings.NEO4J_PASSWORD,
            database="neo4j"
        )
    
    def execute_query(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """Execute a Cypher query and return results"""
        try:
            return self.graph.query(query, parameters or {})
        except Exception as e:
            raise Exception(f"Graph query failed: {str(e)}")
    
    def get_schema(self) -> str:
        """Get the graph schema"""
        return self.graph.schema
    
    def close(self):
        """Close the graph connection"""
        if hasattr(self.graph, 'close'):
            self.graph.close()


class InsuranceGraphQueries:
    """Pre-defined queries for insurance knowledge graph using query definitions"""
    
    def __init__(self, provider: Neo4jProvider):
        self.provider = provider
        self.queries = InsuranceQueries()
        self.advanced_queries = AdvancedInsuranceQueries()
    
    async def get_insurance_programs(self) -> List[Dict]:
        """Get all main insurance programs"""
        query = await self.queries.get_all_main_programs()
        return self.provider.execute_query(query)
    
    # async def get_programs_by_main(self, main_program_id: str) -> List[Dict]:
    #     """Get all programs under a main program"""
    #     query = self.queries.get_programs_by_main_id()
    #     return self.provider.execute_query(query, {"main_id": main_program_id})
    
    # async def get_price_tier_for_car(self, program_id: str, car_price: float) -> Optional[Dict]:
    #     """Get the appropriate price tier for a car based on its price"""
    #     query = self.queries.get_price_tier_by_car_price()
    #     result = self.provider.execute_query(query, {
    #         "program_id": program_id,
    #         "car_price": car_price
    #     })
    #     return result[0] if result else None
    
    # async def calculate_insurance_cost(self, program_id: str, car_price: float) -> Optional[Dict]:
    #     """Calculate insurance cost for a car"""
    #     tier = self.get_price_tier_for_car(program_id, car_price)
        
    #     if not tier:
    #         return None
        
    #     insurance_amount = car_price * tier['insurance_rate']
    #     total_cost = insurance_amount + tier['fixed_fee']
        
    #     return {
    #         "car_price": car_price,
    #         "tier_description": tier['description'],
    #         "insurance_rate": tier['insurance_rate'],
    #         "insurance_amount": insurance_amount,
    #         "fixed_fee": tier['fixed_fee'],
    #         "total_cost": total_cost,
    #         "coverage": {
    #             "personal_accidents": tier['personal_accidents'],
    #             "civil_liability": tier['civil_liability'],
    #             "road_dangers_km": tier['road_dangers_km']
    #         }
    #     }
    
    # async def get_all_tiers_for_program(self, program_id: str) -> List[Dict]:
    #     """Get all price tiers for a program"""
    #     query = self.queries.get_all_tiers_for_program()
    #     return self.provider.execute_query(query, {"program_id": program_id})
    
    # async def search_by_keywords(self, keywords: str) -> List[Dict]:
    #     """Search insurance information by keywords"""
    #     query = self.queries.search_by_keywords()
    #     return self.provider.execute_query(query, {"keywords": keywords})
    
    # async def get_complete_program_info(self, program_id: str) -> Dict:
    #     """Get complete information about a program including all tiers"""
    #     query = self.queries.get_complete_program_info()
    #     result = self.provider.execute_query(query, {"program_id": program_id})
    #     return result[0] if result else {}
    
    # async def compare_programs(self) -> List[Dict]:
    #     """Compare all available programs"""
    #     query = self.queries.compare_programs()
    #     return self.provider.execute_query(query)
    
    # async def get_tier_statistics(self) -> List[Dict]:
    #     """Get statistics about all tiers"""
    #     query = self.queries.get_tier_statistics()
    #     return self.provider.execute_query(query)
    
    # def find_best_program_for_price(self, car_price: float) -> List[Dict]:
    #     """Find the best (cheapest) program for a given car price"""
    #     query = self.queries.find_best_program_for_price()
    #     return self.provider.execute_query(query, {"car_price": car_price})
    
    # async def get_coverage_comparison(self) -> List[Dict]:
    #     """Compare coverage across all programs and tiers"""
    #     query = self.queries.get_coverage_comparison()
    #     return self.provider.execute_query(query)
    
    # async def validate_tier_coverage(self) -> List[Dict]:
    #     """Check for gaps in price tier coverage"""
    #     query = self.queries.validate_tier_coverage()
    #     return self.provider.execute_query(query)
    
    # def get_programs_by_deductible(self, with_agency: bool) -> List[Dict]:
    #     """Get programs filtered by deductible type"""
    #     query = self.queries.get_program_by_deductible_type()
    #     return self.provider.execute_query(query, {"with_agency": with_agency})
    
    # async def get_graph_statistics(self) -> List[Dict]:
    #     """Get overall graph statistics"""
    #     query = self.queries.get_graph_statistics()
    #     return self.provider.execute_query(query)
    
    # # Advanced queries
    # async def get_price_trend_analysis(self) -> List[Dict]:
    #     """Analyze price trends across tiers"""
    #     query = self.advanced_queries.get_price_trend_analysis()
    #     return self.provider.execute_query(query)
    
    # async def find_break_even_point(self) -> List[Dict]:
    #     """Find break-even points between programs"""
    #     query = self.advanced_queries.find_break_even_point()
    #     return self.provider.execute_query(query)
    
    # async def get_customer_recommendation(self, car_price: float) -> List[Dict]:
    #     """Get personalized program recommendation"""
    #     query = self.advanced_queries.get_customer_recommendation()
    #     return self.provider.execute_query(query, {"car_price": car_price})