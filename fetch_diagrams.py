import base64
import json
import urllib.request
import os

files = ['arch.mmd', 'flow.mmd', 'class.mmd', 'usecase.mmd']

for f in files:
    png_file = f.replace('.mmd', '.png')
    with open(f, 'r') as file:
        data = file.read()
    
    # mermaid.ink URL encoding
    state = {"code": data, "mermaid": {"theme": "default"}}
    encoded = base64.urlsafe_b64encode(json.dumps(state).encode('utf-8')).decode('ascii')
    
    url = f"https://mermaid.ink/img/{encoded}"
    print(f"Fetching {png_file} from mermaid.ink")
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            with open(png_file, 'wb') as out_file:
                out_file.write(response.read())
        print(f"Saved {png_file}")
    except Exception as e:
        print(f"Error fetching {png_file}: {e}")
