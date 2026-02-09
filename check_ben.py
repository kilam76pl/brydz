#!/usr/bin/env python3
"""
Helper script to check if Ben Engine is running and accessible

Usage:
    python check_ben.py
"""
import sys
from app.services.ben_client import BenClient


def check_ben_status():
    """Check if Ben Engine API is available"""
    print("[*] Checking Ben Engine API status...")
    print(f"    URL: http://localhost:8085")
    print()

    client = BenClient(base_url='http://localhost:8085')

    if client.is_available():
        print("[+] Ben Engine is RUNNING and accessible!")
        print()
        print("Testing API endpoints:")

        # Test bid endpoint
        try:
            print("  * Testing /bid endpoint...", end=" ")
            result = client.get_bid(
                hand='AKQJ.T98.765.432',
                seat='N',
                dealer='N',
                vulnerability='',
                auction=[]
            )
            if 'bid' in result and not result.get('fallback'):
                print(f"OK (suggested: {result['bid']})")
            else:
                print("Returned fallback")
        except Exception as e:
            print(f"Error: {e}")

        print()
        print("[SUCCESS] Ben Engine integration is ready!")
        print("          You can now use AI features in the application.")
        return True

    else:
        print("[-] Ben Engine is NOT accessible")
        print()
        print("To start Ben Engine:")
        print("   1. Clone Ben repository:")
        print("      git clone https://github.com/lorserker/ben.git")
        print()
        print("   2. Set up environment:")
        print("      cd ben")
        print("      conda create -n ben python=3.9")
        print("      conda activate ben")
        print("      pip install tensorflow==2.16")
        print("      # ... install other dependencies")
        print()
        print("   3. Run Ben API server:")
        print("      python gameapi.py")
        print()
        print("   Ben should start on http://localhost:8085")
        print()
        print("[!] Note: The application will work without Ben,")
        print("    but AI players will use fallback (random) moves.")
        return False


if __name__ == '__main__':
    success = check_ben_status()
    sys.exit(0 if success else 1)
