"""Study 151 read-only stdio MCP service over a verified Neon export."""
from functools import lru_cache
from typing import Any
import json

from mcp.server.fastmcp import FastMCP
from comparative_evidence import CASE, DOMAINS, PROFILE, REC, STUDY, load
from postgres_graph import snapshot_hash

app = FastMCP("Comparative archaeology · Study 151")


@lru_cache(maxsize=1)
def index():
    """Materialize a small allowlist, with no database connection shared across threads."""
    digest = snapshot_hash()
    db = load()
    try:
        cases = {k[len(CASE):]:json.loads(p) for k,p in db.execute(
            "SELECT id,properties FROM nodes WHERE id LIKE 'kg:case:150:%' "
            "AND json_extract(properties,'$.split')='development'")}
        nodes = {k:json.loads(p) for k,p in db.execute(
            "SELECT id,properties FROM nodes WHERE json_extract(properties,'$.study')=?", (STUDY,))}
        profiles = {k[len(PROFILE):]:r for k,r in nodes.items() if k.startswith(PROFILE)}
        if len(cases)!=232 or cases.keys()!=profiles.keys():
            raise ValueError('wrong cohort or release')
        cards = {k:r for k,r in nodes.items() if k.startswith(REC) and r['site_id'] in cases}
        for uid,card in cards.items():
            card.update(uid=uid,site=cases[card['site_id']]['site'],region=cases[card['site_id']]['region'],
                        citations=[],connections=[])
        for a,b,kind,p in db.execute(
                "SELECT src,dst,kind,properties FROM edges WHERE json_extract(properties,'$.study')=?",
                (STUDY,)):
            if a in cards and kind=='cites':
                src = db.execute('SELECT properties FROM nodes WHERE id=?',(b,)).fetchone()[0]
                cards[a]['citations'].append(dict(uid=b,**json.loads(src)))
            if a in cards and b in cards:
                for current,neighbor in [(a,b),(b,a)]:
                    cards[current]['connections'].append(dict(target=neighbor,kind=kind,
                        direction='out' if a==current else 'in',**json.loads(p)))
        return digest,cases,profiles,cards,nodes
    finally:
        db.close()


@app.tool()
def coverage(region: str='', domain: str='coverage', status: str='', offset: int=0) -> dict[str, Any]:
    """List up to 30 development sites. Unreviewed cells cannot establish absence."""
    if domain not in DOMAINS or offset<0:
        raise ValueError('Select one of '+', '.join(DOMAINS)+' and a nonnegative offset')
    digest,cases,profiles,_,_ = index()
    match = [dict(site=cases[s]['site'],**profiles[s]) for s in sorted(cases)
             if (not region or region.casefold()==cases[s]['region'].casefold())
             and (not status or profiles[s][domain]==status)]
    return dict(export_sha256=digest,total=len(match),sites=match[offset:offset+30])


@app.tool()
def evidence(site_id: str='', region: str='', phase: str='', tradition: str='', scope: str='',
             domain: str='', basis: str='', role: str='', comparison: str='', search: str='',
             record_id: str='', writing_access: str='', trace: str='', offset: int=0) -> dict[str, Any]:
    """Get five cited records. Use record_id like b10 or a full UID. Exact filters except search.

    Basis is publication type, not quality. Comparison can be disagreement or different_scope.
    Set writing_access to reported_content for published reading leads, trace to object_or_sample
    for an individually identified witness. Phase denotes the reported horizon. Search also checks original-language source titles.
    """
    if offset<0:
        raise ValueError('negative offset')
    digest,_,_,cards,_ = index()
    matches = []
    for uid,r in sorted(cards.items()):
        fields = dict(site_id=site_id,region=region,phase=phase,tradition=tradition,scope=scope,
                      basis=basis,role=role,writing_access=writing_access,trace=trace)
        if any(v and r[k].casefold()!=v.casefold() for k,v in fields.items()):
            continue
        if record_id and record_id not in (uid,r['id']):
            continue
        if domain and domain not in r['domains'].split():
            continue
        if comparison and not any(x.get('relation')==comparison for x in r['connections']):
            continue
        if search.casefold() in json.dumps(r,ensure_ascii=False).casefold():
            matches.append(r)
    return dict(export_sha256=digest,total=len(matches),records=matches[offset:offset+5])


@app.tool()
def evaluation(hypothesis: str='administration', site_id: str='') -> dict[str, Any]:
    """Read the administration or commerce hypothesis and outcomes with evidence IDs."""
    digest,cases,_,cards,nodes = index()
    h = nodes.get('kg:hypothesis:151:'+hypothesis)
    if not h:
        raise ValueError('Choose administration or commerce')
    results = []
    for uid,r in sorted(nodes.items()):
        if not uid.startswith('kg:result:151:'+hypothesis+':'):
            continue
        sid = r['site_id']
        if sid in cases and (not site_id or sid==site_id):
            results.append(dict(uid=uid,site=cases[sid]['site'],**r,
                                reviewed=[k for k,v in cards.items() if v['site_id']==sid]))
    return dict(export_sha256=digest,hypothesis=h,results=results)


if __name__=='__main__':
    app.run(transport='stdio')
