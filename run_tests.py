import unittest
import sys

def run_suite():
    print("========================================")
    print("Starting DataClinic Automated Test Suite")
    print("========================================")
    
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir='tests', pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("\nAll tests passed successfully!")
        sys.exit(0)
    else:
        print(f"\nTest run failed with {len(result.failures)} failures and {len(result.errors)} errors.")
        sys.exit(1)

if __name__ == '__main__':
    run_suite()
