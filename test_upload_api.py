
import requests

def test_upload():
    url = 'http://127.0.0.1:5000/upload-pdf'
    files = {'pdf_file': open('test_claim.pdf', 'rb')}
    
    # We need a session cookie if the route requires login
    # For this test, we assume the server is running and we might need to bypass or mock auth if needed.
    # But let's try a direct request first to see if it even reaches the processing logic.
    
    try:
        response = requests.post(url, files=files)
        print(f"Status Code: {response.status_code}")
        print("Response:", response.json())
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_upload()
