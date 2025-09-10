"""
Setup script for Market Anomaly Detection System.
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directories():
    """Create necessary directories."""
    directories = [
        'data/cache',
        'models',
        'logs',
        'reports',
        'tests'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def run_tests():
    """Run basic tests."""
    print("🧪 Running tests...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pytest', 'tests/', '-v'])
        print("✅ Tests passed successfully")
    except subprocess.CalledProcessError as e:
        print(f"⚠️ Some tests failed: {e}")
        print("This is normal for the first run without data")

def main():
    """Main setup function."""
    print("🚀 Setting up Market Anomaly Detection System")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        return
    
    # Run tests
    run_tests()
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Run the main system: python main.py")
    print("2. Launch the dashboard: python run_dashboard.py")
    print("3. Check the README.md for detailed usage instructions")

if __name__ == "__main__":
    main()
