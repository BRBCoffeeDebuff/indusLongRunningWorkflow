"""End-to-end check for the optional Study 151 MCP dependency."""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from postgres_graph import snapshot_hash


async def main():
    server = StdioServerParameters(command=sys.executable,
                                   args=[str(Path(__file__).with_name('evidence_mcp.py'))])
    digest = snapshot_hash()
    async with stdio_client(server) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            assert {t.name for t in (await client.list_tools()).tools}=={'coverage','evidence','evaluation'}

            async def check(name, expected, **args):
                response = await client.call_tool(name,args)
                assert not response.isError
                data = response.structuredContent
                assert data['export_sha256']==digest
                count = len(data['results']) if name=='evaluation' else data['total']
                assert count==expected, (name,args,count,expected)
                return data

            await check('coverage',232)
            await check('coverage',9,status='targeted')
            await check('evidence',2,comparison='disagreement')
            await check('evidence',0,site_id='E01')
            await check('evidence',1,trace='object_or_sample',writing_access='reported_content')
            await check('evidence',1,region='Syria',tradition='Early Syrian',phase='Palace G',
                        scope='object',role='interpretation',domain='writing')
            cylinder = await check('evidence',1,record_id='b10')
            assert 'page=12' in cylinder['records'][0]['citations'][0]['url']
            result = await check('evaluation',1,site_id='N5701')
            assert result['results'][0]['outcome']=='candidate_pending_edition'
            assert (await client.call_tool('evaluation',{'hypothesis':'other'})).isError
    print('Verified the three read-only Study 151 tools.')


if __name__=='__main__':
    asyncio.run(main())
