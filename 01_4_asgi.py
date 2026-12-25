async def app(scope, receive, send):

    if scope["type"] != "http":
        return

    print(scope)

    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [
            (b"content-type", b"text/plain; charset=utf-8")
        ],
    })

    await send({
        "type": "http.response.body",
        "body": b"Hello Eduardo from ASGI",
    })

