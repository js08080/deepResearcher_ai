"""Simple integration test script for DeepResearcher API.

Usage:
  python scripts/integration_test.py --base-url http://localhost:8000 --query "quantum computing"

This script will:
  - POST to /api/research/start to create a session
  - Poll /api/research/status/{session_id} until status=="completed" or timeout
  - GET /api/research/report/{session_id} and print a brief summary

Requires the server to be running at the provided `--base-url`.
"""

import argparse
import requests
import time
import sys


def start_research(base_url: str, query: str, depth: str = "deep", max_sources: int = 20):
    url = f"{base_url.rstrip('/')}/api/research/start"
    payload = {"query": query, "depth": depth, "max_sources": max_sources}
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_status(base_url: str, session_id: str):
    url = f"{base_url.rstrip('/')}/api/research/status/{session_id}"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_report(base_url: str, session_id: str):
    url = f"{base_url.rstrip('/')}/api/research/report/{session_id}"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def main():
    parser = argparse.ArgumentParser(description="Integration test for DeepResearcher API")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Base URL of API")
    parser.add_argument("--query", required=True, help="Research query to run")
    parser.add_argument("--depth", default="deep", choices=["shallow", "deep", "comprehensive"], help="Research depth")
    parser.add_argument("--max-sources", type=int, default=20, help="Max sources to fetch")
    parser.add_argument("--timeout", type=int, default=120, help="Timeout seconds to wait for completion")
    parser.add_argument("--poll-interval", type=int, default=3, help="Polling interval seconds")
    args = parser.parse_args()

    print(f"Starting integration test against {args.base_url}")

    try:
        start_resp = start_research(args.base_url, args.query, args.depth, args.max_sources)
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Failed to start research: {e}")
        sys.exit(2)

    session_id = start_resp.get("session_id") or start_resp.get("id")
    if not session_id:
        print(f"ERROR: No session_id returned: {start_resp}")
        sys.exit(2)

    print(f"Started session: {session_id}")

    start_time = time.time()
    while True:
        try:
            status = get_status(args.base_url, session_id)
        except requests.exceptions.RequestException as e:
            print(f"ERROR: Failed to get status: {e}")
            sys.exit(2)

        stat = status.get("status") or status.get("state")
        findings = status.get("findings_count") or status.get("findings") or 0
        contradictions = status.get("contradictions_count") or status.get("contradictions_found") or 0
        print(f"Status: {stat} | Agent: {status.get('current_agent')} | findings={findings} | contradictions={contradictions}")

        if stat == "completed":
            print("Session completed — fetching report...")
            try:
                report = get_report(args.base_url, session_id)
            except requests.exceptions.RequestException as e:
                print(f"ERROR: Failed to get report: {e}")
                sys.exit(2)

            title = report.get("title") or report.get("query") or "(no title)"
            generated_at = report.get("generated_at") or report.get("timestamp")
            key_findings = report.get("key_findings") or []
            print(f"Report: {title} — generated_at={generated_at} — findings={len(key_findings)}")
            print("Sample finding:")
            if key_findings:
                print(key_findings[0])
            sys.exit(0)

        if time.time() - start_time > args.timeout:
            print("ERROR: Timeout waiting for session to complete")
            sys.exit(2)

        time.sleep(args.poll_interval)


if __name__ == "__main__":
    main()
