#!/usr/bin/env python3
"""
Test runner script for Multilingual Language Tutor.
Provides organized test execution with coverage reporting.
"""

import sys
import subprocess
import argparse
from pathlib import Path


def run_command(cmd: list, description: str) -> bool:
    """Run a command and report results."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"{'='*60}")

    result = subprocess.run(cmd, capture_output=False)

    if result.returncode == 0:
        print(f"✓ {description} PASSED")
        return True
    else:
        print(f"✗ {description} FAILED")
        return False


def main():
    parser = argparse.ArgumentParser(description="Run test suites")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    parser.add_argument("--unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--e2e", action="store_true", help="Run only end-to-end tests")
    parser.add_argument("--fast", action="store_true", help="Run fast tests only (skip slow)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    # Build pytest command
    pytest_cmd = ["pytest", "-v" if args.verbose else "-q"]

    # Add coverage if requested
    if args.coverage:
        pytest_cmd.extend([
            "--cov=api",
            "--cov=database",
            "--cov=hooks",
            "--cov=scripts",
            "--cov-report=html",
            "--cov-report=term-missing"
        ])

    # Filter by test type
    if args.unit:
        pytest_cmd.extend(["-m", "unit"])
    elif args.integration:
        pytest_cmd.extend(["-m", "integration"])
    elif args.e2e:
        pytest_cmd.extend(["-m", "e2e"])

    # Skip slow tests if requested
    if args.fast:
        pytest_cmd.extend(["-m", "not slow"])

    # Always run with detailed output on failure
    pytest_cmd.append("--tb=short")

    print("\n" + "="*60)
    print("MULTILINGUAL LANGUAGE TUTOR - TEST SUITE")
    print("="*60)

    success = run_command(pytest_cmd, "Test Suite")

    if args.coverage and success:
        print("\n📊 Coverage report generated in htmlcov/ directory")

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
