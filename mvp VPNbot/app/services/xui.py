import json
import httpx
from loguru import logger
from app.config import config

class XUIClientError(Exception):
    pass

class XUIClient:
    def __init__(self):
        self.base_url = config.xui_host.rstrip('/')
        self.client = httpx.AsyncClient(timeout=10.0)
        self.is_logged_in = False

    async def close(self):
        await self.client.aclose()

    async def _login(self):
        url = f"{self.base_url}/login"
        payload = {
            "username": config.xui_username,
            "password": config.xui_password
        }
        try:
            response = await self.client.post(url, data=payload)
            response.raise_for_status()
            data = response.json()
            if data.get("success"):
                self.is_logged_in = True
                logger.info("Successfully logged in to 3x-ui.")
            else:
                raise XUIClientError(f"Login failed: {data.get('msg')}")
        except httpx.RequestError as e:
            logger.error(f"Error connecting to 3x-ui: {e}")
            raise XUIClientError("3x-ui is unavailable.")

    async def _request(self, method: str, path: str, **kwargs):
        if not self.is_logged_in:
            await self._login()

        url = f"{self.base_url}{path}"
        try:
            response = await self.client.request(method, url, **kwargs)
            # Handle session expiration
            if response.status_code == 401 or (response.status_code == 200 and 'login' in response.url.path):
                logger.warning("Session expired or unauthorized. Re-logging in...")
                await self._login()
                response = await self.client.request(method, url, **kwargs)

            response.raise_for_status()
            return response.json()
        except httpx.RequestError as e:
            logger.error(f"Error during request to 3x-ui: {e}")
            raise XUIClientError("3x-ui is temporarily unavailable.")

    async def get_inbound(self, inbound_id: int):
        path = f"/panel/api/inbounds/get/{inbound_id}"
        return await self._request("GET", path)

    async def add_client(self, inbound_id: int, tg_id: int, uuid: str):
        email = f"tg_{tg_id}"
        
        # Check if client already exists in the inbound
        inbound_data = await self.get_inbound(inbound_id)
        if not inbound_data.get("success"):
            raise XUIClientError("Failed to get inbound data.")
            
        settings_str = inbound_data["obj"]["settings"]
        settings = json.loads(settings_str)
        existing_clients = settings.get("clients", [])
        
        for client in existing_clients:
            if client.get("email") == email:
                logger.info(f"Client {email} already exists in 3x-ui. Returning existing UUID.")
                return client.get("id")

        # Add new client
        path = "/panel/api/inbounds/addClient"
        client_obj = {
            "id": uuid,
            "flow": "xtls-rprx-vision",
            "email": email,
            "limitIp": config.default_limit_ip,
            "totalGB": config.default_total_gb,
            "expiryTime": 0,
            "enable": True,
            "tgId": "",
            "subId": ""
        }
        
        payload = {
            "id": inbound_id,
            "settings": json.dumps({"clients": [client_obj]})
        }
        
        data = await self._request("POST", path, json=payload)
        if not data.get("success"):
            raise XUIClientError(f"Failed to add client: {data.get('msg')}")
        
        return uuid

    async def del_client(self, inbound_id: int, uuid: str):
        path = f"/panel/api/inbounds/{inbound_id}/delClient/{uuid}"
        data = await self._request("POST", path)
        if not data.get("success"):
            raise XUIClientError(f"Failed to delete client: {data.get('msg')}")
        return True

xui_client = XUIClient()
