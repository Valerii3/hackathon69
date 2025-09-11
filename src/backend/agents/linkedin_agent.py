from browser_use import Agent, Browser, ChatOpenAI, BrowserProfile, BrowserSession
import asyncio  
import sys
import os
from pydantic import BaseModel
from typing import List, Optional, Literal

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.backend.prompts.linkedin_prompt import LINKEDIN_LOGIN_PROMPT, LINKEDIN_SEARCH_PROMPT

LINKEDIN_CREDENTIALS = {'linkedin_user': 'gmail.com', 'linkedin_password': 'password'}

INITIAL_ACTIONS = [
    # Step 1
    {"go_to_url": {"url": "https://www.linkedin.com", "new_tab": True}},
]

browser_profile = BrowserProfile(
    keep_alive=True,                     # keep the browser open during the process
    headless=False,
)

linkedin_browser = BrowserSession(browser_profile=browser_profile)


class LinkedinResponseSchema(BaseModel):
    status: str
    employee_name: str | None = None


def make_linkedin_agent() -> Agent:
    profile = BrowserProfile(keep_alive=True, headless=False)
    session = BrowserSession(browser_profile=profile)

    linkedin_agent = Agent(
        task=LINKEDIN_LOGIN_PROMPT,
        initial_actions=INITIAL_ACTIONS,
        llm=ChatOpenAI(model="gpt-4.1-mini"),
        browser_session=session,
        sensitive_data=LINKEDIN_CREDENTIALS,
        output_model_schema=LinkedinResponseSchema,
    )

    return linkedin_agent


async def run_company_list(companies: List[str]) -> dict:
    """
    Returns a dict with:
      {
        "login": LoginResult,
        "companies": [CompanyTaskResult, ...]
      }
    """
    agent = make_linkedin_agent()

    # Queue company tasks (each will use its own output schema)
    for c in companies:
        agent.add_new_task(
            LINKEDIN_SEARCH_PROMPT.format(company_name=c),
        )

    # Run once: will execute login task, then all company tasks in order
    history = await agent.run()

    results = history.final_result()
    print(results)

async def main():
    companies = ["OpenAI", "Google", "Microsoft"]
    company = ["Aquatic Capital Management"]
    await run_company_list(company)

if __name__ == "__main__":
    asyncio.run(main())