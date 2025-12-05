"""
One-command script to start server and generate a sample world.
Usage: python generate_sample.py
"""
import asyncio
import subprocess
import time
import requests
import json
from pathlib import Path

def wait_for_server(url="http://localhost:8000", timeout=30):
    """Wait for server to be ready"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                print("✅ Server is ready!")
                return True
        except:
            pass
        time.sleep(1)
    return False

async def generate_sample_world():
    """Generate a sample world and save it"""
    print("\n🔄 Generating sample world...")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/generate_world",
            json={"seed": "medieval fantasy world"},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            version = data.get("version", 1)
            print(f"✅ Sample world generated successfully! (Version {version})")
            
            # Save to storage/snapshots/ if not already saved
            storage_dir = Path("storage/snapshots")
            storage_dir.mkdir(parents=True, exist_ok=True)
            
            filename = storage_dir / f"snapshot_v{version}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Snapshot saved to: {filename}")
            print(f"\n📊 World Summary:")
            print(f"   - Regions: {len(data['world_data'].get('regions', []))}")
            print(f"   - Resources: {len(data['world_data'].get('resources', []))}")
            print(f"   - Factions: {len(data['world_data'].get('factions', []))}")
            
            return True
        else:
            print(f"❌ Error generating world: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Main function - start server and generate sample"""
    print("=" * 60)
    print("World Generation API - One Command Setup")
    print("=" * 60)
    
    # Check if server is already running
    try:
        response = requests.get("http://localhost:8000", timeout=2)
        print("ℹ️  Server is already running!")
        server_running = True
    except:
        server_running = False
    
    if not server_running:
        print("\n🚀 Starting server...")
        server_process = subprocess.Popen(
            ["python", "run.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait for server to be ready
        if not wait_for_server():
            print("❌ Server failed to start within timeout")
            server_process.terminate()
            return
        
        try:
            # Generate sample world
            asyncio.run(generate_sample_world())
            
            print("\n" + "=" * 60)
            print("✅ Setup complete!")
            print("=" * 60)
            print("\nServer is running at: http://localhost:8000")
            print("API docs at: http://localhost:8000/docs")
            print("\nPress Ctrl+C to stop the server")
            
            # Keep server running
            server_process.wait()
            
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping server...")
            server_process.terminate()
            server_process.wait()
            print("✅ Server stopped")
    else:
        # Server already running, just generate world
        asyncio.run(generate_sample_world())

if __name__ == "__main__":
    main()

