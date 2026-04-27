import urllib.request
import json
data = json.dumps({"subject": "Login issue", "description": "I cannot login to my account"}).encode("utf-8")
req = urllib.request.Request("http://localhost:8000/api/predict", data=data, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req) as f:
    print(f.read().decode("utf-8"))
