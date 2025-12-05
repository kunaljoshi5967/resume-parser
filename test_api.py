"""
Example script to test the Resume Parser API programmatically.
"""
import requests
import json
import sys
from pathlib import Path

API_BASE_URL = "http://localhost:8000"


def test_upload(file_path: str):
    """Test uploading a resume."""
    print(f"\n📤 Uploading resume: {file_path}")
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        return None
    
    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f, "application/octet-stream")}
        
        try:
            response = requests.post(f"{API_BASE_URL}/api/upload", files=files, timeout=120)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success! Document ID: {data['document_id']}")
                print(f"📄 Filename: {data['filename']}")
                print(f"📊 Status: {data['status']}")
                
                # Pretty print extracted data
                print("\n📋 Extracted Data:")
                print(json.dumps(data['extracted_data'], indent=2))
                
                return data['document_id']
            else:
                print(f"❌ Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
                return None
        
        except requests.exceptions.ConnectionError:
            print("❌ Could not connect to API. Make sure the backend is running on http://localhost:8000")
            return None
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return None


def test_retrieve(document_id: str):
    """Test retrieving a resume."""
    print(f"\n🔍 Retrieving resume: {document_id}")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/resume/{document_id}", timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found resume!")
            print(f"📄 Filename: {data['filename']}")
            
            # Pretty print extracted data
            print("\n📋 Extracted Data:")
            print(json.dumps(data['extracted_data'], indent=2))
            
            return data
        elif response.status_code == 404:
            print(f"❌ Document not found")
            return None
        else:
            print(f"❌ Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
            return None
    
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend is running on http://localhost:8000")
        return None
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def test_health():
    """Test API health."""
    print("\n🏥 Checking API health...")
    
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API is healthy!")
            print(f"   Service: {data.get('service')}")
            print(f"   Version: {data.get('version')}")
            print(f"   Status: {data.get('status')}")
            return True
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Resume Parser API Test Script")
    print("=" * 60)
    
    # Check API health
    if not test_health():
        print("\n⚠️  Please start the API server first:")
        print("   uvicorn app.main:app --reload --port 8000")
        sys.exit(1)
    
    # Test upload if file path provided
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        document_id = test_upload(file_path)
        
        # Test retrieve if upload was successful
        if document_id:
            print("\n" + "=" * 60)
            test_retrieve(document_id)
    else:
        print("\n💡 Usage:")
        print(f"   python test_api.py <path_to_resume.pdf>")
        print("\n   Example:")
        print(f"   python test_api.py sample_resume.pdf")
    
    print("\n" + "=" * 60)
    print("✨ Done!")
    print("=" * 60)
