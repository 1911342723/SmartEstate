import asyncio
import httpx
import time

async def main():
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Register a temp user
        import random
        r = random.randint(1000, 9999)
        uname = f"testusr{r}"
        reg_resp = await client.post(
            "http://127.0.0.1:8000/api/v1/auth/register",
            json={"username": uname, "phone": f"1380013{r}", "password": "password", "full_name": "Test User"}
        )
        print("Register:", reg_resp.status_code)

        # 1. Login
        login_resp = await client.post(
            "http://127.0.0.1:8000/api/v1/auth/login",
            json={"username": uname, "password": "password"}
        )
        if login_resp.status_code != 200:
            print("Login failed:", login_resp.text)
            return

        token_data = login_resp.json()
        token = token_data.get("access_token") 
        print("Got token")

        # 2. Stream
        started = time.time()
        print("Starting stream request...")
        async with client.stream(
            "POST",
            "http://127.0.0.1:8000/api/v1/properties/knowledge/query-stream",
            json={"query": "物业费怎么交", "top_k": 5},
            headers={"Authorization": f"Bearer {token}", "Accept": "text/event-stream"}
        ) as response:
            print("Response status:", response.status_code)
            print("Response headers:", response.headers)
            async for chunk in response.aiter_bytes():
                elapsed = time.time() - started
                print(f"[{elapsed:.2f}s] got {len(chunk)} bytes")

if __name__ == "__main__":
    asyncio.run(main())
