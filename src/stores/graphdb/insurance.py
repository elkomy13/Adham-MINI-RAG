import os
from typing import List, Dict
from langchain_community.graphs import Neo4jGraph

from helpers.config import get_settings


settings = get_settings()
graph = Neo4jGraph(
    url=settings.NEO4J_URI,
    username=settings.NEO4J_USERNAME,
    password=settings.NEO4J_PASSWORD,
    database="neo4j"
)


class Insurance:
    def __init__(self):
        self.app_settings = get_settings()

        

    def delete_all_insurance_data(self):
        """Delete all insurance-related nodes and relationships"""
        return """
        MATCH (n)
        WHERE n:MainProgram OR n:Program OR n:PriceTier
        DETACH DELETE n
        """


    def create_main_comprehensive_insurance(self):
        """Create main comprehensive insurance program for gasoline cars"""
        return """
        MERGE (p:MainProgram {id: 'comprehensive_gasoline'})
        SET p.name = 'تأمين شامل',
            p.type = 'سيارات تعمل بالبنزين',
            p.description = 'البرنامج الرئيسي للتأمين الشامل للسيارات التي تعمل بالبنزين'
        
        RETURN p
        """


    def create_first_program_with_agency(self):
        """Create البرنامج الأول with agency deductible"""
        return """
        // Create البرنامج الأول
        MERGE (p:Program {id: 'first_program'})
        SET p.name = 'البرنامج الأول',
            p.description = 'برنامج بتحمل توكيل 10%'
        
        // Create price tiers for البرنامج الأول with coverage details
        CREATE (t1:PriceTier {id: 'first_tier_0_600k'})
        SET t1.min_price = 0,
            t1.max_price = 600000,
            t1.insurance_rate = 0.02,
            t1.fixed_fee = 300,
            t1.description = '0 : 600,000',
            t1.personal_accidents = 50000,
            t1.civil_liability = 50000,
            t1.road_dangers_km = 300
        
        CREATE (t2:PriceTier {id: 'first_tier_600k_1m'})
        SET t2.min_price = 600001,
            t2.max_price = 1000000,
            t2.insurance_rate = 0.018,
            t2.fixed_fee = 300,
            t2.description = '600,001 : 1,000,000',
            t2.personal_accidents = 50000,
            t2.civil_liability = 50000,
            t2.road_dangers_km = 300
        
        CREATE (t3:PriceTier {id: 'first_tier_1m_2.5m'})
        SET t3.min_price = 1000001,
            t3.max_price = 2500000,
            t3.insurance_rate = 0.016,
            t3.fixed_fee = 500,
            t3.description = '1,000,001 : 2,500,000',
            t3.personal_accidents = 100000,
            t3.civil_liability = 100000,
            t3.road_dangers_km = 300
        
        CREATE (t4:PriceTier {id: 'first_tier_2.5m_4m'})
        SET t4.min_price = 2500001,
            t4.max_price = 4000000,
            t4.insurance_rate = 0.015,
            t4.fixed_fee = 500,
            t4.description = '2,500,001 : 4,000,000',
            t4.personal_accidents = 100000,
            t4.civil_liability = 100000,
            t4.road_dangers_km = 300
        
        CREATE (t5:PriceTier {id: 'first_tier_4m_9m'})
        SET t5.min_price = 4000001,
            t5.max_price = 9000000,
            t5.insurance_rate = 0.014,
            t5.fixed_fee = 500,
            t5.description = '4,000,001 : 9,000,000',
            t5.personal_accidents = 100000,
            t5.civil_liability = 100000,
            t5.road_dangers_km = 300
        
        // Connect tiers to program 
        WITH p, t1, t2, t3, t4, t5
        CREATE (p)-[:HAS_TIER]->(t1)
        CREATE (p)-[:HAS_TIER]->(t2)
        CREATE (p)-[:HAS_TIER]->(t3)
        CREATE (p)-[:HAS_TIER]->(t4)
        CREATE (p)-[:HAS_TIER]->(t5)
        
        // Connect to main program with agency deductible
        WITH p
        MATCH (main:MainProgram {id: 'comprehensive_gasoline'})
        MERGE (main)-[r:HAS_PROGRAM {type: 'مع تحمل توكيل'}]->(p)
        SET r.agency_deductible = 0.10,
            r.description = 'تحمل توكيل 10%'
        
        RETURN p
        """


    def create_second_program_without_agency(self):
        """Create البرنامج الثاني without agency deductible"""
        return """
        // Create البرنامج الثاني
        MERGE (p2:Program {id: 'second_program'})
        SET p2.name = 'البرنامج الثاني',
            p2.description = 'برنامج بدون تحمل توكيل'
        
        // Create price tiers for البرنامج الثاني with coverage details
        CREATE (t1:PriceTier {id: 'second_tier_0_600k'})
        SET t1.min_price = 0,
            t1.max_price = 600000,
            t1.insurance_rate = 0.0225,
            t1.fixed_fee = 300,
            t1.description = '0 : 600,000',
            t1.personal_accidents = 50000,
            t1.civil_liability = 50000,
            t1.road_dangers_km = 300
        
        CREATE (t2:PriceTier {id: 'second_tier_600k_1m'})
        SET t2.min_price = 600001,
            t2.max_price = 1000000,
            t2.insurance_rate = 0.02,
            t2.fixed_fee = 300,
            t2.description = '600,001 : 1,000,000',
            t2.personal_accidents = 50000,
            t2.civil_liability = 50000,
            t2.road_dangers_km = 300
        
        CREATE (t3:PriceTier {id: 'second_tier_1m_2.5m'})
        SET t3.min_price = 1000001,
            t3.max_price = 2500000,
            t3.insurance_rate = 0.018,
            t3.fixed_fee = 500,
            t3.description = '1,000,001 : 2,500,000',
            t3.personal_accidents = 100000,
            t3.civil_liability = 100000,
            t3.road_dangers_km = 300
        
        CREATE (t4:PriceTier {id: 'second_tier_2.5m_4m'})
        SET t4.min_price = 2500001,
            t4.max_price = 4000000,
            t4.insurance_rate = 0.017,
            t4.fixed_fee = 500,
            t4.description = '2,500,001 : 4,000,000',
            t4.personal_accidents = 100000,
            t4.civil_liability = 100000,
            t4.road_dangers_km = 300

        CREATE (t5:PriceTier {id: 'second_tier_4m_9m'})
        SET t5.min_price = 4000001,
            t5.max_price = 9000000,
            t5.insurance_rate = 0.016,
            t5.fixed_fee = 500,
            t5.description = '4,000,001 : 9,000,000',
            t5.personal_accidents = 100000,
            t5.civil_liability = 100000,
            t5.road_dangers_km = 300
        
        // Connect tiers to program (using MERGE to avoid duplicates)
        WITH p2, t1, t2, t3, t4, t5
        CREATE (p2)-[:HAS_TIER]->(t1)
        CREATE (p2)-[:HAS_TIER]->(t2)
        CREATE (p2)-[:HAS_TIER]->(t3)
        CREATE (p2)-[:HAS_TIER]->(t4)
        CREATE (p2)-[:HAS_TIER]->(t5)
        
        // Connect to main program without agency deductible
        WITH p2
        MATCH (main:MainProgram {id: 'comprehensive_gasoline'})
        MERGE (main)-[r:HAS_PROGRAM {type: 'بدون تحمل توكيل'}]->(p2)
        SET r.agency_deductible = 0,
            r.description = 'بدون تحمل توكيل'
        
        RETURN p2
        """




    ## test quries




    # def get_all_main_programs(self) -> List[Dict]:
    #     """Query to get all main insurance programs with their complete hierarchy"""
    #     query = """
    #     MATCH (main:MainProgram)
    #     OPTIONAL MATCH (main)-[r:HAS_PROGRAM]->(prog:Program)
    #     OPTIONAL MATCH (prog)-[:HAS_TIER]->(tier:PriceTier)
    #     WITH main, r, prog, tier
    #     ORDER BY tier.min_price
    #     WITH main, r, prog, 
    #         COLLECT({
    #             id: tier.id,
    #             min_price: tier.min_price,
    #             max_price: tier.max_price,
    #             insurance_rate: tier.insurance_rate,
    #             fixed_fee: tier.fixed_fee,
    #             description: tier.description,
    #             personal_accidents: tier.personal_accidents,
    #             civil_liability: tier.civil_liability,
    #             road_dangers_km: tier.road_dangers_km
    #         }) as tiers
    #     WITH main, 
    #         COLLECT({
    #             id: prog.id,
    #             name: prog.name,
    #             description: prog.description,
    #             relationship_type: r.type,
    #             agency_deductible: r.agency_deductible,
    #             relationship_description: r.description,
    #             tiers: tiers
    #         }) as programs
    #     RETURN {
    #         id: main.id,
    #         name: main.name,
    #         type: main.type,
    #         description: main.description,
    #         programs: programs
    #     } as main_program
    #     ORDER BY main.name
    #     """
        
    #     result = graph.query(query)
    #     print(result)
        
        
    #     return result



    # def get_all_main_programs(self) -> str:
    #     """Query to get all main insurance programs"""
    #     query =  """
    #     MATCH (main:MainProgram)
    #     RETURN main.id as id, 
    #            main.name as name, 
    #            main.type as type, 
    #            main.description as description
    #     ORDER BY main.name
    #     """
    #     result = graph.query(query)
    #     print(f"the results are {result}")
    #     return result
    
    



    # def get_price_trend_analysis(self) -> str:
    #     """Analyze how insurance rates change across price tiers"""
    #     query = """
    #     MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
    #     WITH p, t
    #     ORDER BY t.min_price
    #     RETURN p.name as program,
    #            collect({
    #                range: t.description,
    #                rate: t.insurance_rate,
    #                avg_price: (t.min_price + t.max_price) / 2.0,
    #                cost_at_min: t.min_price * t.insurance_rate + t.fixed_fee,
    #                cost_at_max: t.max_price * t.insurance_rate + t.fixed_fee
    #            }) as tier_analysis
    #     """
    #     result = graph.query(query)
    #     print(f"the results are {result}")
    #     return result


    # @staticmethod
    # def get_programs_by_main_id() -> str:
    #     """Query to get all programs under a main program"""
    #     return """
    #     MATCH (main:MainProgram {id: $main_id})-[r:HAS_PROGRAM]->(p:Program)
    #     RETURN p.id as program_id, 
    #            p.name as program_name, 
    #            p.description as program_description,
    #            r.type as program_type,
    #            r.agency_deductible as agency_deductible,
    #            r.description as relationship_description
    #     ORDER BY p.name
    #     """
    
    # @staticmethod
    # def get_price_tier_by_car_price() -> str:
    #     """Query to find the appropriate price tier for a car"""
    #     return """
    #     MATCH (p:Program {id: $program_id})-[:HAS_TIER]->(t:PriceTier)
    #     WHERE $car_price >= t.min_price AND $car_price <= t.max_price
    #     RETURN t.id as tier_id,
    #            t.min_price as min_price,
    #            t.max_price as max_price,
    #            t.insurance_rate as insurance_rate,
    #            t.fixed_fee as fixed_fee,
    #            t.description as description,
    #            t.personal_accidents as personal_accidents,
    #            t.civil_liability as civil_liability,
    #            t.road_dangers_km as road_dangers_km
    #     LIMIT 1
    #     """
    
    # @staticmethod
    # def get_all_tiers_for_program() -> str:
    #     """Query to get all price tiers for a program"""
    #     return """
    #     MATCH (p:Program {id: $program_id})-[:HAS_TIER]->(t:PriceTier)
    #     RETURN t.id as tier_id,
    #            t.min_price as min_price,
    #            t.max_price as max_price,
    #            t.insurance_rate as insurance_rate,
    #            t.fixed_fee as fixed_fee,
    #            t.description as description,
    #            t.personal_accidents as personal_accidents,
    #            t.civil_liability as civil_liability,
    #            t.road_dangers_km as road_dangers_km
    #     ORDER BY t.min_price
    #     """
    
    # @staticmethod
    # def get_complete_program_info() -> str:
    #     """Query to get complete information about a program"""
    #     return """
    #     MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program {id: $program_id})
    #     OPTIONAL MATCH (p)-[:HAS_TIER]->(t:PriceTier)
    #     RETURN main.id as main_program_id,
    #            main.name as main_program_name,
    #            main.type as main_program_type,
    #            main.description as main_program_description,
    #            p.id as program_id,
    #            p.name as program_name,
    #            p.description as program_description,
    #            r.type as program_relationship_type,
    #            r.agency_deductible as agency_deductible,
    #            r.description as program_type_description,
    #            collect(DISTINCT {
    #                tier_id: t.id,
    #                min_price: t.min_price,
    #                max_price: t.max_price,
    #                insurance_rate: t.insurance_rate,
    #                fixed_fee: t.fixed_fee,
    #                description: t.description,
    #                personal_accidents: t.personal_accidents,
    #                civil_liability: t.civil_liability,
    #                road_dangers_km: t.road_dangers_km
    #            }) as tiers
    #     """
    
    # @staticmethod
    # def search_by_keywords() -> str:
    #     """Query to search across all nodes by keywords"""
    #     return """
    #     MATCH (n)
    #     WHERE n:MainProgram OR n:Program OR n:PriceTier
    #     WITH n, 
    #          CASE 
    #              WHEN n.name IS NOT NULL THEN n.name 
    #              ELSE '' 
    #          END + ' ' +
    #          CASE 
    #              WHEN n.description IS NOT NULL THEN n.description 
    #              ELSE '' 
    #          END as text
    #     WHERE toLower(text) CONTAINS toLower($keywords)
    #     RETURN labels(n)[0] as node_type,
    #            n.id as id,
    #            n.name as name,
    #            n.description as description,
    #            properties(n) as all_properties
    #     LIMIT 10
    #     """
    
    # @staticmethod
    # def compare_programs() -> str:
    #     """Query to compare all programs with their tiers"""
    #     return """
    #     MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program)
    #     OPTIONAL MATCH (p)-[:HAS_TIER]->(t:PriceTier)
    #     RETURN p.id as program_id,
    #            p.name as program_name,
    #            p.description as program_description,
    #            r.agency_deductible as agency_deductible,
    #            r.description as deductible_description,
    #            collect({
    #                tier_range: t.description,
    #                insurance_rate: t.insurance_rate,
    #                fixed_fee: t.fixed_fee,
    #                min_price: t.min_price,
    #                max_price: t.max_price
    #            }) as tiers
    #     ORDER BY p.name
    #     """
    
    # @staticmethod
    # def get_tier_statistics() -> str:
    #     """Query to get statistics about tiers"""
    #     return """
    #     MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
    #     RETURN p.name as program_name,
    #            count(t) as tier_count,
    #            min(t.insurance_rate) as min_rate,
    #            max(t.insurance_rate) as max_rate,
    #            avg(t.insurance_rate) as avg_rate,
    #            min(t.min_price) as lowest_price_covered,
    #            max(t.max_price) as highest_price_covered
    #     """
    
    # @staticmethod
    # def find_best_program_for_price() -> str:
    #     """Query to find the best (cheapest) program for a given car price"""
    #     return """
    #     MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
    #     WHERE $car_price >= t.min_price AND $car_price <= t.max_price
    #     WITH p, t, 
    #          ($car_price * t.insurance_rate + t.fixed_fee) as total_cost
    #     RETURN p.id as program_id,
    #            p.name as program_name,
    #            t.description as tier_description,
    #            t.insurance_rate as insurance_rate,
    #            t.fixed_fee as fixed_fee,
    #            total_cost,
    #            t.personal_accidents as personal_accidents,
    #            t.civil_liability as civil_liability,
    #            t.road_dangers_km as road_dangers_km
    #     ORDER BY total_cost ASC
    #     LIMIT 5
    #     """
    
    # @staticmethod
    # def get_coverage_comparison() -> str:
    #     """Query to compare coverage across all tiers"""
    #     return """
    #     MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
    #     RETURN p.name as program_name,
    #            t.description as price_range,
    #            t.personal_accidents as personal_accidents_coverage,
    #            t.civil_liability as civil_liability_coverage,
    #            t.road_dangers_km as road_assistance_km,
    #            t.insurance_rate as rate,
    #            t.fixed_fee as fixed_fee
    #     ORDER BY t.min_price
    #     """
    
    # @staticmethod
    # def validate_tier_coverage() -> str:
    #     """Query to check if all price ranges are covered without gaps"""
    #     return """
    #     MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
    #     WITH p, t
    #     ORDER BY t.min_price
    #     WITH p, collect(t) as tiers
    #     UNWIND range(0, size(tiers)-2) as i
    #     WITH p, 
    #          tiers[i] as current_tier, 
    #          tiers[i+1] as next_tier,
    #          (tiers[i].max_price + 1) as expected_next_min
    #     WHERE next_tier.min_price <> expected_next_min
    #     RETURN p.name as program_name,
    #            current_tier.description as current_range,
    #            next_tier.description as next_range,
    #            'Gap found' as issue,
    #            current_tier.max_price as gap_start,
    #            next_tier.min_price as gap_end
    #     """
    
    # @staticmethod
    # def get_program_by_deductible_type() -> str:
    #     """Query to find programs by deductible type"""
    #     return """
    #     MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program)
    #     WHERE ($with_agency = true AND r.agency_deductible > 0) OR
    #           ($with_agency = false AND r.agency_deductible = 0)
    #     RETURN p.id as program_id,
    #            p.name as program_name,
    #            r.agency_deductible as agency_deductible,
    #            r.description as deductible_description
    #     """
    
    # @staticmethod
    # def get_graph_statistics() -> str:
    #     """Query to get overall graph statistics"""
    #     return """
    #     MATCH (n)
    #     WHERE n:MainProgram OR n:Program OR n:PriceTier
    #     WITH labels(n)[0] as node_type, count(n) as count
    #     RETURN node_type, count
    #     UNION
    #     MATCH ()-[r]->()
    #     RETURN type(r) as node_type, count(r) as count
    #     """


    def count_tiers(self):
        query = """
        MATCH (t:PriceTier)
        RETURN count(t) as total_tiers
        """
        result = graph.query(query)
        total_tiers = result[0]['total_tiers']
        print(f"Total number of tiers: {total_tiers}")
        return total_tiers
    


    def debug_tiers(self):
        """Debug tier information"""
        
        # Check all tiers with their IDs
        query1 = """
        MATCH (t:PriceTier)
        RETURN t.id as tier_id, t.description as description, t.min_price as min_price
        ORDER BY t.id
        """
        result1 = graph.query(query1)
        
        print(f"\n{'='*60}")
        print("ALL PRICE TIERS:")
        print(f"{'='*60}")
        for i, row in enumerate(result1, 1):
            print(f"{i}. ID: {row['tier_id']}")
            print(f"   Description: {row['description']}")
            print(f"   Min Price: {row['min_price']}")
            print()
        
        # Check tiers connected to each program
        query2 = """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        RETURN p.name as program_name, p.id as program_id, 
            collect(t.id) as tier_ids, count(t) as tier_count
        ORDER BY p.name
        """
        result2 = graph.query(query2)
        
        print(f"{'='*60}")
        print("TIERS PER PROGRAM:")
        print(f"{'='*60}")
        for row in result2:
            print(f"\n{row['program_name']} ({row['program_id']}):")
            print(f"  Tier count: {row['tier_count']}")
            print(f"  Tier IDs: {row['tier_ids']}")
        
        # Check for duplicate IDs
        query3 = """
        MATCH (t:PriceTier)
        WITH t.id as tier_id, count(*) as count
        WHERE count > 1
        RETURN tier_id, count
        """
        result3 = graph.query(query3)
        
        print(f"\n{'='*60}")
        if result3:
            print("⚠️  DUPLICATE TIER IDs FOUND:")
            print(f"{'='*60}")
            for row in result3:
                print(f"  {row['tier_id']}: {row['count']} duplicates")
        else:
            print("✓ No duplicate tier IDs found")
        print(f"{'='*60}\n")

    def create_additional_coverage(self):
        """
        This method can be kept for backward compatibility or additional coverage nodes
        if needed, but the main coverage is now part of the tiers themselves
        """
        query = """
        // ---------- Coverage for cars up to 1M ----------
        MERGE (c1:AdditionalCoverage {id: 'up_to_1m'})
        SET c1.price_range = 'حتى مليون جنيه تقريباً',
            c1.towing = 50000,
            c1.repair = 50000,
            c1.distance_km = 300,
            c1.description = '50 , 50, 300'

        WITH c1
        MATCH (t1:PriceTier)
        WHERE t1.id IN [
            'first_tier_0_600k',
            'first_tier_600k_1m',
            'second_tier_0_600k',
            'second_tier_600k_1m'
        ]
        MERGE (t1)-[:HAS_ADDITIONAL_COVERAGE]->(c1)

        // ---------- Coverage for cars above 1M ----------
        WITH c1
        MERGE (c2:AdditionalCoverage {id: 'above_1m'})
        SET c2.price_range = 'فوق المليون جنيه',
            c2.towing = 100000,
            c2.repair = 100000,
            c2.distance_km = 300,
            c2.description = '100 , 100, 300'

        WITH c1, c2
        MATCH (t2:PriceTier)
        WHERE t2.id IN [
            'first_tier_1m_2500k',
            'first_tier_2500k_4m',
            'first_tier_4m_8m',
            'second_tier_1m_2500k',
            'second_tier_2500k_4m'
        ]
        MERGE (t2)-[:HAS_ADDITIONAL_COVERAGE]->(c2)

        RETURN c1, c2
        """
        graph.query(query)


    # def create_electric_car_insurance(self):
    #     """Create electric car insurance program"""
    #     query = """
    #     MERGE (p:Program {id: 'electric_cars'})
    #     SET p.name = 'تأمين السيارات الكهربائية',
    #         p.description = 'برنامج تأمين خاص للسيارات الكهربائية',
    #         p.max_price = 6000000,
    #         p.insurance_rate = 0.018
        
    #     // Create deductibles
    #     MERGE (d1:Deductible {type: 'general'})
    #     SET d1.percentage = 0.10,
    #         d1.description = 'تحمل إجبارى عام 10% من قيمة كل مطالبة'
        
    #     MERGE (d2:Deductible {type: 'airbag'})
    #     SET d2.percentage = 0.25,
    #         d2.description = 'تحمل على الإيرباج 25%'
        
    #     MERGE (d3:Deductible {type: 'panorama'})
    #     SET d3.percentage = 0.25,
    #         d3.description = 'تحمل على البانوراما 25%'
        
    #     MERGE (d4:Deductible {type: 'battery'})
    #     SET d4.percentage = 0.25,
    #         d4.description = 'تحمل على البطارية 25%'
        
    #     // Connect deductibles to program
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d1)
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d2)
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d3)
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d4)
        
    #     // ROX special note
    #     MERGE (n:SpecialNote {id: 'rox_total_loss'})
    #     SET n.brand = 'ROX',
    #         n.description = 'في حالة الهلاك الكلى العميل يتحمل 10% من قيمة السيارة كاملة'
        
    #     MERGE (p)-[:HAS_SPECIAL_NOTE]->(n)
        
    #     RETURN p
    #     """
    #     graph.query(query)

    # def create_hybrid_car_insurance(self):
    #     """Create hybrid car insurance program"""
    #     query = """
    #     MERGE (p:Program {id: 'hybrid_cars'})
    #     SET p.name = 'تأمين السيارات الهايبرد',
    #         p.description = 'برنامج تأمين للسيارات الهايبرد',
    #         p.max_price = 6000000,
    #         p.insurance_rate = 0.018
        
    #     // Create deductibles similar to electric
    #     MERGE (d1:Deductible {type: 'general_hybrid'})
    #     SET d1.percentage = 0.10,
    #         d1.description = 'تحمل إجبارى عام 10% من قيمة كل مطالبة'
        
    #     MERGE (d2:Deductible {type: 'airbag_hybrid'})
    #     SET d2.percentage = 0.25,
    #         d2.description = 'تحمل على الإيرباج 25%'
        
    #     MERGE (d3:Deductible {type: 'panorama_hybrid'})
    #     SET d3.percentage = 0.25,
    #         d3.description = 'تحمل على البانوراما 25%'
        
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d1)
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d2)
    #     MERGE (p)-[:HAS_DEDUCTIBLE]->(d3)
        
    #     RETURN p
    #     """
    #     graph.query(query)

    # def create_brand_offers(self):
    #     """Create special brand offers"""
        
    #     # Chinese cars general rule
    #     query_chinese = """
    #     MERGE (o:BrandOffer {id: 'chinese_cars'})
    #     SET o.name = 'السيارات الصينية بشكل عام',
    #         o.rate_increase = 0.10,
    #         o.description = '+10% على نسبة التأمين العادية'
        
    #     // Excluded brands
    #     WITH o
    #     UNWIND ['MG', 'Chery', 'Baic', 'Geely', 'Haval', 'Changan', 'Soueast', 'Depal', 'Dongfeng', 'Kaiyi'] AS brand_name
    #     MERGE (b:Brand {name: brand_name})
    #     MERGE (o)-[:EXCLUDES_BRAND]->(b)
        
    #     RETURN o
    #     """
    #     graph.query(query_chinese)
        
    #     # Jetour and GAC
    #     query_jetour_gac = """
    #     MERGE (o:BrandOffer {id: 'jetour_gac'})
    #     SET o.name = 'Jetour و GAC'
        
    #     // Create three options
    #     MERGE (opt1:InsuranceOption {id: 'jetour_gac_opt1'})
    #     SET opt1.rate = 0.019,
    #         opt1.agency_fee = 0.10,
    #         opt1.fixed_fee = 300,
    #         opt1.description = 'نسبة 1.90% + تحمل توكيل 10% + 300 جنيه ثابت'
        
    #     MERGE (opt2:InsuranceOption {id: 'jetour_gac_opt2'})
    #     SET opt2.rate = 0.020,
    #         opt2.agency_fee = 0,
    #         opt2.fixed_fee = 300,
    #         opt2.description = 'نسبة 2.00% + بدون توكيل (السنة الأولى) + 300 جنيه ثابت'
        
    #     MERGE (opt3:InsuranceOption {id: 'jetour_gac_opt3'})
    #     SET opt3.rate = 0.0215,
    #         opt3.agency_fee = 0,
    #         opt3.fixed_fee = 300,
    #         opt3.years = 5,
    #         opt3.description = 'نسبة 2.15% + بدون توكيل 5 سنوات + 300 جنيه ثابت'
        
    #     MERGE (o)-[:HAS_OPTION]->(opt1)
    #     MERGE (o)-[:HAS_OPTION]->(opt2)
    #     MERGE (o)-[:HAS_OPTION]->(opt3)
        
    #     // Link brands
    #     MERGE (b1:Brand {name: 'Jetour'})
    #     MERGE (b2:Brand {name: 'GAC'})
    #     MERGE (o)-[:APPLIES_TO_BRAND]->(b1)
    #     MERGE (o)-[:APPLIES_TO_BRAND]->(b2)
        
    #     RETURN o
    #     """
    #     graph.query(query_jetour_gac)
        
    #     # Porsche and Range Rover
    #     query_luxury = """
    #     MERGE (o:BrandOffer {id: 'porsche_range_rover'})
    #     SET o.name = 'بورش ورنج روفر',
    #         o.max_price = 9000000,
    #         o.max_years = 5
        
    #     MERGE (opt1:InsuranceOption {id: 'luxury_opt1'})
    #     SET opt1.rate = 0.015,
    #         opt1.agency_fee = 0,
    #         opt1.deductible = 0.10,
    #         opt1.description = 'نسبة 1.50% + بدون توكيل + تحمل إجبارى 10%'
        
    #     MERGE (opt2:InsuranceOption {id: 'luxury_opt2'})
    #     SET opt2.rate = 0.0175,
    #         opt2.agency_fee = 0,
    #         opt2.deductible = 0,
    #         opt2.description = 'نسبة 1.75% + بدون توكيل + بدون أى تحمل إجبارى'
        
    #     MERGE (o)-[:HAS_OPTION]->(opt1)
    #     MERGE (o)-[:HAS_OPTION]->(opt2)
        
    #     MERGE (b1:Brand {name: 'Porsche'})
    #     MERGE (b2:Brand {name: 'Range Rover'})
    #     MERGE (o)-[:APPLIES_TO_BRAND]->(b1)
    #     MERGE (o)-[:APPLIES_TO_BRAND]->(b2)
        
    #     RETURN o
    #     """
    #     graph.query(query_luxury)
        
    #     # Peugeot 408
    #     query_peugeot = """
    #     MERGE (o:BrandOffer {id: 'peugeot_408'})
    #     SET o.name = 'بيجو 408',
    #         o.description = 'نفس نسب البرامج العادية لكن: تحمل إجبارى 10% من قيمة كل مطالبة (بدلاً من المبلغ الثابت 300/500 جنيه)'
        
    #     MERGE (b:Brand {name: 'Peugeot'})
    #     MERGE (m:CarModel {name: '408'})
    #     MERGE (o)-[:APPLIES_TO_BRAND]->(b)
    #     MERGE (o)-[:APPLIES_TO_MODEL]->(m)
        
    #     RETURN o
    #     """
    #     graph.query(query_peugeot)