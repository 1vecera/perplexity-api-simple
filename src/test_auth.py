#!/usr/bin/env python3
"""Test script to verify Perplexity authentication status."""
import sys
import os
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

ENV_FILE = Path(__file__).parent.parent / ".env"

# Load cookies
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

print(f"Cookies loaded: {len(cookies)} cookies")
print(f"Session ID: {cookies.get('pplx.session-id', 'MISSING')}")
print(f"Visitor ID: {cookies.get('pplx.visitor-id', 'MISSING')}")

# Decode metadata
meta_raw = cookies.get("pplx.metadata", "")
if meta_raw:
    meta = urllib.parse.unquote(meta_raw)
    print(f"\nMetadata (decoded):")
    print(f"  {meta}")
    # hli = has logged in
    if '"hli":true' in meta:
        print("  -> hli (has logged in): TRUE")
    elif '"hli":false' in meta:
        print("  -> hli (has logged in): FALSE")

# Test Pro mode
from perplexity_fixed import PerplexityFixed

client = PerplexityFixed(cookies=cookies)

print("\n--- Testing AUTO mode (works for everyone) ---")
try:
    result = client.search("Reply with exactly: AUTO_OK", mode="auto")
    print(f"  Result: {result[:150]}")
except Exception as e:
    print(f"  FAILED: {e}")

print("\n--- Testing PRO mode (requires Pro subscription) ---")
try:
    result = client.search("Reply with exactly: PRO_OK", mode="pro")
    print(f"  Result: {result[:150]}")
    print("  -> PRO MODE: WORKING (you are authenticated with Pro)")
except Exception as e:
    print(f"  FAILED: {e}")
    print("  -> PRO MODE: FAILED (not authenticated or no Pro subscription)")

print("\n--- Testing REASONING mode (requires Pro subscription) ---")
try:
    result = client.search("Reply with exactly: REASONING_OK", mode="reasoning")
    print(f"  Result: {result[:150]}")
    print("  -> REASONING MODE: WORKING (you are authenticated with Pro)")
except Exception as e:
    print(f"  FAILED: {e}")
    print("  -> REASONING MODE: FAILED (not authenticated or no Pro subscription)")
