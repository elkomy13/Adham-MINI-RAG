"""
Graph Query Definitions for Insurance Knowledge Graph

This file contains all Cypher queries used in the insurance system.
Separating queries from the provider allows for easier maintenance and testing.
"""

from typing import Dict, List


class InsuranceQueries:
    """Collection of Cypher queries for insurance operations"""


    @staticmethod
    async def get_all_main_programs() -> List[Dict]:
        """Query to get all main insurance programs with their complete hierarchy"""
        return """
        MATCH (main:MainProgram)
        OPTIONAL MATCH (main)-[r:HAS_PROGRAM]->(prog:Program)
        OPTIONAL MATCH (prog)-[:HAS_TIER]->(tier:PriceTier)
        WITH main, r, prog, tier
        ORDER BY tier.min_price
        WITH main, r, prog, 
            COLLECT({
                id: tier.id,
                min_price: tier.min_price,
                max_price: tier.max_price,
                insurance_rate: tier.insurance_rate,
                fixed_fee: tier.fixed_fee,
                description: tier.description,
                personal_accidents: tier.personal_accidents,
                civil_liability: tier.civil_liability,
                road_dangers_km: tier.road_dangers_km
            }) as tiers
        WITH main, 
            COLLECT({
                id: prog.id,
                name: prog.name,
                description: prog.description,
                relationship_type: r.type,
                agency_deductible: r.agency_deductible,
                relationship_description: r.description,
                tiers: tiers
            }) as programs
        RETURN {
            id: main.id,
            name: main.name,
            type: main.type,
            description: main.description,
            programs: programs
        } as main_program
        ORDER BY main.name
        """
    
    @staticmethod
    async def get_programs_by_main_id() -> str:
        """Query to get all programs under a main program"""
        return """
        MATCH (main:MainProgram {id: $main_id})-[r:HAS_PROGRAM]->(p:Program)
        RETURN p.id as program_id, 
               p.name as program_name, 
               p.description as program_description,
               r.type as program_type,
               r.agency_deductible as agency_deductible,
               r.description as relationship_description
        ORDER BY p.name
        """
    
    @staticmethod
    async def get_price_tier_by_car_price() -> str:
        """Query to find the appropriate price tier for a car"""
        return """
        MATCH (p:Program {id: $program_id})-[:HAS_TIER]->(t:PriceTier)
        WHERE $car_price >= t.min_price AND $car_price <= t.max_price
        RETURN t.id as tier_id,
               t.min_price as min_price,
               t.max_price as max_price,
               t.insurance_rate as insurance_rate,
               t.fixed_fee as fixed_fee,
               t.description as description,
               t.personal_accidents as personal_accidents,
               t.civil_liability as civil_liability,
               t.road_dangers_km as road_dangers_km
        LIMIT 1
        """
    
    @staticmethod
    async def get_all_tiers_for_program() -> str:
        """Query to get all price tiers for a program"""
        return """
        MATCH (p:Program {id: $program_id})-[:HAS_TIER]->(t:PriceTier)
        RETURN t.id as tier_id,
               t.min_price as min_price,
               t.max_price as max_price,
               t.insurance_rate as insurance_rate,
               t.fixed_fee as fixed_fee,
               t.description as description,
               t.personal_accidents as personal_accidents,
               t.civil_liability as civil_liability,
               t.road_dangers_km as road_dangers_km
        ORDER BY t.min_price
        """
    
    @staticmethod
    async def get_complete_program_info() -> str:
        """Query to get complete information about a program"""
        return """
        MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program {id: $program_id})
        OPTIONAL MATCH (p)-[:HAS_TIER]->(t:PriceTier)
        RETURN main.id as main_program_id,
               main.name as main_program_name,
               main.type as main_program_type,
               main.description as main_program_description,
               p.id as program_id,
               p.name as program_name,
               p.description as program_description,
               r.type as program_relationship_type,
               r.agency_deductible as agency_deductible,
               r.description as program_type_description,
               collect(DISTINCT {
                   tier_id: t.id,
                   min_price: t.min_price,
                   max_price: t.max_price,
                   insurance_rate: t.insurance_rate,
                   fixed_fee: t.fixed_fee,
                   description: t.description,
                   personal_accidents: t.personal_accidents,
                   civil_liability: t.civil_liability,
                   road_dangers_km: t.road_dangers_km
               }) as tiers
        """
    
    @staticmethod
    async def search_by_keywords() -> str:
        """Query to search across all nodes by keywords"""
        return """
        MATCH (n)
        WHERE n:MainProgram OR n:Program OR n:PriceTier
        WITH n, 
             CASE 
                 WHEN n.name IS NOT NULL THEN n.name 
                 ELSE '' 
             END + ' ' +
             CASE 
                 WHEN n.description IS NOT NULL THEN n.description 
                 ELSE '' 
             END as text
        WHERE toLower(text) CONTAINS toLower($keywords)
        RETURN labels(n)[0] as node_type,
               n.id as id,
               n.name as name,
               n.description as description,
               properties(n) as all_properties
        LIMIT 10
        """
    
    @staticmethod
    async def compare_programs() -> str:
        """Query to compare all programs with their tiers"""
        return """
        MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program)
        OPTIONAL MATCH (p)-[:HAS_TIER]->(t:PriceTier)
        RETURN p.id as program_id,
               p.name as program_name,
               p.description as program_description,
               r.agency_deductible as agency_deductible,
               r.description as deductible_description,
               collect({
                   tier_range: t.description,
                   insurance_rate: t.insurance_rate,
                   fixed_fee: t.fixed_fee,
                   min_price: t.min_price,
                   max_price: t.max_price
               }) as tiers
        ORDER BY p.name
        """
    
    @staticmethod
    async def get_tier_statistics() -> str:
        """Query to get statistics about tiers"""
        return """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        RETURN p.name as program_name,
               count(t) as tier_count,
               min(t.insurance_rate) as min_rate,
               max(t.insurance_rate) as max_rate,
               avg(t.insurance_rate) as avg_rate,
               min(t.min_price) as lowest_price_covered,
               max(t.max_price) as highest_price_covered
        """
    
    @staticmethod
    async def find_best_program_for_price() -> str:
        """Query to find the best (cheapest) program for a given car price"""
        return """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        WHERE $car_price >= t.min_price AND $car_price <= t.max_price
        WITH p, t, 
             ($car_price * t.insurance_rate + t.fixed_fee) as total_cost
        RETURN p.id as program_id,
               p.name as program_name,
               t.description as tier_description,
               t.insurance_rate as insurance_rate,
               t.fixed_fee as fixed_fee,
               total_cost,
               t.personal_accidents as personal_accidents,
               t.civil_liability as civil_liability,
               t.road_dangers_km as road_dangers_km
        ORDER BY total_cost ASC
        LIMIT 5
        """
    
    @staticmethod
    async def get_coverage_comparison() -> str:
        """Query to compare coverage across all tiers"""
        return """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        RETURN p.name as program_name,
               t.description as price_range,
               t.personal_accidents as personal_accidents_coverage,
               t.civil_liability as civil_liability_coverage,
               t.road_dangers_km as road_assistance_km,
               t.insurance_rate as rate,
               t.fixed_fee as fixed_fee
        ORDER BY t.min_price
        """
    
    @staticmethod
    async def validate_tier_coverage() -> str:
        """Query to check if all price ranges are covered without gaps"""
        return """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        WITH p, t
        ORDER BY t.min_price
        WITH p, collect(t) as tiers
        UNWIND range(0, size(tiers)-2) as i
        WITH p, 
             tiers[i] as current_tier, 
             tiers[i+1] as next_tier,
             (tiers[i].max_price + 1) as expected_next_min
        WHERE next_tier.min_price <> expected_next_min
        RETURN p.name as program_name,
               current_tier.description as current_range,
               next_tier.description as next_range,
               'Gap found' as issue,
               current_tier.max_price as gap_start,
               next_tier.min_price as gap_end
        """
    
    @staticmethod
    async def get_program_by_deductible_type() -> str:
        """Query to find programs by deductible type"""
        return """
        MATCH (main:MainProgram)-[r:HAS_PROGRAM]->(p:Program)
        WHERE ($with_agency = true AND r.agency_deductible > 0) OR
              ($with_agency = false AND r.agency_deductible = 0)
        RETURN p.id as program_id,
               p.name as program_name,
               r.agency_deductible as agency_deductible,
               r.description as deductible_description
        """
    
    @staticmethod
    async def get_graph_statistics() -> str:
        """Query to get overall graph statistics"""
        return """
        MATCH (n)
        WHERE n:MainProgram OR n:Program OR n:PriceTier
        WITH labels(n)[0] as node_type, count(n) as count
        RETURN node_type, count
        UNION
        MATCH ()-[r]->()
        RETURN type(r) as node_type, count(r) as count
        """


