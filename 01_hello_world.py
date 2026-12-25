from fastapi import FastAPI

app = FastAPI()


def hello_world():
    return {"message": "Hello Eduardo"}


decorator = app.get("/")

result = decorator(hello_world)

print(type(app))
print(type(decorator))
print(type(result))
print(result is hello_world)
print(result())
print()

for route in app.routes:
    print("Path:", route.path)
    print("Methods:", route.methods)
    print("Endpoint:", route.endpoint)
    print("Name:", route.name)
    print("Type:", type(route))
    print("-----------------------")