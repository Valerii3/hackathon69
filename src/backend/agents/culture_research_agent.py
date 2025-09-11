from browser_use import Agent, Browser, ChatOpenAI, BrowserProfile, BrowserSession
import asyncio  
import sys
import os
from pydantic import BaseModel
from typing import List, Optional, Literal

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.backend.prompts.culture_research_prompt import CULTURE_RESEARCH_PROMPT, CULTURE_RESEARCH_LOGIN_PROMPT

class CultureResearchResult(BaseModel):
    company_name: str
    core_values: List[str]
    mission_statement: Optional[str] = None
    candidate_qualities: List[str]
    recent_news: List[str]
    company_culture: str
    employee_benefits: List[str]
    leadership_insights: Optional[str] = None
    research_summary: str
    website_url: str

# --- Agent factory (optionally reuse a session across runs) ---
def make_culture_research_agent(
    company_name: str,
    session: Optional[BrowserSession] = None,
) -> Agent:
    """
    Create a culture research agent for a specific company.
    Optionally reuse a BrowserSession for multiple runs.
    """
    if session is None:
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)

    agent = Agent(
        task=CULTURE_RESEARCH_PROMPT.format(company_name=company_name),
        llm=ChatOpenAI(model="gpt-4.1-mini"),
        browser_session=session,
        output_model_schema=CultureResearchResult,
    )
    return agent

# --- Single-company research runner ---
async def research_company_culture(
    company_name: str,
    session: Optional[BrowserSession] = None,
) -> CultureResearchResult:
    """
    Research a company's culture and return comprehensive insights.
    """
    print(f"🔍 Starting culture research for {company_name}...")
    print(f"🔎 Will search for {company_name}'s official website")

    agent = make_culture_research_agent(company_name, session=session)

    history = await agent.run()
    result_json = history.final_result()

    if not result_json:
        raise RuntimeError("No result returned from agent.")

    try:
        result: CultureResearchResult = CultureResearchResult.model_validate_json(result_json)
    except ValidationError as ve:
        print("❌ Validation error when parsing agent result into CultureResearchResult.")
        print("Raw result JSON:")
        print(result_json)
        raise ve

    print(f"\n✅ Culture research completed for {company_name}!")
    print("=" * 80)
    print(f"COMPANY: {result.company_name}")
    print(f"WEBSITE: {result.website_url}")
    print("=" * 80)

    print(f"\n🎯 CORE VALUES:")
    for value in (result.core_values or []):
        print(f"  • {value}")

    if result.mission_statement:
        print(f"\n🚀 MISSION STATEMENT:")
        print(f"  {result.mission_statement}")

    print(f"\n👥 WHAT THEY LOOK FOR IN CANDIDATES:")
    for quality in (result.candidate_qualities or []):
        print(f"  • {quality}")

    print(f"\n🏢 COMPANY CULTURE:")
    print(f"  {result.company_culture}")

    if result.employee_benefits:
        print(f"\n💼 EMPLOYEE BENEFITS:")
        for benefit in result.employee_benefits:
            print(f"  • {benefit}")

    if result.recent_news:
        print(f"\n📰 RECENT NEWS:")
        for news in result.recent_news:
            print(f"  • {news}")

    if result.leadership_insights:
        print(f"\n👑 LEADERSHIP INSIGHTS:")
        print(f"  {result.leadership_insights}")

    print(f"\n📋 RESEARCH SUMMARY:")
    print(f"  {result.research_summary}")
    print("=" * 80)

    return result


# --- Multi-company helper (reuses one BrowserSession) ---
async def research_multiple_companies(companies: List[str]) -> List[CultureResearchResult]:
    """
    Research culture for multiple companies, reusing a single browser session for efficiency.
    """
    results: List[CultureResearchResult] = []

    profile = BrowserProfile(keep_alive=True, headless=False)
    session = BrowserSession(browser_profile=profile)

    for company_name in companies:
        try:
            result = await research_company_culture(company_name, session=session)
            results.append(result)
        except Exception as e:
            print(f"❌ Error researching {company_name}: {str(e)}")
            continue

    return results

# --- Example entrypoint ---
async def main():
    """
    Example usage of the culture research agent.
    """
    companies = [
        "Aquatic Capital Management",
       # "OpenAI",
       # "Stripe",
    ]

    print("🚀 Starting Culture Research Agent")
    print("=" * 80)

    results = await research_multiple_companies(companies)

    print(f"\n🎉 Research completed for {len(results)} companies!")

    print("\n📊 SUMMARY OF ALL COMPANIES:")
    print("=" * 80)
    for r in results:
        core_values_preview = ", ".join((r.core_values or [])[:3]) + ("..." if len(r.core_values) > 3 else "")
        culture_preview = (r.company_culture or "")
        if len(culture_preview) > 100:
            culture_preview = culture_preview[:100] + "..."
        print(f"\n🏢 {r.company_name.upper()}")
        print(f"   Core Values: {core_values_preview}")
        print(f"   Culture: {culture_preview}")
        print("================================================")

if __name__ == "__main__":
    asyncio.run(main())