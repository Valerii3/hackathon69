#!/usr/bin/env python3
"""
Example usage of the JobSearchOrchestrator.
This demonstrates how to use the orchestrator to run all 4 agents in parallel.
"""

import asyncio
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from src.backend.agents.job_search_orchestrator import JobSearchOrchestrator

async def example_single_company():
    """Example: Analyze a single company with all 4 agents."""
    print("🎯 Example: Single Company Analysis")
    print("=" * 50)
    
    orchestrator = JobSearchOrchestrator()
    
    try:
        # Analyze Google with all 4 agents running in parallel
        company_name = "Google"
        result = await orchestrator.run_company_analysis(company_name)
        
        print(f"\n📊 Results Summary:")
        print(f"Company: {result.company_name}")
        print(f"Execution Time: {result.execution_time:.2f} seconds")
        print(f"LinkedIn Agent: {'✅ Success' if result.linkedin_result and result.linkedin_result.get('status') == 'completed' else '❌ Failed'}")
        print(f"Culture Research: {'✅ Success' if result.culture_research_result and result.culture_research_result.get('status') == 'completed' else '❌ Failed'}")
        print(f"Phone Screen: {'✅ Success' if result.phone_screen_result and result.phone_screen_result.get('status') == 'completed' else '❌ Failed'}")
        print(f"Auto-Apply: {'✅ Success' if result.auto_apply_result and result.auto_apply_result.get('status') == 'completed' else '❌ Failed'}")
        
        if result.errors:
            print(f"\n⚠️ Errors encountered:")
            for error in result.errors:
                print(f"  - {error}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    finally:
        await orchestrator.cleanup()

async def example_multiple_companies():
    """Example: Analyze multiple companies sequentially."""
    print("🎯 Example: Multiple Companies Analysis")
    print("=" * 50)
    
    orchestrator = JobSearchOrchestrator()
    
    try:
        # Analyze multiple companies
        companies = ["Google", "Microsoft", "Apple"]
        results = await orchestrator.run_multiple_companies(companies)
        
        print(f"\n📊 Final Results Summary:")
        for company_name, result in results.items():
            success_count = sum([
                1 if result.linkedin_result and result.linkedin_result.get('status') == 'completed' else 0,
                1 if result.culture_research_result and result.culture_research_result.get('status') == 'completed' else 0,
                1 if result.phone_screen_result and result.phone_screen_result.get('status') == 'completed' else 0,
                1 if result.auto_apply_result and result.auto_apply_result.get('status') == 'completed' else 0
            ])
            
            print(f"{company_name}: {success_count}/4 agents successful ({result.execution_time:.2f}s)")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    finally:
        await orchestrator.cleanup()

async def main():
    """Main function to run examples."""
    print("🚀 JobSearchOrchestrator Examples")
    print("=" * 60)
    
    choice = input("""
Choose an example to run:
1. Single company analysis (Google)
2. Multiple companies analysis (Google, Microsoft, Apple)
3. Both examples

Enter your choice (1, 2, or 3): """).strip()
    
    if choice == "1":
        await example_single_company()
    elif choice == "2":
        await example_multiple_companies()
    elif choice == "3":
        await example_single_company()
        print("\n" + "="*60 + "\n")
        await example_multiple_companies()
    else:
        print("Invalid choice. Running single company example...")
        await example_single_company()

if __name__ == "__main__":
    asyncio.run(main())


