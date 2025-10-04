from typing import Optional
import httpx
from config import settings

class OpenBaoClient:
    """Клиент для работы с OpenBao"""
    
    def __init__(self):
        self.base_url = settings.openbao_url
        self.token = settings.openbao_token
        self.headers = {
            "X-Vault-Token": self.token,
            "Content-Type": "application/json"
        }
    
    async def read_secret(self, path: str) -> Optional[dict]:
        """Чтение секрета из OpenBao"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/v1/secret/data/{path}",
                    headers=self.headers,
                    timeout=10.0
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", {}).get("data", {})
                elif response.status_code == 404:
                    return None
                else:
                    response.raise_for_status()
        except Exception as e:
            print(f"Error reading secret from OpenBao: {e}")
            return None
    
    async def write_secret(self, path: str, data: dict) -> bool:
        """Запись секрета в OpenBao"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/v1/secret/data/{path}",
                    headers=self.headers,
                    json={"data": data},
                    timeout=10.0
                )
                return response.status_code == 200
        except Exception as e:
            print(f"Error writing secret to OpenBao: {e}")
            return False
    
    async def list_secrets(self, path: str = "") -> list:
        """Получение списка секретов"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.request(
                    "LIST",
                    f"{self.base_url}/v1/secret/metadata/{path}",
                    headers=self.headers,
                    timeout=10.0
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", {}).get("keys", [])
                return []
        except Exception as e:
            print(f"Error listing secrets from OpenBao: {e}")
            return []
    
    async def delete_secret(self, path: str) -> bool:
        """Удаление секрета из OpenBao"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.delete(
                    f"{self.base_url}/v1/secret/data/{path}",
                    headers=self.headers,
                    timeout=10.0
                )
                return response.status_code == 204
        except Exception as e:
            print(f"Error deleting secret from OpenBao: {e}")
            return False
    
    async def health_check(self) -> bool:
        """Проверка состояния OpenBao"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/v1/sys/health",
                    timeout=5.0
                )
                return response.status_code == 200
        except Exception as e:
            print(f"OpenBao health check failed: {e}")
            return False

# Глобальный экземпляр клиента
openbao_client = OpenBaoClient()

