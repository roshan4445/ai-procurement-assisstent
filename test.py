import requests
res = requests.post("http://localhost:5000/new", json={"vendor":"test", "quoted_price":100, "context":"test", "notes":"test"})
print(res.status_code)
print(res.text)
