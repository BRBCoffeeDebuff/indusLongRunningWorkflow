"""End-to-end isolation test for both modes of the Study 152 stdio server."""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def run(split):
    args = [str(Path(__file__).with_name('inventory_access.py')),'--mcp']
    if split=='holdout':
        args += ['--partition','holdout']
    async with stdio_client(StdioServerParameters(command=sys.executable,args=args)) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert {t.name for t in (await client.list_tools()).tools}=={'site_coverage','site_records','cdli_text'}

            async def check(name,**kwargs):
                res = await client.call_tool(name,kwargs)
                assert not res.isError and res.structuredContent['split']==split
                return res.structuredContent

            expected,visible,hidden = (232,'N3305','E01') if split=='development' else (100,'E01','N3305')
            assert (await check('site_coverage'))['total']==expected
            assert not (await check('site_records',site_id=hidden))['results']
            assert not (await check('site_coverage',site_id=hidden))['results']
            records = await check('site_records',site_id=visible)
            assert all(r['citations'] for r in records['results']) and records['total']>0
            if split=='development':
                example = await check('site_records',site_id=visible,collection='cdli',query='P000001')
                assert example['results'][0]['record']['pid']=='P000001'
                entry = await check('cdli_text',site_id=visible,pid='P000001')
                assert entry['text'].startswith('&P000001')
            else:
                assert (await client.call_tool('cdli_text',{'site_id':hidden,'pid':'P000001'})).isError
            print('Verified',split,expected,'sites')


if __name__=='__main__':
    for mode in ('development','holdout'):
        asyncio.run(run(mode))
