import asyncio,logging,websockets
from .bot import DriverSocket
log=logging.getLogger("clawbot.driver")
class Driver:
    def __init__(self,rest):self.rest=rest;self.lock=asyncio.Lock()
    async def run(self):
        async with self.lock:
            delay=1
            while True:
                try:
                    await self.rest.vm.ensure_current(self.rest.s)
                    out=await DriverSocket(self.rest).run()
                    log.info("driver outcome=%s",out);delay=1;await asyncio.sleep(.5)
                except websockets.exceptions.ConnectionClosed as e:
                    log.warning("driver socket closed code=%s reason=%s",e.code,e.reason)
                    await asyncio.sleep(3 if e.code in (1013,4008,4030,4031) else delay);delay=min(delay*2,30)
                except Exception:
                    log.exception("driver error");await asyncio.sleep(delay);delay=min(delay*2,30)
