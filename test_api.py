"""
Simple test script to verify the API endpoints work correctly.
Run this after starting the server with: python run.py
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_generate_world():
    """Test world generation"""
    print("Testing /generate_world endpoint...")
    response = requests.post(
        f"{BASE_URL}/generate_world",
        json={"seed": "medieval fantasy world"}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ World generated! Version: {data['version']}")
        print(f"   Regions: {len(data['world_data']['regions'])}")
        print(f"   Resources: {len(data['world_data']['resources'])}")
        print(f"   Factions: {len(data['world_data']['factions'])}")
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False

def test_propose_events():
    """Test event proposal"""
    print("\nTesting /propose_events endpoint...")
    response = requests.post(
        f"{BASE_URL}/propose_events",
        json={"context": "Focus on trade and discovery events"}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        events = response.json()
        print(f"✅ Events proposed! Count: {len(events)}")
        for i, event in enumerate(events, 1):
            print(f"   Event {i}: {event['event']['event_type']} - {event['event']['target']}")
            print(f"      Validated: {event['validated']}")
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False

def test_get_current_world():
    """Test getting current world"""
    print("\nTesting /current_world endpoint...")
    response = requests.get(f"{BASE_URL}/current_world")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Current world retrieved!")
        print(f"   Regions: {len(data['regions'])}")
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False

def test_list_snapshots():
    """Test listing snapshots"""
    print("\nTesting /snapshots endpoint...")
    response = requests.get(f"{BASE_URL}/snapshots")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        snapshots = response.json()
        print(f"✅ Snapshots retrieved! Count: {len(snapshots)}")
        for snap in snapshots:
            print(f"   Version {snap['version']}: Created at {snap['created_at']}")
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("World Generation API - Test Script")
    print("=" * 50)
    print("\nMake sure the server is running: python run.py")
    print("Waiting 2 seconds before starting tests...\n")
    time.sleep(2)
    
    results = []
    
    # Test 1: Generate world
    results.append(("Generate World", test_generate_world()))
    
    # Test 2: Get current world
    results.append(("Get Current World", test_get_current_world()))
    
    # Test 3: Propose events
    results.append(("Propose Events", test_propose_events()))
    
    # Test 4: List snapshots
    results.append(("List Snapshots", test_list_snapshots()))
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    if all_passed:
        print("\n🎉 All tests passed!")
    else:
        print("\n⚠️  Some tests failed. Check the output above.")

