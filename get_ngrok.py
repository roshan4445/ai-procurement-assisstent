import requests
try:
    response = requests.get('http://127.0.0.1:4040/api/tunnels')
    if response.status_code == 200:
        tunnels = response.json().get('tunnels', [])
        for t in tunnels:
            if t['proto'] == 'https':
                print(t['public_url'])
                break
    else:
        print("Error: ", response.status_code)
except Exception as e:
    print("Exception: ", str(e))
