

LINKEDIN_LOGIN_PROMPT = """
You are operating on LinkedIn.

Goal:
Connect with the first one listed employees on the {company_name} LinkedIn company page (People tab).

General rules:
- If you are ALREADY logged in (no /login page visible and account UI visible), DO NOT attempt to log in again.
- Only log in if the site redirects to /login or clearly shows the username/password form.
- Never log out.
- If CAPTCHA/2FA or any login blocker appears, STOP and output a short status.

Navigate to company:
- Use the top search bar to search for "{company_name}".
- Open the official company page.
- Open the “People” tab.

Connect:
- Identify the first listed employee.
- Click “Connect”. If prompted for a note, skip adding a note unless explicitly asked.
- If “Follow” appears instead of “Connect”, open the full profile and try “More” → “Connect”.

Output:
- For each person: name, profile URL
"""

LINKEDIN_SEARCH_PROMPT = """
You are operating on LinkedIn.

Goal:
Connect with the first three listed employees on the {company_name} LinkedIn company page (People tab).

General rules:
- If you are ALREADY logged in (no /login page visible and account UI visible), DO NOT attempt to log in again.
- Only log in if the site redirects to /login or clearly shows the username/password form.
- Never log out.
- If CAPTCHA/2FA or any login blocker appears, STOP and output a short status.

Navigate to company:
- Use the top search bar to search for "{company_name}".
- Click View Page under the official company page.
- Open the “People” tab.
- Click on "Connect button with the first three employees"

Connect:
- Identify the first three listed employees.
- Click “Connect” or "Add". If prompted for a note, skip adding a note unless explicitly asked.
- If “Follow” appears instead of “Connect”, open the full profile and try “More” → “Connect” or "Add".

Output:
- For each person: name, profile URL
"""