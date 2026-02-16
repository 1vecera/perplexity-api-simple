#!/usr/bin/env python3
"""Test whether cookies actually matter for Perplexity API access."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from perplexity_fixed import PerplexityFixed


def test_burst(client, label, n=6):
    """Fire n rapid requests and check for failures."""
    print(f"\n{'='*60}")
    print(f"  {label}: {n} rapid requests")
    print(f"{'='*60}")
    results = []
    for i in range(n):
        t0 = time.time()
        try:
            r = client.search(f"What is {i+1} times 7?", mode="pro")
            elapsed = time.time() - t0
            ok = r and r != "No answer received"
            results.append((True, elapsed, r[:80] if ok else r))
            print(f"  [{i+1}] {'OK' if ok else 'EMPTY'} ({elapsed:.1f}s): {r[:60]}")
        except Exception as e:
            elapsed = time.time() - t0
            results.append((False, elapsed, str(e)))
            print(f"  [{i+1}] FAIL ({elapsed:.1f}s): {e}")

    successes = sum(1 for ok, _, _ in results if ok)
    print(f"\n  Result: {successes}/{n} succeeded")
    return successes


print("=" * 60)
print("  COOKIE AUTH TEST")
print("=" * 60)

# Test 1: WITHOUT cookies
print("\n>>> Client WITHOUT cookies")
client_no_auth = PerplexityFixed(cookies=None)
no_auth_ok = test_burst(client_no_auth, "NO COOKIES", n=6)

# Test 2: WITH cookies
print("\n>>> Client WITH cookies")
ENV_FILE = Path(__file__).parent.parent / ".env"
cookie_str = ""
with open(ENV_FILE) as f:
    for line in f:
        line = line.strip()
        if line.startswith("PERPLEXITY_COOKIE=") and not line.startswith("#"):
            cookie_str = line.split("=", 1)[1].strip()
            if cookie_str and cookie_str[0] in ("'", '"') and cookie_str[-1] == cookie_str[0]:
                cookie_str = cookie_str[1:-1]
            break

cookies = {}
for pair in cookie_str.split(";"):
    pair = pair.strip()
    if "=" in pair:
        name, value = pair.split("=", 1)
        cookies[name.strip()] = value.strip()

client_auth = PerplexityFixed(cookies=cookies)
auth_ok = test_burst(client_auth, "WITH COOKIES", n=6)

# Test 3: Check HTTP response details without cookies
print(f"\n{'='*60}")
print(f"  RAW RESPONSE CHECK (no cookies)")
print(f"{'='*60}")
from curl_cffi import requests as cffi_requests
import json
from uuid import uuid4

session = cffi_requests.Session(impersonate='chrome')
resp = session.post(
    'https://www.perplexity.ai/rest/sse/perplexity_ask',
    json={
        'query_str': 'What is 1+1?',
        'params': {
            'attachments': [],
            'frontend_context_uuid': str(uuid4()),
            'frontend_uuid': str(uuid4()),
            'is_incognito': False,
            'language': 'en-US',
            'last_backend_uuid': None,
            'mode': 'copilot',
            'model_preference': 'pplx_pro',
            'source': 'default',
            'sources': ['web'],
            'version': '2.18'
        }
    },
    stream=False
)
print(f"  Status code: {resp.status_code}")
print(f"  Response headers (auth-related):")
for h in sorted(resp.headers):
    hl = h.lower()
    if any(k in hl for k in ['auth', 'cookie', 'set-cookie', 'limit', 'rate', 'retry', 'x-']):
        print(f"    {h}: {resp.headers[h][:100]}")

print(f"\n{'='*60}")
print(f"  SUMMARY")
print(f"{'='*60}")
print(f"  No cookies: {no_auth_ok}/6 succeeded")
print(f"  With cookies: {auth_ok}/6 succeeded")
if no_auth_ok == auth_ok:
    print(f"  CONCLUSION: Cookies make NO difference (both {auth_ok}/6)")
elif auth_ok > no_auth_ok:
    print(f"  CONCLUSION: Cookies HELP ({auth_ok} vs {no_auth_ok} successes)")
else:
    print(f"  CONCLUSION: Unexpected - no cookies did better?!")
