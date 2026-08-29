import asyncio,logging
from .client import RestClient
from .driver import Driver
logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
async def main():
    async with RestClient() as r:await Driver(r).run()
if __name__=="__main__":asyncio.run(main())
