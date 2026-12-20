"""Reconcile Study 146 with a verified export. This module never writes to Neon."""
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations

from knowledge_graph import ROOT, encoded, load

FOLDER = ROOT / 'docs/studies/146-context'
STUDY = 'kg:study:146'
MATERIALS = set("""barley beads bones bread brewing_beer brewing_bread caprines cattle
chickpea copper cord flour game jar mat olive_oil pottery rice seal sealed_document
sealing spurge structure weights wine""".split())
ACTIVITIES = set("""beadwork cooking correspondence debt diet filing grinding kinship
management mapping pay provision storage trade travel""".split())
LABELS = {'brewing_beer': 'Beer', 'brewing_bread': 'Brewing bread (bappirum)',
          'caprines': 'Sheep and goats', 'structure': 'Structural attachment',
          'sealing': 'Clay sealing', 'seal': 'Seal implement', 'provision': 'Provisioning',
          'pay': 'Remuneration', 'debt': 'Debt or obligation'}
RECORDS = {'L190': 'kg:record:2112', 'L193': 'kg:record:2115'}


def rows(name):
    with (FOLDER / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        yield from csv.DictReader(f)


def proposed():
    """Return the attributed assertions, with no implicit findspots or geographic joins."""
    nodes, edges = {}, []

    def node(uid, raw_kind, **properties):
        if uid in nodes:
            raise ValueError(uid)
        nodes[uid] = (uid, raw_kind, encoded(properties))
        return uid

    def link(src, kind, dst, **props):
        edges.append((src, dst, kind, encoded(dict(origin='neon', study=STUDY, **props))))

    def register(uid, raw_kind, table, number, **props):
        return node(uid, raw_kind, study=STUDY, table='kg:table:146:' + table, row=number,
                    reviewed='2026-12-20', **props)

    def cite(uid, row):
        for ref in row['refs'].split():
            link(uid, 'cites', sources[ref])

    report = FOLDER / 'README.md'
    node(STUDY, 'published_study', title=report.read_text(encoding='utf-8').splitlines()[0][2:],
         path=report.relative_to(ROOT).as_posix())
    for path in sorted(FOLDER.glob('*.csv')):
        table = node('kg:table:146:' + path.stem, 'published_table',
                     title='Study 146 · ' + path.stem, path=path.relative_to(ROOT).as_posix(),
                     rows=len(list(rows(path.stem))), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        link(STUDY, 'publishes', table)

    sources, languages = {}, {}
    for i, r in enumerate(rows('sources'), 1):
        if r['id'] in sources or (r['lang'] != 'en' and not r['english_title']):
            raise ValueError(r['id'])
        ref = node('kg:source:146:' + str(i), 'published_reference', **r)
        link('kg:table:146:sources', 'lists_reference', ref, row=i)
        sources[r['id']] = ref
        languages[r['id']] = r['lang']

    cases, sites, units, docs, parents = {}, {}, {}, {}, {}
    for i, r in enumerate(rows('cases'), 1):
        c = r['case']
        case = cases[c] = register('kg:case:' + c, 'archaeological_case', 'cases', i,
                                   title=r['site'] + ' · ' + r['setting'].replace('_', ' '), **r)
        site = sites[c] = 'site:' + r['site']
        if c not in ('lothal', 'ur'):
            node(site, 'site', label=r['site'], aliases=r['aliases'])
        link(STUDY, 'context_case', case)
        link(case, 'case_site', site)
        for kind, relation, key in [('community', 'associated_community', 'community'),
                                    ('period', 'dated_to', 'period'), ('region', 'in_region', 'region')]:
            obj = register('kg:' + kind + ':' + c, kind, 'cases', i, title=r[key])
            link(case, relation, obj)
        cite(case, r)

    for i, r in enumerate(rows('units'), 1):
        c, code = r['case'], r['id']
        parent = units[r['parent']] if r['parent'] else sites[c]
        if r['parent'] and parents[parent] != c:
            raise ValueError(code)
        unit = units[code] = register('kg:unit:' + code, r['kind'], 'units', i, **r)
        parents[unit] = c
        link(unit, 'located_in', parent)
        cite(unit, r)

    for i, r in enumerate(rows('witnesses'), 1):
        code = r['id']
        doc = docs[code] = register('kg:witness:' + code, 'context_document', 'witnesses', i, **r)
        parents[doc] = r['case']
        link(cases[r['case']], 'case_document', doc)
        if code in RECORDS:
            link(doc, 'field_record', RECORDS[code])
        if r['unit']:
            unit = units[r['unit']]
            if parents[unit] != r['case']:
                raise ValueError(code)
            link(doc, 'reported_find_unit', unit, qualification=r['association'])
        cite(doc, r)

    gloss = defaultdict(list)
    for i, r in enumerate(rows('lexicon'), 1):
        gloss[r['observation']].append(dict(r, lang=languages[r['source']], row=i))
    terms = {}
    for i, r in enumerate(rows('observations'), 1):
        code = r['id']
        entries = gloss.pop(code, [])
        if any(g['source'] not in r['refs'].split() for g in entries):
            raise ValueError(code)
        obs = register('kg:evidence:146:' + code, 'context_observation', 'observations', i,
                       title=r['finding'], glosses=entries, **r)
        link(cases[r['case']], 'case_observation', obs)
        cite(obs, r)
        for key, mapping, relation in [('unit', units, 'observation_unit'),
                                       ('witness', docs, 'observation_document')]:
            if r[key]:
                obj = mapping[r[key]]
                if parents[obj] != r['case']:
                    raise ValueError(code)
                link(obs, relation, obj)
        for term in r['terms'].split():
            if term not in MATERIALS | ACTIVITIES:
                raise ValueError(term)
            if term not in terms:
                terms[term] = node('kg:topic:' + term,
                                   'material_category' if term in MATERIALS else 'activity',
                                   title=LABELS.get(term, term.replace('_', ' ').capitalize()))
            link(obs, 'indexed_topic', terms[term], basis=r['basis'])
    if gloss:
        raise ValueError('Gloss without assertion')
    for first, other in [('l3', 'l4'), ('t3', 't4'), ('k6', 'k8'), ('k7', 'k8')]:
        link('kg:evidence:146:' + first, 'compare_accounts', 'kg:evidence:146:' + other)
    for name, title, refs in [
            ('closure', 'Does the recurring stamp occupy a consistent physical order?',
             'rao rev frenez back backs dies prior cisi store'),
            ('grain', 'Do shared cereals retain the same administrative role?',
             'bread letter locus pf travel arad one')]:
        claim = node('kg:claim:146:' + name, 'research_claim', title=title, study=STUDY,
                     status='exploratory', translation_established=False)
        link(STUDY, 'tests_claim', claim)
        cite(claim, {'refs': refs})
        link(claim, 'tested_with', 'kg:table:146:' + ('closures' if name == 'closure' else 'observations'))
    return list(nodes.values()), edges


def compare():
    """Presence checks on selected observations, never population or significance estimates."""
    obs = list(rows('observations'))
    for term in ['barley', 'flour', 'bread', 'sealing']:
        selected = [r for r in obs if term in r['terms'].split()]
        print(term, ', '.join(r['id'] + '/' + r['basis'] for r in selected))
    for a, b in combinations(rows('cases'), 2):
        if a['setting'] == b['setting']:
            print('Same setting:', a['setting'], a['site'], b['site'])
    for key in ('case', 'unit'):
        def contexts(test):
            return {r[key] for r in obs if r[key] and test(r)}
        physical = contexts(lambda r: 'sealing' in r['terms'].split() and r['basis'] in ('assemblage', 'surface'))
        foods = contexts(lambda r: r['basis'] == 'text' and
                         set(r['terms'].split()) & {'barley', 'flour', 'bread', 'olive_oil', 'wine', 'brewing_beer'})
        print(key, 'qualifying sealings', sorted(physical), 'also food texts', sorted(physical & foods))
    pieces = list(rows('closures'))
    for label, keep in [('D1', lambda r: True), ('D1+W', lambda r: r['narrow_area'] == 'W'),
                        ('D1+Rao', lambda r: r['rao_list'] == '1'),
                        ('D1+D6', lambda r: 'D6' in r['families'].split())]:
        cut = [r for r in pieces if keep(r)]
        print(label, len(cut), 'pieces, multiple', sum(int(r['impressions']) > 1 for r in cut),
              dict(Counter(r['contact'] for r in cut)))


def verify(db):
    nodes, edges = proposed()
    for uid, kind, props in nodes:
        if db.execute('SELECT kind,properties FROM nodes WHERE id=?', (uid,)).fetchone() != (kind, props):
            raise ValueError('Review live record ' + uid)
    # Preserves repeated edges and permits additional evidence in later releases.
    if Counter(edges) - Counter(db.execute('SELECT src,dst,kind,properties FROM edges')):
        raise ValueError('Review live context edges')


if __name__ == '__main__':
    verify(load())
    compare()
