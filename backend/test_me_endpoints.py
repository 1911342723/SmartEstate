import asyncio
import httpx

BASE_URL = "http://127.0.0.1:8000/api/v1"

async def test_me_api():
    async with httpx.AsyncClient() as client:
        import time
        username = f"testuser_{int(time.time())}"
        # 1. Register a new user
        print("--- Testing Register ---")
        reg_res = await client.post(f"{BASE_URL}/auth/register", json={
            "username": username,
            "password": "password123",
            "phone": "13912345678",
            "full_name": "Test User",
            "role": "owner"
        })
        print(reg_res.status_code, reg_res.text)

        # 2. Login
        print("\n--- Testing Login ---")
        login_res = await client.post(f"{BASE_URL}/auth/login", json={
            "username": username,
            "password": "password123"
        })
        if login_res.status_code != 200:
            print("Login failed:", login_res.text)
            return
            
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Get Me
        print("\n--- Testing GET /me ---")
        me_res = await client.get(f"{BASE_URL}/auth/me", headers=headers)
        print(me_res.status_code, me_res.json())
        
        # 3. Update Me Info
        print("\n--- Testing PATCH /me/info ---")
        update_res = await client.patch(f"{BASE_URL}/auth/me/info", headers=headers, json={
            "full_name": "超级管理员"
        })
        print(update_res.status_code, update_res.json())
        
        # 4. Get Owner Stats
        print("\n--- Testing GET /owner-stats ---")
        stats_res = await client.get(f"{BASE_URL}/dashboard/owner-stats", headers=headers)
        print(stats_res.status_code, stats_res.json())
        
        # 5. Restore name
        await client.patch(f"{BASE_URL}/auth/me/info", headers=headers, json={"full_name": me_res.json().get("full_name")})


if __name__ == "__main__":
    asyncio.run(test_me_api())
