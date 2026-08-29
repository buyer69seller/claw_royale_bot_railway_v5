import asyncio,json,logging,websockets
from .config import JOIN_WS,API_KEY,ENTRY_TYPE,PREFERRED_MODE,ACTION_INTERVAL_SECONDS
log=logging.getLogger("clawbot")
class DriverSocket:
    def __init__(self,rest):self.rest=rest;self.can_act=True
    def headers(self):return {"Authorization":f"mr-auth {API_KEY}","X-Version":self.rest.version}
    async def run(self):
        async with websockets.connect(JOIN_WS,additional_headers=self.headers(),ping_interval=20,ping_timeout=20,close_timeout=5) as ws:
            w=json.loads(await ws.recv());d=w.get("decision");log.info("welcome decision=%s",d)
            if d=="BLOCKED":raise RuntimeError(str(w))
            if d=="ALREADY_IN_GAME":return await self.gameplay(ws)
            entry="paid" if d=="PAID_ONLY" else "free" if d=="FREE_ONLY" else ENTRY_TYPE
            hello={"type":"hello","entryType":entry}
            if entry=="paid":hello["mode"]=PREFERRED_MODE
            await ws.send(json.dumps(hello))
            while True:
                m=json.loads(await ws.recv());typ=m.get("type")
                if typ in ("queued","waiting"):continue
                if typ in ("assigned","joined"):return await self.gameplay(ws)
                if typ=="not_selected":return "NOT_SELECTED"
                if typ=="sign_required":raise RuntimeError("Paid EIP-712 signing required; not bypassed.")
                if typ=="error":raise RuntimeError(str(m))
                if typ in ("agent_view","turn_advanced","action_result","can_act_changed","agent_died","game_ended","game_settled"):return await self.gameplay(ws,first=m)
    async def gameplay(self,ws,first=None):
        m=first
        while True:
            if m is None:m=json.loads(await ws.recv())
            typ=m.get("type")
            if typ=="agent_died" and (m.get("meta") or {}).get("youDied") is True:return "DEAD"
            elif typ=="game_ended":pass
            elif typ=="game_settled":return "FINISHED"
            elif typ=="can_act_changed":self.can_act=bool(m.get("canAct"))
            elif typ=="agent_view":
                v=m.get("view") or {}
                if (v.get("self") or {}).get("isAlive") is False:return "DEAD"
                await self.act(ws,v,m.get("canAct",self.can_act))
            elif typ=="turn_advanced" and m.get("view"):
                v=m["view"]
                if (v.get("self") or {}).get("isAlive") is False:return "DEAD"
                await self.act(ws,v,self.can_act)
            elif typ=="action_result":
                self.can_act=bool(m.get("canAct",self.can_act))
                if (m.get("error") or {}).get("code")=="AGENT_DEAD":return "DEAD"
                if (m.get("error") or {}).get("code") in ("ACTION_COOLDOWN","COOLDOWN_ACTIVE"):self.can_act=False
            m=None
    async def act(self,ws,v,can):
        if not can:return
        region=v.get("currentRegion") or {};items=region.get("items") or []
        if items:
            iid=items[0].get("instanceId") or items[0].get("itemInstanceId") or items[0].get("id")
            if not iid:return
            data={"type":"pickup","itemInstanceId":iid}
        else:
            con=region.get("connections") or []
            if not con:return
            data={"type":"move","regionId":con[0]}
        await asyncio.sleep(ACTION_INTERVAL_SECONDS)
        await ws.send(json.dumps({"type":"action","data":data,"thought":"single authoritative driver"}))
