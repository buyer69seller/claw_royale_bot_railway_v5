import aiohttp,json
from .config import BASE_API,API_KEY
from .versioning import VersionManager
class RestClient:
    def __init__(self):self.s=None;self.vm=VersionManager(API_KEY)
    @property
    def version(self):return self.vm.version
    async def __aenter__(self):
        self.s=aiohttp.ClientSession();await self.vm.ensure_current(self.s);return self
    async def __aexit__(self,*a):await self.s.close()
    def headers(self):return {"X-API-Key":API_KEY,"X-Version":self.version}
    async def get_me(self):
        async with self.s.get(BASE_API+"/accounts/me",headers=self.headers()) as r:
            t=await r.text()
            try:d=json.loads(t)
            except:d={}
            if r.status==426 or d.get("error",{}).get("code")=="VERSION_MISMATCH":
                await self.vm.ensure_current(self.s)
                async with self.s.get(BASE_API+"/accounts/me",headers=self.headers()) as rr:return json.loads(await rr.text())
            r.raise_for_status();return d
