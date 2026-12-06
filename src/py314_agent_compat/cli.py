import sys
import json
import os
from py314_agent_compat.scanner import CompatibilityScanner
from py314_agent_compat.llm_adapter import OfflineFixtureAdapter, GeminiAdapter

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Scan agentic codebases for Python 3.14 compatibility.")
    parser.add_argument("path", help="Path to the agent project directory")
    parser.add_argument("--ai-fix", action="store_true", help="Enable AI reasoning adapter for patch suggestions")
    
    args = parser.parse_args()

    scanner = CompatibilityScanner(args.path)
    results = scanner.scan()

    print(f"\n=== Python 3.14 Compatibility Scan: {results['project']} ===")
    print(f"Status: {results['status']}\n")

    if results["dependency_issues"]:
        print("--- Dependency Warnings ---")
        for issue in results["dependency_issues"]:
            print(f"  [File: {issue['file']}] Package: {issue['package']} ({issue['specifier']})")
            print(f"    -> Warning: {issue['warning']}")
            print(f"    -> Fix: {issue['recommended_fix']}\n")

    if results["code_issues"]:
        print("--- Code AST Warnings ---")
        for issue in results["code_issues"]:
            print(f"  [File: {issue['file']}:L{issue.get('line', 0)}] Construct: {issue['construct']}")
            print(f"    -> Warning: {issue['warning']}\n")

    if args.ai_fix or results["dependency_issues"] or results["code_issues"]:
        print("--- AI Migration Guidance ---")
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and args.ai_fix:
            print("[Using live Gemini Adapter]")
            adapter = GeminiAdapter(api_key=api_key)
        else:
            print("[Using offline fixture-backed adapter - Zero API keys required]")
            adapter = OfflineFixtureAdapter()

        combined_summary = json.dumps({
            "dependencies": results["dependency_issues"],
            "code": results["code_issues"]
        })
        patch = adapter.generate_migration_patch(combined_summary)
        print(f"\n{patch}\n")

    sys.exit(0 if results["status"] == "PASS" else 1)

if __name__ == "__main__":
    main()
