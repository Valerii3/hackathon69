from browser_use import Agent, Browser, ChatOpenAI, BrowserProfile, BrowserSession
import asyncio
import sys
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from pydantic import BaseModel, ValidationError
import logging

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.backend.agents.linkedin_agent import make_linkedin_agent
from src.backend.agents.culture_research_agent import make_culture_research_agent
from src.backend.agents.phone_screen_agent import make_phone_screen_agent
from src.backend.agents.auto_apply_agent import make_auto_apply_agent

logger = logging.getLogger(__name__)

class JobSearchResult(BaseModel):
    company_name: str
    linkedin_result: Optional[Dict[str, Any]] = None
    culture_research_result: Optional[Dict[str, Any]] = None
    phone_screen_result: Optional[Dict[str, Any]] = None
    auto_apply_result: Optional[Dict[str, Any]] = None
    execution_time: float
    errors: List[str] = []

class JobSearchOrchestrator:
    """
    Orchestrator class that manages all 4 job search agents and runs them in parallel
    across different browser sessions.
    """
    
    def __init__(self):
        self.sessions: Dict[str, BrowserSession] = {}
        self.results: Dict[str, JobSearchResult] = {}
    
    def _create_browser_session(self, agent_name: str) -> BrowserSession:
        """Create a new browser session for a specific agent."""
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)
        self.sessions[agent_name] = session
        logger.info(f"Created browser session for {agent_name}")
        return session
    
    async def _run_linkedin_agent(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Run LinkedIn agent for company research and connections."""
        try:
            logger.info(f"🔗 Starting LinkedIn agent for {company_name}")
            session = self._create_browser_session("linkedin")
            agent = make_linkedin_agent(company_name, session=session)
            
            history = await agent.run()
            result_json = history.final_result()
            
            if result_json:
                return {"status": "completed", "data": result_json}
            else:
                return {"status": "failed", "error": "No result returned"}
                
        except Exception as e:
            logger.error(f"LinkedIn agent error for {company_name}: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    async def _run_culture_research_agent(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Run culture research agent to analyze company values and culture."""
        try:
            logger.info(f"🏢 Starting culture research agent for {company_name}")
            session = self._create_browser_session("culture_research")
            agent = make_culture_research_agent(company_name, session=session)
            
            history = await agent.run()
            result_json = history.final_result()
            
            if result_json:
                return {"status": "completed", "data": result_json}
            else:
                return {"status": "failed", "error": "No result returned"}
                
        except Exception as e:
            logger.error(f"Culture research agent error for {company_name}: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    async def _run_phone_screen_agent(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Run phone screen agent to research interview experiences on Reddit."""
        try:
            logger.info(f"📞 Starting phone screen agent for {company_name}")
            session = self._create_browser_session("phone_screen")
            agent = make_phone_screen_agent(company_name, session=session)
            
            history = await agent.run()
            result_json = history.final_result()
            
            if result_json:
                return {"status": "completed", "data": result_json}
            else:
                return {"status": "failed", "error": "No result returned"}
                
        except Exception as e:
            logger.error(f"Phone screen agent error for {company_name}: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    async def _run_auto_apply_agent(self, company_name: str) -> Optional[Dict[str, Any]]:
        """Run auto-apply agent to automatically apply for positions."""
        try:
            logger.info(f"🚀 Starting auto-apply agent for {company_name}")
            session = self._create_browser_session("auto_apply")
            agent = make_auto_apply_agent(session=session)
            
            history = await agent.run()
            result_json = history.final_result()
            
            if result_json:
                return {"status": "completed", "data": result_json}
            else:
                return {"status": "failed", "error": "No result returned"}
                
        except Exception as e:
            logger.error(f"Auto-apply agent error for {company_name}: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    async def run_company_analysis(self, company_name: str) -> JobSearchResult:
        """
        Run all 4 agents in parallel for a single company.
        
        Args:
            company_name: Name of the company to analyze
            
        Returns:
            JobSearchResult with all agent results
        """
        start_time = datetime.now()
        errors = []
        
        logger.info(f"🎯 Starting comprehensive analysis for {company_name}")
        print(f"\n{'='*80}")
        print(f"🚀 STARTING COMPREHENSIVE JOB SEARCH FOR: {company_name.upper()}")
        print(f"{'='*80}")
        
        # Run all agents in parallel
        tasks = [
            self._run_linkedin_agent(company_name),
            self._run_culture_research_agent(company_name),
            self._run_phone_screen_agent(company_name),
            self._run_auto_apply_agent(company_name)
        ]
        
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            linkedin_result = results[0] if not isinstance(results[0], Exception) else None
            culture_result = results[1] if not isinstance(results[1], Exception) else None
            phone_screen_result = results[2] if not isinstance(results[2], Exception) else None
            auto_apply_result = results[3] if not isinstance(results[3], Exception) else None
            
            # Collect errors
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    agent_names = ["LinkedIn", "Culture Research", "Phone Screen", "Auto-Apply"]
                    errors.append(f"{agent_names[i]} agent failed: {str(result)}")
            
        except Exception as e:
            logger.error(f"Error running parallel tasks for {company_name}: {str(e)}")
            errors.append(f"Parallel execution failed: {str(e)}")
            linkedin_result = culture_result = phone_screen_result = auto_apply_result = None
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        result = JobSearchResult(
            company_name=company_name,
            linkedin_result=linkedin_result,
            culture_research_result=culture_result,
            phone_screen_result=phone_screen_result,
            auto_apply_result=auto_apply_result,
            execution_time=execution_time,
            errors=errors
        )
        
        self.results[company_name] = result
        
        # Print summary
        self._print_company_summary(result)
        
        return result
    
    async def run_multiple_companies(self, company_names: List[str]) -> Dict[str, JobSearchResult]:
        """
        Run analysis for multiple companies sequentially.
        
        Args:
            company_names: List of company names to analyze
            
        Returns:
            Dictionary mapping company names to their results
        """
        all_results = {}
        
        print(f"\n🎯 STARTING JOB SEARCH FOR {len(company_names)} COMPANIES")
        print(f"Companies: {', '.join(company_names)}")
        print(f"{'='*80}")
        
        for i, company_name in enumerate(company_names, 1):
            print(f"\n📍 Processing company {i}/{len(company_names)}: {company_name}")
            
            try:
                result = await self.run_company_analysis(company_name)
                all_results[company_name] = result
                
                # Small delay between companies to avoid overwhelming the system
                if i < len(company_names):
                    await asyncio.sleep(2)
                    
            except Exception as e:
                logger.error(f"Failed to process company {company_name}: {str(e)}")
                all_results[company_name] = JobSearchResult(
                    company_name=company_name,
                    execution_time=0,
                    errors=[f"Company processing failed: {str(e)}"]
                )
        
        # Print final summary
        self._print_final_summary(all_results)
        
        return all_results
    
    def _print_company_summary(self, result: JobSearchResult):
        """Print a summary of results for a single company."""
        print(f"\n✅ ANALYSIS COMPLETED FOR: {result.company_name.upper()}")
        print(f"⏱️  Execution Time: {result.execution_time:.2f} seconds")
        print(f"🔗 LinkedIn: {'✅' if result.linkedin_result and result.linkedin_result.get('status') == 'completed' else '❌'}")
        print(f"🏢 Culture Research: {'✅' if result.culture_research_result and result.culture_research_result.get('status') == 'completed' else '❌'}")
        print(f"📞 Phone Screen: {'✅' if result.phone_screen_result and result.phone_screen_result.get('status') == 'completed' else '❌'}")
        print(f"🚀 Auto-Apply: {'✅' if result.auto_apply_result and result.auto_apply_result.get('status') == 'completed' else '❌'}")
        
        if result.errors:
            print(f"⚠️  Errors: {len(result.errors)}")
            for error in result.errors:
                print(f"   - {error}")
        
        print(f"{'='*80}")
    
    def _print_final_summary(self, all_results: Dict[str, JobSearchResult]):
        """Print a final summary of all companies analyzed."""
        print(f"\n🎉 FINAL SUMMARY - ALL COMPANIES COMPLETED")
        print(f"{'='*80}")
        
        total_time = sum(result.execution_time for result in all_results.values())
        successful_companies = sum(1 for result in all_results.values() if not result.errors)
        
        print(f"📊 Total Companies: {len(all_results)}")
        print(f"✅ Successful: {successful_companies}")
        print(f"❌ Failed: {len(all_results) - successful_companies}")
        print(f"⏱️  Total Time: {total_time:.2f} seconds")
        print(f"⏱️  Average Time per Company: {total_time/len(all_results):.2f} seconds")
        
        print(f"\n📋 DETAILED RESULTS:")
        for company_name, result in all_results.items():
            status = "✅ SUCCESS" if not result.errors else "❌ FAILED"
            print(f"   {company_name}: {status} ({result.execution_time:.2f}s)")
    
    async def cleanup(self):
        """Clean up all browser sessions."""
        logger.info("🧹 Cleaning up browser sessions...")
        for agent_name, session in self.sessions.items():
            try:
                await session.close()
                logger.info(f"Closed session for {agent_name}")
            except Exception as e:
                logger.error(f"Error closing session for {agent_name}: {str(e)}")
        
        self.sessions.clear()
        logger.info("✅ All browser sessions cleaned up")

# Example usage
async def main():
    """Example usage of the JobSearchOrchestrator."""
    orchestrator = JobSearchOrchestrator()
    
    try:
        # Example: Analyze a single company
        company_name = "Google"
        result = await orchestrator.run_company_analysis(company_name)
        
        # Example: Analyze multiple companies
        # companies = ["Google", "Microsoft", "Apple"]
        # results = await orchestrator.run_multiple_companies(companies)
        
    except Exception as e:
        logger.error(f"Error in main: {str(e)}")
    finally:
        await orchestrator.cleanup()

if __name__ == "__main__":
    asyncio.run(main())


