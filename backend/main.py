"""LinkVerify: local educational URL reputation checker."""
import os
import re
import time
import hmac
import secrets
from collections import OrderedDict
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')
GOOGLE_API = "https://safebrowsing.googleapis.com/v4/threatMatches:find"
app = FastAPI(title='LinkVerify API', version='1.0.0')
cache = OrderedDict()
cache_secret = secrets.token_bytes(32)

class URLRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)
    consent: bool = False


def validate_url(url):
    """Restrict inputs to public-style DNS names; never visit the target."""
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
        return False
    if any(c in url for c in ('\\', '?', '#')):
        return False
    try:
        p = urlsplit(url)
        if p.scheme not in ('http', 'https') or not p.hostname:
            return False
        if p.username is not None or p.password is not None or p.port not in (None, 80, 443):
            return False
        host = p.hostname.encode('idna').decode('ascii').lower()
        if host.endswith(('.local', '.internal', '.localhost', '.lan', '.home', '.onion')):
            return False
        labels = host.split('.')
        if len(labels) < 2 or len(host) > 253 or not re.fullmatch(r'[a-z][a-z0-9-]*', labels[-1]):
            return False
        return all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label) for label in labels)
    except (ValueError, UnicodeError):
        return False


def indicators_for(url):
    p = urlsplit(url)
    host = p.hostname.encode('idna').decode('ascii').lower()
    indicators = []
    if p.scheme == 'http':
        indicators.append('The link uses unencrypted HTTP.')
    if len(url) > 150:
        indicators.append('Long URL: review its contents carefully.')
    if any(label.startswith('xn--') for label in host.split('.')):
        indicators.append('Internationalized domain: verify its spelling.')
    if host in {'bit.ly', 'tinyurl.com', 't.co', 'cutt.ly', 's.gy'}:
        indicators.append('Shortened URL: the final destination has not been checked.')
    return indicators


def result(status, title, message, indicators=None, google_warning=False):
    return {'status': status, 'title': title, 'message': message,
            'indicators': indicators or [], 'google_warning': google_warning}



async def google_lookup(url, key):

    payload = {
        "client": {
            "clientId": "LinkVerify",
            "clientVersion": "1.0.0"
        },
        "threatInfo": {
            "threatTypes": [
                "MALWARE",
                "SOCIAL_ENGINEERING",
                "UNWANTED_SOFTWARE",
                "POTENTIALLY_HARMFUL_APPLICATION"
            ],
            "platformTypes": ["ANY_PLATFORM"],
            "threatEntryTypes": ["URL"],
            "threatEntries": [
                {"url": url}
            ]
        }
    }

    async with httpx.AsyncClient(
        timeout=15,
        follow_redirects=False,
        trust_env=False
    ) as client:

        response = await client.post(
            GOOGLE_API,
            headers={
                "X-Goog-Api-Key": key,
                "Content-Type": "application/json"
            },
            json=payload
        )

        print("Google API Status:", response.status_code)

        response.raise_for_status()
        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid API response")

        if data and "matches" not in data:
            raise ValueError("Unexpected API response")

        matches = data.get("matches", [])

        if not isinstance(matches, list):
            raise ValueError("Invalid threat matches")

        threats = []
        durations = []

        for match in matches:
            threats.append({
                "threatTypes": [match["threatType"]]
            })

            duration = match["cacheDuration"]

            if not re.fullmatch(r"\d+(\.\d+)?s", duration):
                raise ValueError("Invalid cache duration")

            durations.append(float(duration[:-1]))

        return {
            "threats": threats,
            "cacheDuration": (
                f"{min(durations):.9f}s" if durations else "0s"
            )
        }


@app.post('/api/check-url')
async def check_url(request: URLRequest):
    url = request.url.strip()
    if not request.consent:
        return result('unknown', 'Consent required', 'Accept the privacy notice first.')
    if not validate_url(url):
        return result('unknown', 'Unsupported or invalid URL', 'Enter a public HTTP or HTTPS URL without credentials, query parameters or fragments. IP addresses are not supported.')
    indicators = indicators_for(url)
    key = os.getenv('SAFE_BROWSING_API_KEY', '').strip()
    if not key:
        return result('unknown', 'Service not configured', 'Add your Google API key to .env and restart the server. The URL has not been verified.', indicators)
    digest = hmac.digest(cache_secret, url.encode(), 'sha256')
    now = time.monotonic()
    hit = cache.get(digest)
    if hit and hit[0] > now:
        cache.move_to_end(digest)
        return hit[1]
    cache.pop(digest, None)
    try:
        data = await google_lookup(url, key)
        threats = data.get('threats', [])
        duration = data['cacheDuration']
        if not isinstance(threats, list) or not isinstance(duration, str) or not re.fullmatch(r'\d+(?:\.\d+)?s', duration):
            raise ValueError('Unexpected response')
        ttl = min(float(duration[:-1]), 1800)
        if threats:
            types = sorted({t for match in threats for t in match.get('threatTypes', []) if isinstance(t, str)})
            output = result('threat', 'Potentially dangerous URL', 'Google reported a possible threat. Avoid opening this link. Results can be inaccurate.', indicators + types, True)
        elif indicators:
            output = result('suspicious', 'Review recommended', 'No known threat match was returned, but these URL indicators deserve review. Safety is not guaranteed.', indicators)
        else:
            output = result('clear', 'No known threats detected', 'No matching threat was found. This does not guarantee that the link is safe.', ['Source: Google Safe Browsing'])
        expiry = now + ttl
        if expiry > time.monotonic():
            cache[digest] = (expiry, output)
            cache.move_to_end(digest)
            while len(cache) > 1000:
                cache.popitem(last=False)
        return output
    except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError):
        return result('unknown', 'Unable to verify', 'The reputation service could not complete the request. Do not treat this as a safe result.', indicators)


app.mount('/', StaticFiles(directory=ROOT / 'frontend', html=True), name='frontend')
