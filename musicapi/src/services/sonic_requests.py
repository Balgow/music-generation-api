from config import MUSIC_API_KEY, MUSIC_API_URL
import httpx

async def send_create_sonic(payload: dict):
    url = f'{MUSIC_API_URL}/sonic/create'
    headers = {"Authorization": f"Bearer {MUSIC_API_KEY}", 
               "Content-Type": "application/json"}
    try:
        async with httpx.AsyncClient() as client:
            create_resp = await client.post(url, json=payload, headers=headers)
        create_resp.raise_for_status()
        return create_resp.json()
    except Exception as e:
        return {"error": str(e)}    

async def get_task_sonic(task_id: str):
    url = f'{MUSIC_API_URL}/sonic/task/{task_id}'
    headers = {"Authorization": f"Bearer {MUSIC_API_KEY}", 
               "Content-Type": "application/json"}
    try:
        async with httpx.AsyncClient() as client:
            status_resp = await client.get(url, headers=headers)
        status_resp.raise_for_status()
        return status_resp.json()
    except Exception as e:
        return {"error": str(e)}