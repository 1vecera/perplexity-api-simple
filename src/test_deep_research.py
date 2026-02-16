#!/usr/bin/env python3
"""Quick deep research test — should take 1+ min if mode is real."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from perplexity_fixed import PerplexityFixed

# Load fresh cookies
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

print(f"Loaded {len(cookies)} cookies", flush=True)
client = PerplexityFixed(cookies=cookies)

query = (
    "Compare the mass extinction events in Earth history: "
    "what caused each one, how long did recovery take, "
    "and what patterns emerge across all five?"
)
print(f"Query: {query}", flush=True)
print(f"Mode: deep research", flush=True)
print(f"Start: {time.strftime('%H:%M:%S')}", flush=True)

t0 = time.time()
answer = client.search(query, mode="deep research")
elapsed = time.time() - t0

print(f"Done: {time.strftime('%H:%M:%S')} ({elapsed:.1f}s)", flush=True)
print(f"Length: {len(answer)} chars", flush=True)
print("---", flush=True)
print(answer[:800], flush=True)
print("---", flush=True)

if elapsed < 30:
    print("WARNING: Too fast — likely fell back to regular search")
else:
    print(f"Genuine deep research! ({elapsed:.0f}s)")