class AdvancedInsuranceQueries:
    """Advanced queries for complex insurance operations"""
    
    @staticmethod
    async def get_price_trend_analysis() -> str:
        """Analyze how insurance rates change across price tiers"""
        return """
        MATCH (p:Program)-[:HAS_TIER]->(t:PriceTier)
        WITH p, t
        ORDER BY t.min_price
        RETURN p.name as program,
               collect({
                   range: t.description,
                   rate: t.insurance_rate,
                   avg_price: (t.min_price + t.max_price) / 2.0,
                   cost_at_min: t.min_price * t.insurance_rate + t.fixed_fee,
                   cost_at_max: t.max_price * t.insurance_rate + t.fixed_fee
               }) as tier_analysis
        """
    
    @staticmethod
    async def find_break_even_point() -> str:
        """Find the car price where program costs are equal"""
        return """
        MATCH (p1:Program {id: 'first_program'})-[:HAS_TIER]->(t1:PriceTier)
        MATCH (p2:Program {id: 'second_program'})-[:HAS_TIER]->(t2:PriceTier)
        WHERE t1.min_price = t2.min_price 
          AND t1.max_price = t2.max_price
        WITH t1, t2,
             (t2.fixed_fee - t1.fixed_fee) / (t1.insurance_rate - t2.insurance_rate) as break_even
        WHERE break_even >= t1.min_price AND break_even <= t1.max_price
        RETURN t1.description as price_range,
               break_even as break_even_price,
               t1.insurance_rate as program1_rate,
               t2.insurance_rate as program2_rate,
               'Below this price, program 1 is cheaper' as note
        """
    
    @staticmethod
    async def get_customer_recommendation() -> str:
        """Get personalized program recommendation based on car price and preferences"""
        return """
        MATCH (p:Program)-[rel:HAS_PROGRAM]-(main:MainProgram)
        MATCH (p)-[:HAS_TIER]->(t:PriceTier)
        WHERE $car_price >= t.min_price AND $car_price <= t.max_price
        WITH p, t, rel,
             ($car_price * t.insurance_rate + t.fixed_fee) as total_cost,
             CASE 
                 WHEN rel.agency_deductible > 0 THEN 'with_agency'
                 ELSE 'without_agency'
             END as deductible_type
        RETURN p.id as program_id,
               p.name as program_name,
               total_cost,
               deductible_type,
               rel.agency_deductible as agency_deductible_percent,
               t.personal_accidents as coverage_personal,
               t.civil_liability as coverage_civil,
               CASE
                   WHEN total_cost = min(total_cost) OVER () THEN 'Most Economical'
                   WHEN rel.agency_deductible = 0 THEN 'No Agency Deductible'
                   ELSE 'Standard'
               END as recommendation_reason
        ORDER BY total_cost
        """