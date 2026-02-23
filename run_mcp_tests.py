#!/usr/bin/env python3
"""
Test Runner for GitHub Organization Statistics MCP Server
===================================================

This script provides a convenient way to run the MCP server tests
with different options and configurations.

Usage:
    python run_mcp_tests.py                    # Run all tests
    python run_mcp_tests.py --unit             # Run only unit tests
    python run_mcp_tests.py --integration       # Run only integration tests
    python run_mcp_tests.py --auth             # Run only authentication tests
    python run_mcp_tests.py --coverage         # Run with coverage report
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path


def run_tests(test_args=None, coverage=False):
    """Run the test suite with specified arguments."""

    # Get the project root directory
    project_root = Path(__file__).parent
    test_file = project_root / "tests" / "test_mcp_server.py"

    # Build the pytest command
    cmd = [sys.executable, "-m", "pytest", str(test_file)]

    if test_args:
        cmd.extend(["-k", test_args])

    # Add common pytest options
    cmd.extend(
        [
            "-v",  # Verbose output
            "--tb=short",  # Short traceback format
            "--color=yes",  # Colored output
            "-x",  # Stop on first failure
        ]
    )

    if coverage:
        cmd.extend(
            [
                "--cov=mcp_server",
                "--cov-report=html",
                "--cov-report=term-missing",
                "--cov-fail-under=80",
            ]
        )

    # Set environment variables for testing
    env = os.environ.copy()
    env.update(
        {
            "PYTHONPATH": str(project_root),
            "GITHUB_TOKEN": "ghp_test_token_for_testing",
            "GITHUB_APP_ID": "12345",
            "GITHUB_PRIVATE_KEY": "test_key_for_testing",
            "GITHUB_INSTALLATION_ID": "67890",
        }
    )

    print(f"Running command: {' '.join(cmd)}")
    print(f"Working directory: {project_root}")
    print("=" * 60)

    try:
        result = subprocess.run(cmd, cwd=project_root, env=env, check=True)
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Tests failed with exit code: {e.returncode}")
        return e.returncode
    except FileNotFoundError:
        print("Error: pytest not found. Please install pytest:")
        print("pip install pytest pytest-asyncio pytest-cov")
        return 1


def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(
        description="Test runner for GitHub Organization Statistics MCP Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                    # Run all tests
  %(prog)s --unit             # Run only unit tests
  %(prog)s --integration       # Run only integration tests
  %(prog)s --auth             # Run only authentication tests
  %(prog)s --coverage         # Run with coverage report
        """,
    )

    parser.add_argument(
        "--unit",
        action="store_true",
        help="Run only unit tests (not integration tests)",
    )

    parser.add_argument(
        "--integration", action="store_true", help="Run only integration tests"
    )

    parser.add_argument(
        "--auth", action="store_true", help="Run only authentication tests"
    )

    parser.add_argument(
        "--coverage", action="store_true", help="Run tests with coverage report"
    )

    parser.add_argument(
        "--install-deps",
        action="store_true",
        help="Install test dependencies before running",
    )

    args = parser.parse_args()

    # Install dependencies if requested
    if args.install_deps:
        print("Installing test dependencies...")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "pytest",
                "pytest-asyncio",
                "pytest-cov",
                "pytest-mock",
            ],
            check=True,
        )
        print("Dependencies installed successfully!")
        return 0

    # Determine test filter
    test_filter = None
    if args.unit:
        test_filter = "not integration"
    elif args.integration:
        test_filter = "integration"
    elif args.auth:
        test_filter = "auth"

    # Check if we're in the right directory
    if not Path("mcp_server.py").exists():
        print("Error: mcp_server.py not found in current directory")
        print("Please run this script from the project root directory")
        return 1

    # Check if test file exists
    test_file = Path("tests/test_mcp_server.py")
    if not test_file.exists():
        print(f"Error: Test file not found: {test_file}")
        return 1

    # Run the tests
    print("🧪 GitHub Organization Statistics MCP Server Test Suite")
    print("=" * 60)

    exit_code = run_tests(test_filter, args.coverage)

    if exit_code == 0:
        print("\n✅ All tests passed!")
    else:
        print(f"\n❌ Tests failed with exit code: {exit_code}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
