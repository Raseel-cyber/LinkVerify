<div align="center">
 
# LinkVerify
 
**Think before you click.**
 
*URL reputation checker built with FastAPI and Google Safe Browsing*
 
[Live Demo](https://linkverify.onrender.com) · [API Docs (Swagger)](https://linkverify.onrender.com/docs)
 
</div>
 
![LinkVerify web interface showing a "Review recommended" result](screenshots/tc02-http-review.png)
 
> **Educational project.** LinkVerify is non-commercial and is not a replacement for professional security tools. "No threat found" does **not** mean a URL is safe.
 
---
 
## Overview
 
LinkVerify helps users evaluate suspicious public links (received by email, SMS, or messaging apps) **before** opening them. It combines basic URL structure analysis with Google Safe Browsing threat intelligence and returns a clear, explained result.
 
I built it as an individual final project for a Git and GitHub course, to practice REST API design, external API integration, secure input handling, privacy-aware design, and a feature-branch workflow.
 
The app is deployed on Render, so you can try the interface and the API without installing anything. It runs on Render's free plan, so the first request after a period of inactivity can take up to about 30 seconds.
 
**Project objectives**
 
- Provide a simple interface for checking suspicious public links.
- Understand how a frontend talks to a backend through HTTP and JSON.
- Build a REST API with Python and FastAPI and integrate an external security service.
- Apply server-side validation, credential protection, and privacy-aware design.
- Document and test the application, and practice feature branches and pull requests.
 
## Features
 
| Feature | Description |
|---|---|
| URL reputation lookup | Checks public URLs against Google Safe Browsing lists (malware, social engineering, unwanted software, harmful applications). |
| Structure analysis | Flags plain HTTP, unusually long URLs, internationalized domain names, and known URL shorteners for review. |
| Four result categories | `clear`, `suspicious`, `threat`, `unknown`, each with an explanation. |
| Privacy consent | The user must accept the privacy notice before any lookup. |
| Server-side validation | Rejects unsupported schemes, literal IP addresses, credentials in URLs, query strings, fragments, and local-style hostnames. |
| Credential protection | The Google API key lives in a server-side environment variable, never in frontend code. |
| Fail-safe errors | If the reputation service fails, the result is `unknown`, never an assumed "safe". |
| Temporary caching | Threat-match results are cached in memory (keyed digest, capped at 30 minutes). No-match results are not cached. |
| Responsive UI | Dark, pink-accented interface for desktop and mobile. |
| Interactive API docs | FastAPI's Swagger UI at `/docs`. |
 
### Result categories
 
| Status | Title | Meaning |
|---|---|---|
| `clear` | No known threats detected | No threat match and no structural indicator found. Not a safety guarantee. |
| `suspicious` | Review recommended | No threat match, but at least one structural indicator needs review. |
| `threat` | Potentially dangerous URL | Google reported a possible threat. Do not visit the URL. |
| `unknown` | Unable to verify / explanatory title | Input rejected, consent missing, configuration incomplete, or the provider could not complete the lookup. |
 
## Tech Stack
 
| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic, Uvicorn, HTTPX, python-dotenv |
| Frontend | HTML5, CSS3, vanilla JavaScript (Fetch API) |
| External service | Google Safe Browsing Lookup API v4 |
| Testing | Postman, Swagger UI, `unittest` / `unittest.mock` |
| Tooling and hosting | Git, GitHub, VS Code, Render |
 
## System Architecture
 
The frontend and backend are served by the same FastAPI application. The browser talks only to the application; the backend talks to Google. The API key is never exposed to the browser.
 
```mermaid
flowchart TD
    A[User enters a public URL] --> B[HTML / CSS / JavaScript]
    B -->|POST /api/check-url| C[FastAPI backend]
    C --> D{Consent and input valid?}
    D -->|No| H[Unknown / explanatory result]
    D -->|Yes| E[URL indicators and reputation lookup]
    E -->|HTTPS POST| F[Google Safe Browsing v4]
    F -->|JSON response| G[Normalize and classify result]
    F -->|Request or response error| H
    G --> I[JSON response to browser]
    H --> I
    I --> J[Display result and recommendations]
```
 
**Request lifecycle**
 
1. The user enters a public URL and accepts the privacy notice.
2. JavaScript sends `POST /api/check-url` with a JSON body.
3. FastAPI validates the schema, consent, and URL structure.
4. The backend evaluates structural indicators and checks for an eligible cached result.
5. If needed, HTTPX sends the URL as **data** to the fixed Google Safe Browsing endpoint. The application never visits the submitted site.
6. The v4 response is normalized to the app's internal format.
7. The backend assigns a category and returns JSON.
8. The frontend renders the result with `textContent` (no HTML injection).
 
| Component | Method | Endpoint |
|---|---|---|
| LinkVerify API | POST | `/api/check-url` |
| Google Safe Browsing v4 | POST | `https://safebrowsing.googleapis.com/v4/threatMatches:find` |
| Swagger UI | GET | `/docs` |
| OpenAPI schema | GET | `/openapi.json` |
 
### Integration troubleshooting
 
My first implementation used Safe Browsing **v5** and parsed JSON. A direct diagnostic request returned `HTTP 200` with `Content-Type: application/x-protobuf`, which caused a `UnicodeDecodeError`. Requesting JSON did not fix it in my local tests. I switched to the **v4 Lookup API** and wrote a response adapter so the app's response schema stayed unchanged. Browser and Postman checks passed after the change.
 
Google marks v4 as deprecated. I kept it for this educational project; migrating to v5 is on the roadmap.
 
## Project Structure
 
```text
LinkVerify/
├── backend/
│   ├── __init__.py
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── tests/
│   └── test_app.py
├── screenshots/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
 
## Run Locally
 
**Requirements:** Python 3.10+, Git, and a Google Cloud project with the Safe Browsing API enabled and a restricted API key.
 
```bash
git clone https://github.com/Raseel-cyber/LinkVerify.git
cd LinkVerify
 
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash
# source .venv/bin/activate        # macOS / Linux
 
python -m pip install -r requirements.txt
 
cp .env.example .env               # then set SAFE_BROWSING_API_KEY in .env
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
 
Open http://127.0.0.1:8000 (Swagger UI at `/docs`).
 
Never commit your real API key. If it is ever exposed, revoke or rotate it immediately.
 
## Usage
 
1. Copy a public URL **without opening it**.
2. Paste it into the URL field and accept the privacy notice.
3. Select **Check URL** and read the classification and explanation.
 
Submit only public, non-sensitive HTTP/HTTPS links. Do not submit password-reset links, private resources, or URLs containing personal data (including in the path).
 
## Testing
 
### Functional test cases
 
Each case below was run manually and is backed by a screenshot. Handled rejections return a JSON status with HTTP 200; invalid request schemas may return FastAPI's HTTP 422.
 
| ID | Input / condition | Expected | Result | Evidence |
|---|---|---|---|---|
| TC-01 | `https://example.com`, consent true | `clear` | Passed | [Postman](screenshots/postman-valid-url-test.png) |
| TC-02 | `http://example.com` | `suspicious` (HTTP indicator) | Passed | [UI](screenshots/tc02-http-review.png) |
| TC-03 | Valid URL, consent false | `unknown`, "Consent required" | Passed | [Swagger](screenshots/tc03-no-consent.png) |
| TC-04 | `http://127.0.0.1` | Rejected (literal IP) | Passed | [UI](screenshots/tc04-ip-rejected.png) |
| TC-05 | `ftp://example.com` | Rejected (unsupported scheme) | Passed | [UI](screenshots/tc05-ftp-rejected.png) |
| TC-06 | `https://example.com/?token=test` | Rejected (query string) | Passed | [UI](screenshots/tc06-query-rejected.png) |
| TC-07 | `not-a-url` | Rejected (invalid URL) | Passed | [Swagger](screenshots/tc07-invalid-url-api.png) |
 
TC-07 is also rejected earlier by the browser's own `type="url"` validation, so invalid input is caught in two layers: the browser and the server.
 
### Postman example (TC-01)
 
```json
{ "url": "https://example.com", "consent": true }
```
 
```json
{
  "status": "clear",
  "title": "No known threats detected",
  "message": "No matching threat was found. This does not guarantee that the link is safe.",
  "indicators": ["Source: Google Safe Browsing"],
  "google_warning": false
}
```
 
Observed on December 4, 2026: `200 OK`, about 8.2 s, 340 B. This is a single observation, not a benchmark.
 
![Postman test](screenshots/postman-valid-url-test.png)
 
## Security & Privacy
 
| Control | Implementation |
|---|---|
| API key handling | Loaded server-side from an environment variable; sent only to the configured provider. |
| Key restriction | The Google API key is restricted to the Safe Browsing API only. The project's daily quota is 10,000 lookups. |
| Secret exclusion | `.env`, `.env.*` (except `.env.example`) and `.venv/` are git-ignored. |
| Input validation | Strict server-side URL checks; URL length capped at 2,048 characters. |
| SSRF risk reduction | Lookups go to a fixed provider URL; the submitted target is never requested directly. Redirects are disabled for the provider call. |
| XSS risk reduction | Results are rendered with `textContent`, not `innerHTML`. |
| Privacy by design | Consent is required; query strings and fragments are rejected to limit accidental disclosure. |
| Safe failure | Provider errors produce `unknown`, never a false safety claim. |
| Temporary data | Cached results are kept in memory as keyed digests; no URL database is persisted. |
 
These are code-level design controls, not a full security audit.
 
**Data handling:** submitted URLs are sent to Google for reputation checking. The app does not deliberately store them, but the hosting platform and external services may keep logs. Rejecting query strings does not remove every privacy risk, since sensitive data can also appear in a URL path.
 
## Limitations
 
- Detects **known** threats in the queried lists, not every malicious or newly created URL. False negatives and false positives are possible.
- Safe Browsing v4 is deprecated; availability depends on the provider.
- Live checks need internet access, API quota, and valid credentials.
- Query strings, fragments, literal IPs, and some hostname formats are unsupported.
- Shortened links are not expanded; final redirect destinations are not verified.
- Hostname checks are syntactic only: no DNS reachability check and no page-content analysis.
- No application-level rate limiting, request-body size enforcement, or production security headers yet.
- Safe Browsing is intended for non-commercial use; check Google's terms before any wider deployment.
 
## Roadmap
 
- Migrate to Safe Browsing v5 and add integration tests
- Add rate limiting, request-size limits, and security headers
- Run an OWASP ZAP baseline scan on a local instance and document the findings
- Measure response times across repeatable tests
- Add Arabic/English support and improve accessibility
- Decode QR codes locally without visiting extracted links
- Add GitHub Actions for continuous integration
 
## Git Workflow
 
Development followed a feature-branch workflow: separate branches for frontend and backend work, merged into `main` through two pull requests. See the [Pull Requests](https://github.com/Raseel-cyber/LinkVerify/pulls?q=is%3Apr) tab and the commit history.
 
| Branch | Purpose |
|---|---|
| `main` | Stable branch |
| `feature/frontend` | User interface |
| `feature/backend` | FastAPI backend and Google Safe Browsing integration |
 
## Author
 
**Rasil Alharbi**, Cybersecurity student at Umm Al-Qura University
[GitHub](https://github.com/Raseel-cyber) · [LinkedIn](https://www.linkedin.com/in/rasil-alharbi-b0461330a/)
 
## References
 
- [Google Safe Browsing v4 Overview](https://developers.google.com/safe-browsing/v4) · [Lookup API](https://developers.google.com/safe-browsing/v4/lookup-api) · [Appropriate Usage](https://developers.google.com/safe-browsing/reference/Appropriate.Usage) · [Terms](https://developers.google.com/safe-browsing/terms)
- [FastAPI](https://fastapi.tiangolo.com/tutorial/) · [HTTPX](https://www.python-httpx.org/) · [Postman](https://learning.postman.com/docs/sending-requests/requests/)
- [OWASP SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) · [OWASP XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)
 
---
 
<div align="center">
 
**LinkVerify — Think before you click.**
 
Educational project · Non-commercial use · 2026
 
</div>
 
