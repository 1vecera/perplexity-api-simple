#!/usr/bin/env python3
"""Test whether different modes actually produce different outputs.

Sends the same query to each mode and compares:
1. Do the API parameters actually differ? (mode field, model_preference)
2. Do the responses differ in length, style, or content?
3. Does 'reasoning' mode actually show thinking / chain-of-thought?
"""
import json
import sys
import time
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).parent))
from perplexity_fixed import PerplexityFixed
from curl_cffi import requests as cffi_requests

QUERY = "How many moons does Saturn have? Give me the exact current count."
MODES = ["auto", "pro", "reasoning", "deep research"]


def section(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")


# ── Part 1: Verify the raw HTTP payloads differ per mode ─────────────
section("PART 1: Do API parameters actually change per mode?")

model_mapping = {
    "auto": ("concise", "turbo"),
    "pro": ("copilot", "pplx_pro"),
    "reasoning": ("copilot", "pplx_reasoning"),
    "deep research": ("copilot", "pplx_alpha"),
}

for mode, (expected_mode, expected_model) in model_mapping.items():
    print(f"  {mode:>15s} → mode={expected_mode}, model_preference={expected_model}")

print("\n  These are hardcoded in perplexity_fixed.py — they DO differ in the request payload.")


# ── Part 2: Capture raw SSE chunks per mode to check structure ───────
section("PART 2: Raw SSE response structure per mode")

session = cffi_requests.Session(impersonate="chrome")

for mode in MODES:
    mode_field = "concise" if mode == "auto" else "copilot"
    model_pref = {"auto": "turbo", "pro": "pplx_pro", "reasoning": "pplx_reasoning", "deep research": "pplx_alpha"}[mode]

    payload = {
        "query_str": QUERY,
        "params": {
            "attachments": [],
            "frontend_context_uuid": str(uuid4()),
            "frontend_uuid": str(uuid4()),
            "is_incognito": False,
            "language": "en-US",
            "last_backend_uuid": None,
            "mode": mode_field,
            "model_preference": model_pref,
            "source": "default",
            "sources": ["web"],
            "version": "2.18",
        },
    }

    t0 = time.time()
    resp = session.post(
        "https://www.perplexity.ai/rest/sse/perplexity_ask",
        json=payload,
        stream=True,
    )
    elapsed = time.time() - t0

    # Count events and extract step types
    events = []
    step_types = set()
    has_thinking = False
    for chunk in resp.iter_lines(delimiter=b"\r\n\r\n"):
        text = chunk.decode("utf-8", errors="replace")
        if text.startswith("event: message\r\n"):
            try:
                json_str = text[len("event: message\r\ndata: "):]
                data = json.loads(json_str)
                events.append(data)

                # Check for step_type in text field (steps data)
                if "text" in data:
                    try:
                        steps = json.loads(data["text"])
                        if isinstance(steps, list):
                            for step in steps:
                                if isinstance(step, dict) and "step_type" in step:
                                    step_types.add(step["step_type"])
                                    # Check for thinking/reasoning content
                                    if step["step_type"] in ("THINKING", "REASONING", "PLAN"):
                                        has_thinking = True
                    except (json.JSONDecodeError, TypeError):
                        pass

                # Check blocks for thinking markers
                if "blocks" in data:
                    for block in data.get("blocks", []):
                        btype = block.get("type", "")
                        if "think" in btype.lower() or "reason" in btype.lower():
                            has_thinking = True
            except (json.JSONDecodeError, KeyError):
                pass

    print(f"\n  Mode: {mode}")
    print(f"    Request: mode={mode_field}, model_preference={model_pref}")
    print(f"    Status: {resp.status_code} ({elapsed:.1f}s)")
    print(f"    SSE events: {len(events)}")
    print(f"    Step types: {step_types or 'none found'}")
    print(f"    Has thinking: {has_thinking}")

    time.sleep(1)


# ── Part 3: Compare actual text output across modes ──────────────────
section("PART 3: Text output comparison across modes")

client = PerplexityFixed(cookies=None)
results = {}

for mode in MODES:
    t0 = time.time()
    try:
        answer = client.search(QUERY, mode=mode)
        elapsed = time.time() - t0
        results[mode] = answer
        preview = answer[:200].replace("\n", " ") if answer else "(empty)"
        print(f"\n  [{mode}] ({elapsed:.1f}s, {len(answer)} chars)")
        print(f"    {preview}")
    except Exception as e:
        elapsed = time.time() - t0
        results[mode] = None
        print(f"\n  [{mode}] FAILED ({elapsed:.1f}s): {e}")

    time.sleep(1)


# ── Part 4: Cross-compare outputs ────────────────────────────────────
section("PART 4: Cross-mode comparison")

modes_with_output = {m: r for m, r in results.items() if r and r != "No answer received"}

if len(modes_with_output) < 2:
    print("  Not enough successful responses to compare.")
else:
    # Length comparison
    print("\n  Response lengths:")
    for mode, text in modes_with_output.items():
        print(f"    {mode:>12s}: {len(text):>6d} chars")

    # Check if outputs are identical
    texts = list(modes_with_output.values())
    all_same = all(t == texts[0] for t in texts[1:])
    print(f"\n  All outputs identical? {all_same}")

    if not all_same:
        # Pairwise similarity (Jaccard on word sets)
        print("\n  Pairwise word-overlap (Jaccard similarity):")
        mode_list = list(modes_with_output.keys())
        for i in range(len(mode_list)):
            for j in range(i + 1, len(mode_list)):
                m1, m2 = mode_list[i], mode_list[j]
                words1 = set(modes_with_output[m1].lower().split())
                words2 = set(modes_with_output[m2].lower().split())
                if words1 | words2:
                    jaccard = len(words1 & words2) / len(words1 | words2)
                else:
                    jaccard = 0
                print(f"    {m1} vs {m2}: {jaccard:.1%}")

    # Check for reasoning markers
    print("\n  Reasoning/thinking markers in output:")
    thinking_markers = ["<think>", "</think>", "let me think", "step by step", "let's reason"]
    for mode, text in modes_with_output.items():
        lower = text.lower()
        found = [m for m in thinking_markers if m in lower]
        print(f"    {mode:>12s}: {found if found else 'none'}")


# ── Summary ──────────────────────────────────────────────────────────
section("SUMMARY")
print(f"  Query: {QUERY!r}")
print(f"  Modes tested: {MODES}")
if all_same:
    print("  CONCLUSION: All modes returned IDENTICAL output — modes may be ignored!")
else:
    lengths = {m: len(r) for m, r in modes_with_output.items()}
    ratio = max(lengths.values()) / max(min(lengths.values()), 1)
    if ratio > 2:
        print(f"  CONCLUSION: Modes produce DIFFERENT outputs (length ratio {ratio:.1f}x)")
        print("  → Modes ARE being respected by the API")
    else:
        print(f"  CONCLUSION: Outputs differ but lengths are similar (ratio {ratio:.1f}x)")
        print("  → Content differs — modes likely work, but could just be non-determinism")
        print("  → Run again to check if differences are consistent")
