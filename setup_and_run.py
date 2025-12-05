"""
One command to set up and run the server with a sample world generated.
Usage: python setup_and_run.py
"""
import sys
import os
import time
import subprocess
import requests
import json
from pathlib import Path

def check_env():
    """Check if .env file exists"""
    if not os.path.exists(".env"):
        print("⚠️  .env file not found!")
        print("📝 Creating .env from template...")
        if os.path.exists("env_template.txt"):
            with open("env_template.txt", "r") as f:
                content = f.read()
            with open(".env", "w") as f:
                f.write(content)
            print("✅ .env file created. Please add your OPENAI_API_KEY!")
            print("   Edit .env and add: OPENAI_API_KEY=your_key_here")
            return False
    return True

def install_dependencies():
    """Check if dependencies are installed"""
    try:
        import fastapi
        import openai
        return True
    except ImportError:
        print("📦 Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed!")
        return True

def wait_for_server(url="http://localhost:8000", timeout=30):
    """Wait for server to be ready"""
    print("⏳ Waiting for server to start...")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
    return False

def generate_sample():
    """Generate a sample world"""
    print("\n🌍 Generating sample world...")
    try:
        response = requests.post(
            "http://localhost:8000/api/generate_world",
            json={"seed": "medieval fantasy"},
            timeout=60
        )
        if response.status_code == 200:
            data = response.json()
            version = data.get("version", 1)
            print(f"✅ Sample world created! Version {version}")
            print(f"   Regions: {len(data['world_data'].get('regions', []))}")
            print(f"   Resources: {len(data['world_data'].get('resources', []))}")
            print(f"   Factions: {len(data['world_data'].get('factions', []))}")
            
            # Check if snapshot file was created
            snapshot_file = Path(f"storage/snapshots/snapshot_v{version}.json")
            if snapshot_file.exists():
                print(f"✅ Snapshot saved to: {snapshot_file}")
            
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error generating world: {e}")
        return False

def main():
    print("=" * 60)
    print("🚀 World Generation API - One Command Setup")
    print("=" * 60)
    
    # Check environment
    if not check_env():
        return
    
    # Install dependencies
    install_dependencies()
    
    # Check if server already running
    try:
        requests.get("http://localhost:8000", timeout=2)
        print("ℹ️  Server already running!")
        generate_sample()
        return
    except:
        pass
    
    # Start server
    print("\n🚀 Starting server...")
    server = subprocess.Popen(
        [sys.executable, "run.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        if wait_for_server():
            generate_sample()
            print("\n" + "=" * 60)
            print("✅ Setup complete! Server running at http://localhost:8000")
            print("📖 API docs at http://localhost:8000/docs")
            print("\nPress Ctrl+C to stop")
            print("=" * 60)
            server.wait()
        else:
            print("❌ Server failed to start")
            server.terminate()
    except KeyboardInterrupt:
        print("\n🛑 Stopping server...")
        server.terminate()
        print("✅ Done")

if __name__ == "__main__":
    main()

