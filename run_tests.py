#!/usr/bin/env python3
"""
Test runner script for Certification Planner
Runs all tests with proper configuration and reporting
"""

import sys
import os
import subprocess

def run_tests():
    """Run the test suite with appropriate options"""
    
    # Add current directory to Python path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    print("🧪 Running Certification Planner Test Suite")
    print("=" * 50)
    
    # Base pytest command
    cmd = [
        sys.executable, '-m', 'pytest',
        '-v',  # Verbose output
        '--tb=short',  # Short traceback format
        '--strict-markers',  # Ensure all markers are defined
        '--disable-warnings'  # Disable warnings for cleaner output
    ]
    
    # Check if coverage is requested
    if '--coverage' in sys.argv or '-c' in sys.argv:
        cmd.extend([
            '--cov=app',  # Coverage for app package
            '--cov-report=term-missing',  # Show missing lines
            '--cov-report=html:htmlcov',  # HTML report
            '--cov-branch'  # Branch coverage
        ])
        print("📊 Coverage reporting enabled")
    
    # Check for specific test markers
    if '--unit' in sys.argv:
        cmd.extend(['-m', 'unit'])
        print("🔬 Running unit tests only")
    elif '--integration' in sys.argv:
        cmd.extend(['-m', 'integration'])
        print("🔗 Running integration tests only")
    elif '--auth' in sys.argv:
        cmd.extend(['-m', 'auth'])
        print("🔐 Running authentication tests only")
    
    # Add test directory
    cmd.append('tests/')
    
    print(f"Command: {' '.join(cmd)}")
    print("-" * 50)
    
    try:
        # Run the tests
        result = subprocess.run(cmd, check=False)
        
        print("-" * 50)
        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed!")
            
        if '--coverage' in sys.argv or '-c' in sys.argv:
            print("📊 Coverage report generated in htmlcov/index.html")
            
        return result.returncode
        
    except KeyboardInterrupt:
        print("\n⚠️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return 1

def show_help():
    """Show help information"""
    print("Certification Planner Test Runner")
    print("=" * 40)
    print("Usage: python run_tests.py [options]")
    print()
    print("Options:")
    print("  --coverage, -c    Generate coverage report")
    print("  --unit           Run unit tests only")
    print("  --integration    Run integration tests only")
    print("  --auth           Run authentication tests only")
    print("  --help, -h       Show this help message")
    print()
    print("Examples:")
    print("  python run_tests.py                    # Run all tests")
    print("  python run_tests.py --coverage         # Run with coverage")
    print("  python run_tests.py --unit --coverage  # Unit tests with coverage")
    print("  python run_tests.py --integration      # Integration tests only")

def main():
    """Main entry point"""
    if '--help' in sys.argv or '-h' in sys.argv:
        show_help()
        return 0
    
    return run_tests()

if __name__ == '__main__':
    sys.exit(main())