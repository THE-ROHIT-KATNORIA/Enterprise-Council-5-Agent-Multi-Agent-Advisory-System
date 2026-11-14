"""
Enterprise Council Multi-Agent System Runner
============================================

Orchestrates the 5-Agent Enterprise Council pipeline:
1. Internal Policy Specialist (LlamaIndex RAG)
2. Market & Technology Scout (Web Intelligence)
3. Security & Compliance Auditor (Cross-Verification)
4. Operational & Human Capital Analyst (Change Management)
5. Executive Strategist (Board-Ready Synthesis)

Usage:
    python main.py --topic "Adopting Cursor and Copilot in Engineering"
    python main.py --topic "Remote Work & Cross-Border Equipment Policy" --department HR
"""

import argparse
import os
import sys
import time
from dotenv import load_dotenv

# Configure Windows UTF-8 console output and credential cache
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    local_app_data = os.getenv("LOCALAPPDATA", "")
    try:
        if local_app_data:
            test_path = os.path.join(local_app_data, "crewai")
            os.makedirs(test_path, exist_ok=True)
    except Exception:
        cache_dir = os.path.join(os.getcwd(), ".cache")
        os.makedirs(cache_dir, exist_ok=True)
        os.environ["LOCALAPPDATA"] = cache_dir


def print_banner():
    banner = r"""
================================================================================
     🏛️  ENTERPRISE COUNCIL: 5-AGENT MULTI-AGENT ADVISORY SYSTEM  🏛️
               Powered by CrewAI + LlamaIndex Hybrid RAG
================================================================================
  Agent 1: 📚 Internal Policy Specialist (LlamaIndex PGVector RAG)
  Agent 2: 🌐 Global Market Scout (Live Web Intelligence)
  Agent 3: 🛡️ Security & Compliance Auditor (Cross-Verification)
  Agent 4: 💼 Operational & HR Analyst (Workforce Feasibility)
  Agent 5: 📋 Executive Decision Strategist (Board Dossier Synthesis)
================================================================================
"""
    print(banner)


def main():
    load_dotenv()

    # Normalize Grok / Groq environment variables
    if os.getenv("GROK_API_KEY"):
        if not os.getenv("GROQ_API_KEY"):
            os.environ["GROQ_API_KEY"] = os.environ["GROK_API_KEY"]
        if not os.getenv("XAI_API_KEY"):
            os.environ["XAI_API_KEY"] = os.environ["GROK_API_KEY"]

    parser = argparse.ArgumentParser(
        description="Run the Enterprise Council 5-Agent Multi-Agent Advisory System."
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="Adopting AI Code Assistants (e.g. GitHub Copilot, Cursor) Across Engineering Teams",
        help="The corporate technology, vendor, or policy topic to evaluate.",
    )
    parser.add_argument(
        "--department",
        type=str,
        choices=["IT", "HR", "Finance", "ALL"],
        default=None,
        help="Optional department scope constraint for internal policy retrieval.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output/executive_decision_report.md",
        help="File path where the final executive decision report will be saved.",
    )

    args = parser.parse_args()

    print_banner()
    print(f"🎯 Objective Topic: {args.topic}")
    if args.department:
        print(f"🏢 Department Filter: {args.department}")
    print(f"📄 Target Output File: {args.output}")
    print("-" * 80)

    # Ensure output directory exists
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    from crewai.project.crew_loader import load_crew

    print("\n⏳ Initializing Enterprise Council Crew and Tools...")
    start_time = time.time()

    try:
        crew, _ = load_crew("crew.jsonc")

        # Set runtime inputs
        inputs = {"topic": args.topic}
        if args.department:
            inputs["department"] = args.department

        # Override output file on executive synthesis task if customized
        if args.output != "output/executive_decision_report.md" and crew.tasks:
            crew.tasks[-1].output_file = args.output

        print("🚀 Council In Session — Commencing Multi-Agent Sequential Deliberation...\n")
        result = crew.kickoff(inputs=inputs)

        elapsed = time.time() - start_time
        print("\n" + "=" * 80)
        print("✅ COUNCIL DELIBERATION COMPLETE")
        print(f"⏱️ Total Execution Time: {elapsed:.2f} seconds")
        print(f"📁 Report saved to: {os.path.abspath(args.output)}")
        print("=" * 80 + "\n")

        print("### Executive Summary Preview:\n")
        lines = str(result).split("\n")
        preview = "\n".join(lines[:25])
        print(preview)
        if len(lines) > 25:
            print("\n... [Full Report available in output directory] ...")

    except KeyboardInterrupt:
        print("\n⚠️ Execution cancelled by user.")
        sys.exit(130)
    except Exception as exc:
        print(f"\n❌ Error during crew execution: {exc}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()