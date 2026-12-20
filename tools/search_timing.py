"""Generate SQL for a one-transaction comparison in a disposable Neon branch."""
import numpy as np
from pathlib import Path
import argparse

def statements(path,force=False):
    with np.load(path,allow_pickle=False) as a:
        d=a['passages']
        q=a['questions']
    assert d.shape==(393,384) and q.shape==(24,384)
    yield "SET LOCAL statement_timeout='60s'"
    yield "CREATE EXTENSION IF NOT EXISTS vector"
    yield "CREATE TEMP TABLE docs154 (id int primary key, v vector(384)) ON COMMIT DROP"
    yield "CREATE TEMP TABLE qs154 (id int primary key, v vector(384)) ON COMMIT DROP"
    for name,arr in [('docs154',d),('qs154',q)]:
        for i in range(0,len(arr),18):
            block=arr[i:i+18]
            assert np.isfinite(block).all()
            rows=[f"({j},'["+",".join(f'{n:.6f}' for n in vec)+"]')" for j,vec in enumerate(block,i)]
            yield "INSERT INTO "+name+" VALUES "+",".join(rows)
    yield "ANALYZE docs154"
    yield "CREATE TEMP TABLE ann154 ON COMMIT DROP AS SELECT * FROM docs154"
    yield "CREATE INDEX ann154_vec ON ann154 USING hnsw (v vector_cosine_ops)"
    yield "ANALYZE ann154"
    if force:
        yield "SET LOCAL jit=off"
        yield "SET LOCAL enable_seqscan=off"
    yield "EXPLAIN (COSTS OFF) SELECT id FROM docs154 ORDER BY v <=> (SELECT v FROM qs154 WHERE id=0) LIMIT 5"
    yield "EXPLAIN (COSTS OFF) SELECT id FROM ann154 ORDER BY v <=> (SELECT v FROM qs154 WHERE id=0) LIMIT 5"
    yield "CREATE TEMP TABLE trials154 (id int, r int, ann bool, ms float, hits int[]) ON COMMIT DROP"
    yield """DO $block$
DECLARE item record; matches int[]; started timestamptz; elapsed float;
BEGIN
 FOR item IN SELECT r,q.id,q.v,a FROM generate_series(0,10) r CROSS JOIN qs154 q
             CROSS JOIN (VALUES (true),(false)) flag(a) ORDER BY r,q.id,a<>(r%2=1) LOOP
   started:=clock_timestamp();
   IF item.a THEN
     matches := ARRAY(SELECT id FROM ann154 ORDER BY v <=> item.v LIMIT 5);
   ELSE
     matches := ARRAY(SELECT id FROM docs154 ORDER BY v <=> item.v LIMIT 5);
   END IF;
   elapsed:=extract(epoch from clock_timestamp()-started)*1000;
   INSERT INTO trials154 VALUES (item.id,item.r,item.a,elapsed,matches);
 END LOOP;
END $block$"""
    yield """SELECT ann, count(*) AS queries,
      percentile_cont(.5) within group(order by ms) AS median_ms,
      percentile_cont(.95) within group(order by ms) AS p95_ms
      FROM trials154 where r>0 group by 1 order by 1"""
    yield """SELECT e.id,e.hits as exact,a.hits as approximate,
      (select count(*) from unnest(e.hits) x where x=any(a.hits)) as shared
      FROM trials154 e join trials154 a using (id,r) WHERE e.r=1 and not e.ann and a.ann ORDER BY 1"""
    yield """SELECT current_setting('hnsw.ef_search',true) ef,
      (select extversion from pg_extension where extname='vector') version,
      pg_total_relation_size('docs154') AS exact_bytes,pg_relation_size('ann154_vec') AS index_bytes"""

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vectors',type=Path)
    parser.add_argument('--force',action='store_true',help='Discourage sequential scans')
    args=parser.parse_args()
    print('BEGIN;')
    for q in statements(args.vectors,args.force):
        print(q+';')
    print('ROLLBACK;')
