"""Evaluate an aggregate canary report and return a machine-readable verdict."""
import json
import sys


def decide(samples):
    if not isinstance(samples, list) or len(samples) != 3:
        raise ValueError("Exactly three independent windows required")
    reasons = []
    for i, row in enumerate(samples, 1):
        requests, errors, p95 = (row[k] for k in ("requests", "errors", "p95_ms"))
        if (any(type(n) is not int for n in (requests, errors, p95))
                or not 0 <= errors <= requests or p95 < 0):
            raise ValueError("Expected nonnegative integers and errors <= requests")
        if requests < 100:
            reasons.append(f"window {i}: insufficient traffic")
        elif 100 * errors >= requests:
            reasons.append(f"window {i}: errors reached 1%")
        if p95 >= 500:
            reasons.append(f"window {i}: p95 reached 500 ms")
    return {"decision": "hold" if reasons else "promote", "reasons": reasons}


def main(stream):
    try:
        verdict = decide(json.load(stream))
    except (ValueError, TypeError, KeyError):
        return {"decision": "invalid", "reasons": ["Invalid canary input"]}, 2
    return verdict, int(verdict["decision"] == "hold")


if __name__ == "__main__":
    result, code = main(sys.stdin)
    print(json.dumps(result))
    raise SystemExit(code)
