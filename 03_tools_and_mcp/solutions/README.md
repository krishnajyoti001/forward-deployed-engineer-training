# Solutions

## 1. List my bookings
`src/mock_api.py`, in `do_GET`:
```python
if url.path == "/bookings":
    owner = query.get("customer_id")
    mine = [key for key, value in data["bookings"].items() if value["customer_id"] == owner]
    return self._send(200, {"booking_ids": mine})
```
`src/tools.py`, inside `build_tools`, and add it to the returned list:
```python
@tool("list_my_bookings", "List the current customer's booking ids.", {},
      annotations=ToolAnnotations(readOnlyHint=True))
async def list_my_bookings(args):
    url = f"{base_url}/bookings?{urlencode({'customer_id': customer_id})}"
    try:
        return _text(json.dumps(await asyncio.to_thread(_call, url)))
    except OSError as error:
        return _text(f"Booking system unavailable: {error}. Do not guess.", is_error=True)
```
Then add `mcp__bookings__list_my_bookings` to `ALLOWED_TOOLS` in `src/support.py`, or every
call is refused. The id is not an input, so the model cannot ask about anyone else.

## 2. Retry lookups
In `src/tools.py` (add `import time`), and use it in place of `_call` for the two lookups:
```python
def _get_with_retry(url: str) -> dict:
    for attempt in range(3):
        try:
            return _call(url)
        except urllib.error.HTTPError:
            raise  # the server answered; asking again will not help
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2**attempt)
```
Do not retry the refund request blindly: the first attempt may have arrived even though the
reply was lost, and you would file it twice. Fix exercise 3 first.

## 3. No duplicate requests
In the API's `do_POST`, before appending:
```python
for number, existing in enumerate(refund_requests, 1):
    if existing["booking_id"] == request["booking_id"]:
        return self._send(200, {"status": "already waiting for Dana", "request_number": number})
```
It belongs in the API, the system that owns the data: every client gets the rule, and a
prompt cannot guarantee it.
