import json,logging
from pathlib import Path
log=logging.getLogger("clawbot.versioning")
BASE="https://cdn.clawroyale.ai"
DOCS=["/skill.md","/openapi.yaml","/references/actions.md","/references/game-loop.md","/references/combat-items.md","/references/game-systems.md","/references/api-summary.md","/references/errors.md"]
class VersionManager:
    def __init__(self,key):
        self.key=key; self.version=None
        self.cache=Path("runtime_cache"); self.cache.mkdir(exist_ok=True)
        try:self.meta=json.loads((self.cache/"etag_meta.json").read_text())
        except Exception:self.meta={}
    async def ensure_current(self,s):
        async with s.get(BASE+"/api/version",headers={"X-API-Key":self.key},timeout=15) as r:
            d=json.loads(await r.text()); r.raise_for_status()
            v=d.get("version") or d.get("data",{}).get("version")
            if not v: raise RuntimeError("Invalid /api/version response")
            self.version=v
        if self.meta.get("_version")==self.version and all(p in self.meta for p in DOCS):
            return
        headers={"X-API-Key":self.key,"X-Version":self.version}
        for path in DOCS:
            h=dict(headers); et=self.meta.get(path,{}).get("etag")
            if et:h["If-None-Match"]=et
            try:
                async with s.get(BASE+path,headers=h,timeout=20) as r:
                    if r.status==304:continue
                    if r.status!=200:
                        log.warning("doc %s HTTP %s",path,r.status);continue
                    body=await r.text()
                    (self.cache/path.lstrip("/").replace("/","__")).write_text(body)
                    self.meta[path]={"etag":r.headers.get("ETag"),"version":self.version}
            except Exception as e:log.warning("doc %s refresh failed: %s",path,e)
        self.meta["_version"]=self.version
        (self.cache/"etag_meta.json").write_text(json.dumps(self.meta,indent=2))
