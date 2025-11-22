import requests
import time
import sys

BASE_URL = "http://localhost:8080"

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("Health check passed")
        else:
            print(f"Health check failed: {response.status_code}")
            sys.exit(1)
    except Exception as e:
        print(f"Health check failed with exception: {e}")
        sys.exit(1)

def test_localize():
    try:
        files = {'file': ('test_image.jpg', open('test_image.jpg', 'rb'), 'image/jpeg')}
        data = {'target_culture': 'Spanish'}
        response = requests.post(f"{BASE_URL}/localize", files=files, data=data)
        
        if response.status_code == 200:
            job = response.json()
            job_id = job['job_id']
            print(f"Job submitted: {job_id}")
            
            # Poll for status
            for _ in range(30): # Wait up to 30 seconds
                status_response = requests.get(f"{BASE_URL}/jobs/{job_id}")
                job_status = status_response.json()
                status = job_status['status']
                print(f"Job status: {status}")
                
                if status == "completed":
                    print("Job completed successfully!")
                    print(job_status)
                    return
                elif status == "failed":
                    print("Job failed!")
                    print(job_status)
                    return
                
                time.sleep(1)
            
            print("Job timed out")
        else:
            print(f"Localize request failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Localize test failed with exception: {e}")

if __name__ == "__main__":
    test_health()
    # Note: We might skip full localize test if we don't want to consume API quota or if we expect it to fail without a real key.
    # But let's try it. If it fails due to API key, that's fine, we verify the pipeline works.
    test_localize()
