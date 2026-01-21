#!/usr/bin/env python3
"""
Setup script for initializing the insurance knowledge graph
This script is run automatically during Docker container startup
"""

import sys
import time
from pathlib import Path

# Add Src directory to path if needed
src_path = Path(__file__).parent / "Src"
if src_path.exists():
    sys.path.insert(0, str(src_path))

from stores.graphdb.insurance import Insurance


def wait_for_neo4j(max_retries=30, delay=2):
    """Wait for Neo4j to be fully ready"""
    from stores.graphdb.neo4j_provider import Neo4jProvider
    
    print(" Waiting for Neo4j to be ready...")
    for attempt in range(max_retries):
        try:
            provider = Neo4jProvider()
            provider.close()
            print("Neo4j is ready!")
            return True
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"   Attempt {attempt + 1}/{max_retries}: {e}")
                time.sleep(delay)
            else:
                print(f" Failed to connect to Neo4j after {max_retries} attempts")
                return False
    return False


def setup_insurance_graph():
    """Initialize the insurance knowledge graph"""

    
    try:
        # Wait for Neo4j to be ready
        if not wait_for_neo4j():
            sys.exit(1)
        
        # Initialize insurance graph
        insurance = Insurance()
        
        print("\n Setting up insurance data...")
        
        # Step 1: Clean existing data
        print("\n  Deleting existing data...")
        insurance.delete_all_insurance_data()
        print("   Existing data cleared")
        
        # Step 2: Create main comprehensive insurance
        print("\n  Creating main comprehensive insurance...")
        insurance.create_main_comprehensive_insurance()
        print("    Main program created")
        
        # Step 3: Create first program (with agency)
        print("\n  Creating first program (with agency deductible)...")
        insurance.create_first_program_with_agency()
        print("    First program created")
        
        # Step 4: Create second program (without agency)
        print("\n  Creating second program (without agency deductible)...")
        insurance.create_second_program_without_agency()
        print("    Second program created")
        
        # Step 5: Verify setup
        print("\n  Verifying setup...")
        tier_count = insurance.count_tiers()
        print(f"   Total tiers created: {tier_count}")
        
        if "--debug" in sys.argv:
            print("\n Debug information:")
            insurance.debug_tiers()
        
   
        print("Knowledge graph setup complete!")

        
        return True
        
    except Exception as e:
        print(f"\n Error during setup: {e}")
        import traceback
        traceback.print_exc()
        return False


def verify_setup():
    """Verify that the graph was set up correctly"""
    try:
        from stores.graphdb.graph_queries import InsuranceQueries
        from stores.graphdb.neo4j_provider import Neo4jProvider
        
        provider = Neo4jProvider()
        
        # Check if we can query programs - use provider.execute_query instead
        query = InsuranceQueries.get_all_main_programs()
        result =  provider.execute_query(query)
        
        if len(result) > 0:
            print(f"✅ Verification successful: Found {len(result)} main program(s)")
            return True
        else:
            print("⚠️  Warning: No programs found in graph")
            return False
                
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False
    finally:
        if 'provider' in locals():
            provider.close()



            
if __name__ == "__main__":
    print("\n" + " Starting graph initialization..." + "\n")
    
    # Run setup
    success = setup_insurance_graph()
    
    if success:
        # Verify setup
        print("\n Verifying installation...")
        verify_setup()
        sys.exit(0)
    else:
        print("\n Setup failed!")
        sys.exit(1)