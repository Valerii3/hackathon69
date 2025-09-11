import asyncio
import json
import sys
import os
from pathlib import Path
from typing import List, Dict, Any
from pydantic import BaseModel, ValidationError
from PyPDF2 import PdfReader

# Add the project root to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

# browser_use imports
from browser_use import Agent, ChatOpenAI, BrowserProfile, BrowserSession, Tools, ActionResult

from src.backend.prompts.auto_apply_prompt import AUTO_APPLY_PROMPT_TEMPLATE
from src.backend.prompts.culture_research_prompt import CULTURE_RESEARCH_PROMPT
from src.backend.prompts.linkedin_prompt import LINKEDIN_LOGIN_PROMPT, LINKEDIN_SEARCH_PROMPT

from src.backend.agents.culture_research_agent import research_company_culture, CultureResearchResult
from src.backend.agents.linkedin_agent import make_linkedin_agent
from src.backend.agents.auto_apply_agent import make_auto_apply_agent, ApplicationResult
from src.backend.agents.phone_screen_agent import research_phone_screen_experience, PhoneScreenResult

class SimpleInternshipOrchestrator:
    """
    Minimal orchestrator:
    - Binds tools to the given CV (read_cv + upload_cv)
    - Creates four agents
    - Runs them concurrently
    - Prints their outputs
    """

    def __init__(self, cv_pdf: Path):
        self.cv_pdf = Path(cv_pdf)
        if not self.cv_pdf.exists():
            raise FileNotFoundError(f"CV not found: {self.cv_pdf}")

        # Reusable toolset bound to this specific CV
        self.tools = self._make_tools_for_cv(self.cv_pdf)

    # -----------------------------
    # Tools bound to the uploaded CV
    # -----------------------------
    def _make_tools_for_cv(self, cv_path: Path) -> Tools:
        tools = Tools()

        @tools.action("Read uploaded CV (PDF) to memory for form-filling context")
        def read_cv():
            text = ""
            reader = PdfReader(str(cv_path))
            for page in reader.pages:
                text += page.extract_text() or ""
            # include_in_memory=True lets the agent reuse the content
            return ActionResult(extracted_content=text, include_in_memory=True)

        @tools.action("Upload the CV file to the Nth file input element on the page")
        async def upload_cv(index: int, browser_session: BrowserSession):
            dom_element = await browser_session.get_element_by_index(index)
            if dom_element is None:
                return ActionResult(error=f"No element found at index {index}")
            if not browser_session.is_file_input(dom_element):
                return ActionResult(error=f"Element at index {index} is not a file upload element")
            try:
                from browser_use.browser.events import UploadFileEvent
                event = browser_session.event_bus.dispatch(
                    UploadFileEvent(node=dom_element, file_path=str(cv_path))
                )
                await event
                await event.event_result(raise_if_any=True, raise_if_none=False)
                return ActionResult(extracted_content=f"Uploaded CV to index {index}")
            except Exception as e:
                return ActionResult(error=f"Failed to upload file to index {index}: {e}")

        return tools

    # -----------------------------
    # Single-purpose runners
    # -----------------------------
    async def _run_resume_extract(self) -> Dict[str, Any]:
        """No browsing; just parse the PDF and return a tiny summary."""
        text = ""
        reader = PdfReader(str(self.cv_pdf))
        for page in reader.pages:
            text += page.extract_text() or ""

        return {
            "agent": "ResumeExtractAgent",
            "result": {
                "characters": len(text),
                "preview": (text[:500] + "...") if len(text) > 500 else text,
            },
        }

    async def _run_auto_apply(self, job_url: str) -> Dict[str, Any]:
        agent = make_auto_apply_agent()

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
    

    async def _run_culture_research(self, companies: List[str]) -> Dict[str, Any]:
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)

        results: List[CultureResearchResult] = []
        for company_name in companies:
            try:
                result = await research_company_culture(company_name, session=session)
                results.append(result)
            except Exception as e:
                print(f"❌ Error researching {company_name}: {str(e)}")
                continue

        return results


    async def _run_linkedin(self, companies: List[str]) -> Dict[str, Any]:
        profile = BrowserProfile(keep_alive=True, headless=False)
        session = BrowserSession(browser_profile=profile)

        # 1) Login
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
    
    async def research_multiple_phone_screens(self, companies: List[str]) -> List[PhoneScreenResult]:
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

    # -----------------------------
    # Public: run four agents at once
    # -----------------------------
    async def run_all(self, job_url: str, companies: List[str]) -> List[Dict[str, Any]]:
        tasks = [
            self._run_resume_extract(),
            self._run_auto_apply(job_url),
            self._run_culture_research(companies),
            self._run_linkedin(companies),
            self.research_multiple_phone_screens(companies)
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Print and return
        final: List[Dict[str, Any]] = []
        print("\n=== Agent Results ===")
        for r in results:
            if isinstance(r, Exception):
                print(f"[AgentError] {r}")
                final.append({"agent": "AgentError", "error": str(r)})
            else:
                print(f"[{r['agent']}] {json.dumps(r['result'], indent=2)[:2000]}")  # clip printing
                final.append(r)
        print("=====================\n")
        return final


# --- Example usage ---
if __name__ == "__main__":
    # Adjust paths/inputs as needed:
    cv_path = (Path(__file__).parent.parent / "resources" / "jakes-resume.pdf").resolve()
    job_url = "https://job-boards.greenhouse.io/aquaticcapitalmanagement/jobs/7990895002"
    companies = ["Aquatic Capital Management"]

    orchestrator = SimpleInternshipOrchestrator(cv_path)

    asyncio.run(orchestrator.run_all(job_url=job_url, companies=companies))
