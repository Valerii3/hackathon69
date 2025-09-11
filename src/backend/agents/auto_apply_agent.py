from browser_use import Agent, Browser, ChatOpenAI, BrowserProfile, BrowserSession
from browser_use import ActionResult, Agent, ChatOpenAI, Tools
import asyncio  
import sys
import os
import json
import logging
from pydantic import BaseModel, ValidationError
from typing import List, Optional
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel
from PyPDF2 import PdfReader

CV = (Path(__file__).parent.parent / "resources" / "jakes-resume.pdf").resolve()

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.backend.prompts.auto_apply_prompt import AUTO_APPLY_PROMPT_TEMPLATE

logger = logging.getLogger(__name__)
tools = Tools()


@tools.action(
	'Upload cv to element - call this function to upload if element is not found, try with different index of the same upload element',
)
async def upload_cv(index: int, browser_session: BrowserSession):
	path = str(CV.absolute())

	# Get the element by index
	dom_element = await browser_session.get_element_by_index(index)

	if dom_element is None:
		logger.info(f'No element found at index {index}')
		return ActionResult(error=f'No element found at index {index}')

	# Check if it's a file input element
	if not browser_session.is_file_input(dom_element):
		logger.info(f'Element at index {index} is not a file upload element')
		return ActionResult(error=f'Element at index {index} is not a file upload element')

	try:
		# Dispatch upload file event with the file input element
		from browser_use.browser.events import UploadFileEvent

		event = browser_session.event_bus.dispatch(UploadFileEvent(node=dom_element, file_path=path))
		await event
		await event.event_result(raise_if_any=True, raise_if_none=False)
		msg = f'Successfully uploaded file "{path}" to index {index}'
		logger.info(msg)
		return ActionResult(extracted_content=msg)
	except Exception as e:
		logger.debug(f'Error in upload: {str(e)}')
		return ActionResult(error=f'Failed to upload file to index {index}')


@tools.action('Read my cv for context to fill forms')
def read_cv():
	pdf = PdfReader(CV)
	text = ''
	for page in pdf.pages:
		text += page.extract_text() or ''
	logger.info(f'Read cv with {len(text)} characters')
	return ActionResult(extracted_content=text, include_in_memory=True)

# Initial actions for the agent
INITIAL_ACTIONS = [
    # Step 1: Navigate to Levels.fyi internship page
    {"go_to_url": {"url": "https://www.levels.fyi/internships/?track=Software%20Engineer&timeframe=Summer%20-%202026", "new_tab": True}},
]

class ApplicationResult(BaseModel):
    company_name: str
    position_name: str
    application_date: str
    company_website_url: str
    application_status: str
    

# --- Agent factory (optionally reuse a session across runs) ---
def make_auto_apply_agent(
    session: Optional[BrowserSession] = None,
) -> Agent:
    """
    Create an auto-apply agent for internship positions.
    Optionally reuse a BrowserSession for multiple runs.
    """
    if session is None:
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)

    agent = Agent(
        task=AUTO_APPLY_PROMPT_TEMPLATE.format(job_url='https://job-boards.greenhouse.io/aquaticcapitalmanagement/jobs/7990895002'),
        llm=ChatOpenAI(model="gpt-4.1-mini"),
        browser_session=session,
        tools=tools,
        output_model_schema=ApplicationResult,
    )
    return agent

# --- Auto-apply runner ---
async def auto_apply_for_internships(
    session: Optional[BrowserSession] = None,
) -> ApplicationResult:
    """
    Automatically apply for internship positions from Levels.fyi.
    """
    print(f"🚀 Starting auto-apply process for internships...")
    print(f"🌐 Visiting Levels.fyi internship page")
    print(f"📋 Will apply for top 2 Software Engineer positions")
    print(f"📄 CV Path: {CV}")

    # Check if CV exists
    if not CV.exists():
        print(f"⚠️ Warning: CV file not found at {CV}")
        print("Please ensure jakes-resume.pdf is in the resources directory")

    agent = make_auto_apply_agent(session=session)

    history = await agent.run()
    result_json = history.final_result()

    if not result_json:
        raise RuntimeError("No result returned from agent.")

    try:
        result: ApplicationResult = ApplicationResult.model_validate_json(result_json)
    except ValidationError as ve:
        print("❌ Validation error when parsing agent result into ApplicationResult.")
        print("Raw result JSON:")
        print(result_json)
        raise ve

    print(f"\n✅ Auto-apply process completed!")
    print("=" * 80)
    print(f"COMPANY: {result.company_name}")
    print(f"POSITION: {result.position_name}")
    print(f"DATE: {result.application_date}")
    print(f"WEBSITE: {result.company_website_url}")
    print(f"STATUS: {result.application_status}")
    print("=" * 80)

    return result

# --- Example entrypoint ---
async def main():
    """
    Example usage of the auto-apply agent.
    """
    print("🚀 Starting Auto-Apply Agent for Internships")
    print("=" * 80)

    try:
        result = await auto_apply_for_internships()
        print(f"\n🎉 Auto-apply completed!")
        print(f"📊 Applied to {result.company_name} for {result.position_name}")
    except Exception as e:
        print(f"❌ Error during auto-apply process: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())
