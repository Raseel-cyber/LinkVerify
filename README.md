<div align="center">

# LinkVerify

**Think before you click.**

*URL Reputation Checker · Cybersecurity Educational Project*

[Overview](#overview) · [Features](#features) · [Architecture](#system-architecture) · [Installation](#installation) · [API Testing](#api-testing) · [Security](#security--privacy)

</div>

---

## Overview

**LinkVerify** is a cybersecurity web application designed to help users evaluate potentially suspicious public URLs before visiting them. It combines basic URL structure analysis with Google Safe Browsing threat intelligence to provide understandable results and support safer browsing decisions.

The project was developed as a final Git and GitHub course project to demonstrate practical skills in web development, REST API integration, cybersecurity, troubleshooting, and version control.


## Live Demo & API Documentation

- [Live Demo](https://linkverify.onrender.com)
- [Interactive API Documentation](https://linkverify.onrender.com/docs)
- [OpenAPI Specification](https://linkverify.onrender.com/openapi.json)

LinkVerify integrates the Google Safe Browsing API
with a Python FastAPI backend to analyze URL
reputation and identify potential security threats.

The application is deployed on Render, allowing users
to access the web interface and test the API directly
without requiring local installation.


### Project objectives

- Provide a simple interface for checking suspicious public links received through email, SMS, and messaging applications.
- Understand how a frontend communicates with a backend through HTTP requests and JSON responses.
- Build a REST API using Python and FastAPI and integrate an external security service.
- Apply server-side input validation, credential protection, and privacy-aware design.
- Document and test the application and practice a feature-branch development workflow with Git and GitHub.

> **Disclaimer:** LinkVerify is a local, non-commercial educational prototype, not a guarantee of URL safety or a replacement for professional security tools. No threat match does not mean a URL is safe.

## Features

| Feature | Description |
| --- | --- |
| URL reputation lookup | Checks supported public URLs against Google Safe Browsing lists. |
| URL structure analysis | Highlights HTTP, unusually long URLs, internationalized domain names, and recognized URL shorteners as indicators for review. |
| Threat classification | Presents four result categories with clear explanations. |
| Privacy consent | Requires the user to acknowledge the privacy notice before a lookup. |
| Server-side validation | Rejects unsupported schemes, literal IP addresses, credentials in URLs, query strings, fragments, and certain local-style hostnames. |
| API credential protection | Reads the Google API key from a server-side environment variable. |
| Error handling | Returns an unknown result when the reputation service fails instead of assuming the link is safe. |
| Temporary caching | Reuses eligible threat-match results within the provider's cache duration, capped at 30 minutes, using an in-memory keyed digest. No-match responses from the v4 adapter are not cached. |
| Responsive interface | Provides a dark, pink-accented interface for desktop and mobile layouts. |
| Interactive API documentation | FastAPI provides a Swagger UI for local endpoint testing. |

### Result categories

| Status | Display title | Interpretation |
| --- | --- | --- |
| `clear` | No known threats detected | No threat match was returned and no configured structural indicator was found. This is not a safety guarantee. |
| `suspicious` | Review recommended | No threat match was returned, but one or more structural indicators warrant further review. |
| `threat` | Potentially dangerous URL | Google reported a possible threat. Avoid visiting the URL; an advisory is shown. |
| `unknown` | Unable to verify / other explanatory title | Input was rejected, consent was missing, configuration was incomplete, or the external service could not complete the lookup. |

## Technologies Used

| Technology | Role |
| --- | --- |
| HTML5 | Page structure and URL submission form |
| CSS3 | Responsive layout and visual styling |
| JavaScript | Fetch requests and dynamic result rendering |
| Python | Backend logic and URL validation |
| FastAPI | REST API, request validation, and static file serving |
| Pydantic | Request schema validation through FastAPI |
| Uvicorn | Local ASGI web server |
| HTTPX | Asynchronous HTTPS requests to Google |
| python-dotenv | Loading local environment variables |
| Google Safe Browsing v4 | External URL reputation lookup |
| JSON | Data exchange between application components |
| Postman | Manual API functional testing |
| unittest / unittest.mock | Local automated test framework and mocked provider responses |
| VS Code | Development environment |
| Git and GitHub | Version control, project documentation, and collaboration workflow |

## System Architecture

The frontend and backend are served from the same local FastAPI application. The browser communicates only with the application endpoint; the backend communicates with the external reputation provider. The API key is not required in frontend JavaScript.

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

### Request lifecycle

1. The user enters a supported public URL and acknowledges the privacy notice.
2. JavaScript sends a JSON request to `POST /api/check-url`.
3. FastAPI validates the request schema, consent, and URL structure.
4. The backend evaluates basic structural indicators and checks for an eligible cached result.
5. If needed, HTTPX sends the submitted URL as data to the fixed Google Safe Browsing endpoint. The application does not directly visit the submitted website.
6. The backend normalizes Google's v4 response to its internal result format.
7. The application assigns a result category and returns a JSON response.
8. The frontend renders the classification, explanation, and any indicators using text rather than injecting HTML.

### API integration

| Component | Method | Endpoint |
| --- | --- | --- |
| LinkVerify API | POST | `/api/check-url` |
| Google Safe Browsing Lookup API v4 | POST | `https://safebrowsing.googleapis.com/v4/threatMatches:find` |
| FastAPI interactive documentation | GET | `/docs` |
| OpenAPI schema | GET | `/openapi.json` |

The Google request checks URL entries against configured threat categories, including malware, social engineering, unwanted software, and potentially harmful applications. An empty Google response indicates no matching entry for the requested lists. The v4 response adapter converts matches into the application's internal format and uses the returned cache durations where available.

### Integration troubleshooting

The initial implementation attempted to use Safe Browsing v5 with JSON parsing. A direct diagnostic request returned HTTP 200 with `Content-Type: application/x-protobuf`, resulting in a `UnicodeDecodeError`. Requesting JSON did not resolve the application error in the local tests. The implementation was then changed to the v4 Lookup API, with a response adapter that preserves the application's existing response schema. Successful local browser and Postman checks were observed after this change.

Google marks v4 as deprecated. It is retained for this educational prototype; migration to the supported v5 interface is a planned improvement. See the [official v4 overview](https://developers.google.com/safe-browsing/v4).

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
│   ├── no-threats-detected.png
│   └── postman-valid-url-test.png
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

| File | Purpose |
| --- | --- |
| `backend/main.py` | API endpoints, validation, reputation lookup, caching, and classification |
| `frontend/index.html` | URL form, notice, and results section |
| `frontend/style.css` | Layout, visual styling, and result colors |
| `frontend/script.js` | Request submission and JSON result display |
| `tests/test_app.py` | Automated tests using mocked responses |
| `.env.example` | Example environment configuration without real credentials |
| `.gitignore` | Excludes local credentials, virtual environments, and temporary files |
| `requirements.txt` | Python dependencies |

The local `.env` and `.venv/` are intentionally omitted from the repository structure.

## Installation

### Prerequisites

- Python 3.10 or later (use a version supported by the installed dependencies)
- Git and Git Bash on Windows
- A code editor such as Visual Studio Code
- Internet access for reputation lookups
- A Google Cloud project with Safe Browsing API enabled and a restricted API key

### 1. Clone the repository

Copy the HTTPS clone URL from the repository's **Code** menu. In Git Bash, replace the example URL with the actual repository URL:

```bash
git clone https://github.com/YOUR-USERNAME/LinkVerify.git
cd LinkVerify
code .
```

If you already have the local project folder, open that folder instead of cloning it again.

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/Scripts/activate
```

These commands target Windows Git Bash. On macOS or Linux, activate with `source .venv/bin/activate`.

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Google API key

1. Open [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project and enable [Safe Browsing API](https://console.cloud.google.com/apis/library/safebrowsing.googleapis.com).
3. Navigate to **APIs & Services → Credentials → Create credentials → API key**.
4. Restrict the key to Safe Browsing API and apply appropriate application restrictions for your environment.
5. Create your local configuration from the example file:

```bash
cp .env.example .env
```

6. Edit `.env` and replace the placeholder with your own key:

```dotenv
SAFE_BROWSING_API_KEY=YOUR_API_KEY
```

Never share or commit the real key. If exposed, revoke or rotate it immediately.

### 5. Start the application

From the project root, run:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser. Keep the terminal running. Press `Ctrl+C` to stop the server.

Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

The loopback address limits access to the local device; this is not public deployment.

## Usage

1. Copy a public URL you want to evaluate without opening it.
2. Paste it into the **Public website URL** field.
3. Read the privacy notice and confirm consent.
4. Select **Check URL**.
5. Review the classification and explanation. Do not open a link simply because no threat was found.

Only submit public, non-sensitive HTTP or HTTPS links. Do not submit password-reset URLs, private resources, or URLs containing personal information, even in the path.



## API Testing

### Test environment

- Tool: Postman
- Application: LinkVerify, running on localhost
- Endpoint: `http://127.0.0.1:8000/api/check-url`
- Method: `POST`
- Request format: `application/json`
- Reputation provider: Google Safe Browsing v4
- Test date: December 4, 2026

### Request example

```json
{
  "url": "https://example.com",
  "consent": true
}
```

In Postman, select **POST**, enter the endpoint, select **Body → raw → JSON**, paste the request, and click **Send**.

### Observed response

```json
{
  "status": "clear",
  "title": "No known threats detected",
  "message": "No matching threat was found. This does not guarantee that the link is safe.",
  "indicators": [
    "Source: Google Safe Browsing"
  ],
  "google_warning": false
}
```

| Metric | Observed value |
| --- | --- |
| HTTP status | 200 OK |
| Application status | `clear` |
| Response time | 8.21 seconds |
| Displayed response size | 340 B |
| Functional test result | Passed |

These performance values are from one observed request, not a benchmark. A successful HTTP response alone is not evidence that a URL is safe; the application result must also be inspected.

### Additional test cases

Multiple URLs were tested in the browser and the application was reported to work. The following table records the one screenshot-confirmed Postman test and provides additional cases for repeatable verification. Individual results not captured in the available evidence are left unrecorded.

| ID | Test input / condition | Expected behavior | Recorded status |
| --- | --- | --- | --- |
| TC-01 | `https://example.com`, consent true | No known threats detected if no match is returned | Passed |
| TC-02 | `http://example.com` | Review recommended if no threat match is found | Not individually documented |
| TC-03 | Valid URL, consent false | Consent required; no provider lookup | Not individually documented |
| TC-04 | `http://127.0.0.1` | Unsupported or invalid URL | Not individually documented |
| TC-05 | `ftp://example.com` | Unsupported or invalid URL | Not individually documented |
| TC-06 | `https://example.com/?token=test` | Unsupported or invalid URL | Not individually documented |
| TC-07 | `not-a-url` | Unsupported or invalid URL | Not individually documented |
| TC-08 | Provider unavailable | Unknown / unable to verify | Observed during initial v5 troubleshooting; retest v4 |
| TC-09 | Official provider threat-test URL | Threat warning when a match is returned | Not individually documented |

The application currently uses JSON status fields for handled rejection and lookup errors; these can be returned with HTTP 200. Invalid request schemas may return FastAPI's HTTP 422 response.

### Automated tests

The supplied test suite uses `unittest` and mocks provider calls, so it does not need a real Google API key. Run it locally after reviewing it against the current implementation:

```bash
python -m unittest discover -s tests -v
```

The original tests were written before the v4 migration. Review the application-name assertions and add tests for v4 response normalization, empty match responses, and caching behavior. The current post-migration suite has not been independently verified in this documentation.

## Security & Privacy

| Control | Implementation / scope |
| --- | --- |
| API key handling | Key is loaded on the backend from `.env` and sent only to the configured provider. |
| Secret exclusion | `.gitignore` is used to exclude credentials and local development files. Verify before pushing. |
| Input validation | Server-side checks restrict supported URL formats; the request model limits the URL field to 2,048 characters. |
| SSRF risk reduction | The application sends a lookup to a fixed provider URL instead of making a direct request to the submitted target. Redirect following is disabled for the provider request. |
| XSS risk reduction | Frontend result text is rendered with `textContent`, not `innerHTML`. |
| Consent and privacy | The application requires consent and rejects query strings and fragments to reduce accidental disclosure. |
| Error handling | External request failures produce an unknown result rather than a false safety claim. |
| Temporary data | Eligible cached results are stored in memory using keyed digests; no persistent URL database is implemented. |

These are code-level design controls, not a comprehensive security audit. Dedicated Burp Suite testing was not performed. The current prototype does not include comprehensive rate limiting, request-body size enforcement, production security headers, or public abuse protection.

### Data handling

Submitted URLs are sent to Google for reputation checking. Google's terms allow certain use and sharing of submitted information. The application does not deliberately persist submitted URLs, but external services, hosting infrastructure, and other logs may retain data. Rejecting query strings does not remove all privacy risks, since sensitive information can also appear in URL paths.

### Before committing to GitHub

Confirm the root `.gitignore` includes:

```gitignore
.env
.env.*
!.env.example
.venv/
__pycache__/
*.pyc
.pytest_cache/
```

From an initialized Git repository, verify:

```bash
git check-ignore .env .venv/
git ls-files .env
git status
```

The first command should identify the ignored paths and the second should produce no output. Review staged changes and screenshots for secrets before any push.

## Limitations

- Reputation lookups detect known threats in the queried lists, not every malicious or newly created URL.
- False negatives and false positives are possible. HTTPS and structural indicators alone cannot establish trustworthiness.
- Google Safe Browsing v4 is deprecated; availability and behavior depend on the provider.
- Internet connectivity, API availability, quotas, and valid credentials are required for live checks.
- Query strings, fragments, literal IP addresses, and certain hostname formats are unsupported in this version.
- Shortened links are not expanded; the final redirect destination is not independently verified.
- The application performs syntactic hostname checks, not live DNS reachability verification or webpage content analysis.
- Public deployment requires further security, privacy, and abuse-prevention controls. GitHub Pages alone cannot run the Python backend.
- Safe Browsing is intended for non-commercial use; consult Google's terms before distributing or deploying the application.

## Future Improvements

- Migrate to Safe Browsing v5 using its supported response format and add integration tests.
- Implement request rate limits, request-body limits, and appropriate security headers.
- Improve timeout handling and measure response times across repeatable tests.
- Add bilingual Arabic and English support and improve accessibility.
- Add local QR code decoding without automatically visiting extracted links.
- Evaluate additional reputation sources with consent, privacy controls, and appropriate provider terms.
- Expand automated tests and introduce GitHub Actions for continuous integration.
- Consider privacy-preserving reputation lookups and safe support for additional URL formats.
- Conduct a dedicated security review before considering public deployment.

## Git & GitHub Workflow

The intended repository workflow uses a stable `main` branch and separate branches for project changes:

| Branch | Purpose |
| --- | --- |
| `feature/frontend` | Website layout and user interaction |
| `feature/backend` | FastAPI, URL analysis, and reputation service integration |
| `docs/readme` | Project documentation and screenshots |

Use descriptive commits, push each feature branch, open a pull request, review the changes, and merge into `main`. The branches and pull requests above describe the proposed workflow; repository history should reflect the actual work performed.

## Author

**Rasil Alharbi**  
Cybersecurity Student 

Developed as an educational final project for a Git and GitHub learning program.

## References

- [Google Safe Browsing v4 — Overview](https://developers.google.com/safe-browsing/v4)
- [Google Safe Browsing v4 — Lookup API](https://developers.google.com/safe-browsing/v4/lookup-api)
- [Google Safe Browsing — Appropriate Usage](https://developers.google.com/safe-browsing/reference/Appropriate.Usage)
- [Google Safe Browsing — Terms of Service](https://developers.google.com/safe-browsing/terms)
- [Google Cloud — API keys](https://docs.cloud.google.com/docs/authentication/api-keys)
- [FastAPI — Official documentation](https://fastapi.tiangolo.com/tutorial/)
- [HTTPX — Official documentation](https://www.python-httpx.org/)
- [Postman — Sending requests](https://learning.postman.com/docs/sending-requests/requests/)
- [OWASP — SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP — XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [GitHub — GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)

---

<div align="center">

**LinkVerify — Think before you click.**

Educational project · Non-commercial use · 2026

</div>
