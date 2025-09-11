from browser_use import Agent, Browser, ChatOpenAI, BrowserProfile, BrowserSession
import asyncio  
import sys
import os
from pydantic import BaseModel, ValidationError
from typing import List, Optional

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.backend.prompts.phone_screen_prompt import PHONE_SCREEN_RESEARCH_PROMPT, PHONE_SCREEN_LOGIN_PROMPT

class PhoneScreenResult(BaseModel):
    reddit_post_url: str
    behavioral_questions: List[str]
    technical_questions: List[str]
    interview_process: str
    tips_and_advice: List[str]
    common_challenges: List[str]
    research_summary: str

# --- Agent factory (optionally reuse a session across runs) ---
def make_phone_screen_agent(
    company_name: str,
    session: Optional[BrowserSession] = None,
) -> Agent:
    """
    Create a phone screen interview research agent for a specific company.
    Optionally reuse a BrowserSession for multiple runs.
    """
    if session is None:
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)

    agent = Agent(
        task=PHONE_SCREEN_RESEARCH_PROMPT.format(company_name=company_name),
        llm=ChatOpenAI(model="gpt-4.1-mini"),
        browser_session=session,
        output_model_schema=PhoneScreenResult,
    )
    return agent

# --- Single-company research runner ---
async def research_phone_screen_experience(
    company_name: str,
    session: Optional[BrowserSession] = None,
) -> PhoneScreenResult:
    """
    Research phone screen interview experiences for a specific company.
    """
    print(f"🔍 Starting phone screen research for {company_name}...")
    print(f"🔎 Will search Reddit for internship interview experiences")

    agent = make_phone_screen_agent(company_name, session=session)

    history = await agent.run()
    result_json = history.final_result()

    if not result_json:
        raise RuntimeError("No result returned from agent.")

    try:
        result: PhoneScreenResult = PhoneScreenResult.model_validate_json(result_json)
    except ValidationError as ve:
        print("❌ Validation error when parsing agent result into PhoneScreenResult.")
        print("Raw result JSON:")
        print(result_json)
        raise ve

    print(f"REDDIT POST: {result.reddit_post_url}")
    print("=" * 80)

    print(f"\n🎯 BEHAVIORAL QUESTIONS:")
    for question in (result.behavioral_questions or []):
        print(f"  • {question}")

    print(f"\n💻 TECHNICAL QUESTIONS:")
    for question in (result.technical_questions or []):
        print(f"  • {question}")

    print(f"\n📋 INTERVIEW PROCESS:")
    print(f"  {result.interview_process}")

    if result.tips_and_advice:
        print(f"\n💡 TIPS AND ADVICE:")
        for tip in result.tips_and_advice:
            print(f"  • {tip}")

    if result.common_challenges:
        print(f"\n⚠️ COMMON CHALLENGES:")
        for challenge in result.common_challenges:
            print(f"  • {challenge}")

    print(f"\n📊 OVERALL EXPERIENCE:")
    print(f"  {result.overall_experience}")

    print(f"\n📋 RESEARCH SUMMARY:")
    print(f"  {result.research_summary}")
    print("=" * 80)

    return result

# --- Multi-company helper (reuses one BrowserSession) ---
async def research_multiple_phone_screens(companies: List[str]) -> List[PhoneScreenResult]:
    """
    Research phone screen experiences for multiple companies, reusing a single browser session for efficiency.
    """
    results: List[PhoneScreenResult] = []

    profile = BrowserProfile(keep_alive=True, headless=False)
    session = BrowserSession(browser_profile=profile)

    for company_name in companies:
        try:
            result = await research_phone_screen_experience(company_name, session=session)
            results.append(result)
        except Exception as e:
            print(f"❌ Error researching {company_name}: {str(e)}")
            continue

    return results

# --- Example entrypoint ---
async def main():
    """
    Example usage of the phone screen interview research agent.
    """
    companies = [
        "Aquatic Capital Management",
        # "Google",
        # "Microsoft",
        # "Amazon",
    ]

    print("🚀 Starting Phone Screen Interview Research Agent")
    print("=" * 80)

    results = await research_multiple_phone_screens(companies)

    print(f"\n🎉 Research completed for {len(results)} companies!")

    print("\n📊 SUMMARY OF ALL COMPANIES:")
    print("=" * 80)
    for r in results:
        behavioral_preview = ", ".join((r.behavioral_questions or [])[:2]) + ("..." if len(r.behavioral_questions or []) > 2 else "")
        technical_preview = ", ".join((r.technical_questions or [])[:2]) + ("..." if len(r.technical_questions or []) > 2 else "")
        print(f"\n🏢 {r.company_name.upper()}")
        print(f"   Reddit Post: {r.reddit_post_url}")
        print(f"   Behavioral: {behavioral_preview}")
        print(f"   Technical: {technical_preview}")
        print("================================================")

if __name__ == "__main__":
    asyncio.run(main())


