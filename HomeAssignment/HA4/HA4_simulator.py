#!/usr/bin/env python3
"""HA4 metaphor-coherence simulator. Python 3.10+, standard library only.

Usage:
  python HA4_simulator.py                    # validate and print scores
  python HA4_simulator.py --export-csv DIR   # export normalized input and result CSVs
  python HA4_simulator.py --lookup           # refresh live ImageSchemaNet and FrameNet records (overwrites stored lookup results)
  python HA4_simulator.py --require-live-lookups  # fail unless lookups return usable records
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re, sys, time, urllib.parse, urllib.request, urllib.error, xml.etree.ElementTree as ET
from pathlib import Path

HERE=Path(__file__).resolve().parent
DATA_PATH=HERE/'HA4_input_data.json'
PAPER='https://doi.org/10.3233/SW-223084'
ENDPOINT='http://etna.istc.cnr.it/framester2/sparql'
FN_LU_INDEX='https://berkeleyfn.framenetbr.ufjf.br/fnReports/data/luIndex.xml'

def load_data(path=DATA_PATH):
    with path.open(encoding='utf-8') as f: return json.load(f)
def ratio(n,d): return None if d==0 else n/d
def fmt(v): return 'undefined' if v is None else f'{v:.4f}'
def score_case(c, profiles):
    s=c['source_graph']['edges']; te={e['edge_id']:e for e in c['target_graph']['edges'] if e.get('scope','in_scope')=='in_scope'}
    preserved=[d for d in c['edge_decisions'] if d['status']=='preserved']
    conflicts=[d for d in c['edge_decisions'] if d['status']=='conflicted']
    omitted=[d for d in c['edge_decisions'] if d['status']=='omitted']
    covered={d['target_edge_id'] for d in preserved}&set(te)
    p=ratio(len(preserved),len(s)); cov=ratio(len(covered),len(te)); nc=ratio(len(preserved),len(preserved)+len(conflicts))
    bm={m['target_node'] for m in c['node_mappings']}; b=ratio(len(bm),len(c['target_graph']['nodes']))
    out={'case_id':c['case_id'],'case_name':c['case_name'],'case_type':c['case_type'],'source_domain':c['source_domain'],'target_domain':c['target_domain'],'expression':c['expression'],'context':c['context'],
         'P_numerator':len(preserved),'P_denominator':len(s),'P':fmt(p),'Cov_numerator':len(covered),'Cov_denominator':len(te),'Cov':fmt(cov),
         'NC_numerator':len(preserved),'NC_denominator':len(preserved)+len(conflicts),'NC':fmt(nc),'B_numerator':len(bm),'B_denominator':len(c['target_graph']['nodes']),'B':fmt(b),
         'preserved':len(preserved),'omitted':len(omitted),'conflicted':len(conflicts)}
    for w in profiles:
        h=None if None in (p,cov,nc) else w['alpha']*p+w['beta']*cov+w['gamma']*nc
        out['H_'+w['profile']]=fmt(h)
    return out

def validate(data):
    cases=data['cases']; ids={c['case_id'] for c in cases}
    if len(cases)<12 or len(ids)!=len(cases): raise ValueError('Need >=12 cases with unique IDs.')
    for c in cases:
        for side in ('source_graph','target_graph'):
            g=c[side]; ns={n['node_id'] for n in g['nodes']}
            if not 5<=len(ns)<=8: raise ValueError(f"{c['case_id']} {side}: expected 5-8 nodes, got {len(ns)}")
            if not 4<=len(g['edges'])<=8: raise ValueError(f"{c['case_id']} {side}: expected 4-8 edges, got {len(g['edges'])}")
            if len(ns)!=len(g['nodes']): raise ValueError(f"{c['case_id']} {side}: duplicate node IDs")
            if len({e['edge_id'] for e in g['edges']})!=len(g['edges']): raise ValueError(f"{c['case_id']} {side}: duplicate edge IDs")
            for e in g['edges']:
                if e['source_node'] not in ns or e['target_node'] not in ns: raise ValueError(f"{c['case_id']} {side}: dangling edge {e['edge_id']}")
                if not all(e.get(k) for k in ('relation','evidence','provenance')): raise ValueError(f"{c['case_id']} {side}: missing edge evidence/provenance")
        sm={m['source_node'] for m in c['node_mappings']}; tm={m['target_node'] for m in c['node_mappings']}
        sn={n['node_id'] for n in c['source_graph']['nodes']}; tn={n['node_id'] for n in c['target_graph']['nodes']}
        if not c['node_mappings'] or not sm<=sn or not tm<=tn: raise ValueError(f"{c['case_id']}: invalid node mappings")
        for m in c['node_mappings']:
            if not all(m.get(k) for k in ('rationale','context_span','source','annotator')) or m.get('confidence') not in (1,2,3):
                raise ValueError(f"{c['case_id']}: mapping needs rationale, context, source, confidence 1-3 and annotator/review status")
        dec={d['source_edge_id']:d for d in c['edge_decisions']}; sed={e['edge_id']:e for e in c['source_graph']['edges']}; ted={e['edge_id']:e for e in c['target_graph']['edges']}
        if len(dec)!=len(sed) or set(dec)!=set(sed): raise ValueError(f"{c['case_id']}: every source edge must have exactly one decision")
        pairs={(m['source_node'],m['target_node']) for m in c['node_mappings']}
        for sid,d in dec.items():
            if d['status'] not in {'preserved','omitted','conflicted','extended'}: raise ValueError(f"{c['case_id']} {sid}: invalid status")
            if d['status']=='omitted':
                if d.get('target_edge_id'): raise ValueError(f"{sid}: omitted edge must not point to a target edge")
            elif d.get('target_edge_id') not in ted: raise ValueError(f"{sid}: status {d['status']} requires a real target edge")
            if d['status']=='preserved':
                se=sed[sid]; te=ted[d['target_edge_id']]
                if (se['source_node'],te['source_node']) not in pairs or (se['target_node'],te['target_node']) not in pairs: raise ValueError(f"{sid}: preserved edge endpoints do not align with mappings")
            if not all(d.get(k) for k in ('rationale','evidence','provenance')): raise ValueError(f"{c['case_id']} {sid}: decision needs rationale, evidence and provenance")
    for w in data['weight_profiles']:
        if abs(w['alpha']+w['beta']+w['gamma']-1)>1e-9 or min(w['alpha'],w['beta'],w['gamma'])<0: raise ValueError('Weights must be nonnegative and sum to one.')
    ex=data['exit_ticket']; en={n['node_id'] for n in ex['nodes']}
    if not 5<=len(en)<=8 or not 4<=len(ex['edges'])<=8: raise ValueError('Exit Ticket graph must have 5-8 nodes and 4-8 edges.')
    for e in ex['edges']:
        if e['source_node'] not in en or e['target_node'] not in en: raise ValueError(f"Exit Ticket dangling edge {e['edge_id']}")
    return True

def _rows(data):
    cases=[]; sn=[]; se=[]; tn=[]; te=[]; maps=[]; tests=[]
    for c in data['cases']:
        cases.append({k:c[k] for k in ('case_id','case_name','expression','context','source_domain','target_domain','case_type','qualitative_note','intended_inference')})
        for n in c['source_graph']['nodes']: sn.append({'case_id':c['case_id'],**n})
        for e in c['source_graph']['edges']: se.append({'case_id':c['case_id'],**e})
        for n in c['target_graph']['nodes']: tn.append({'case_id':c['case_id'],**n})
        for e in c['target_graph']['edges']:
            status=next((d['status'] for d in c['edge_decisions'] if d.get('target_edge_id')==e['edge_id']), 'extended_or_uncovered')
            te.append({'case_id':c['case_id'],**e,'coverage_status':status})
        for m in c['node_mappings']: maps.append({'case_id':c['case_id'],**m})
        for d in c['edge_decisions']: tests.append({'case_id':c['case_id'],**d})
    weights=data['weight_profiles']
    exn=data['exit_ticket']['nodes']; exe=data['exit_ticket']['edges']
    audit=[]
    for c in data['cases']:
        audit.append({'case_id':c['case_id'],'node_count':len(c['target_graph']['nodes']),'edge_count':len(c['target_graph']['edges']),
                      'valid_size':5<=len(c['target_graph']['nodes'])<=8 and 4<=len(c['target_graph']['edges'])<=8,
                      'has_evidence_and_provenance':all(e.get('evidence') and e.get('provenance') for e in c['target_graph']['edges'])})
    return {'cases.csv':cases,'source_nodes.csv':sn,'source_edges.csv':se,'target_nodes.csv':tn,'target_edges.csv':te,'target_graph_audit.csv':audit,'mappings.csv':maps,'edge_tests.csv':tests,'weight_profiles.csv':weights,'exit_ticket_source_nodes.csv':exn,'exit_ticket_source_edges.csv':exe}

def write_csv(path, rows):
    if not rows: raise ValueError(f'Refusing to write empty CSV: {path}')
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),extrasaction='ignore',lineterminator='\n'); w.writeheader(); w.writerows(rows)

def export_csv(data, outdir):
    outdir.mkdir(parents=True,exist_ok=True)
    for name,rows in _rows(data).items(): write_csv(outdir/name,rows)
    scores=[score_case(c,data['weight_profiles']) for c in data['cases']]
    trace=[]
    for c in data['cases']:
        td={d['source_edge_id']:d for d in c['edge_decisions']}; tmap={e['edge_id']:e for e in c['target_graph']['edges']}
        for e in c['source_graph']['edges']:
            d=td[e['edge_id']]; t=tmap.get(d.get('target_edge_id'))
            trace.append({'case_id':c['case_id'],'source_edge_id':e['edge_id'],'target_edge_id':d.get('target_edge_id',''),'status':d['status'],'rationale':d['rationale'],'evidence':d['evidence'],'provenance':d['provenance']})
    results_dir=HERE/'results'
    results_dir.mkdir(parents=True,exist_ok=True)
    write_csv(results_dir/'case_scores.csv',scores); write_csv(results_dir/'edge_level_trace.csv',trace)
    summary=['Cases evaluated: '+str(len(scores)),
             'P = preserved selected source edges / selected source edges.',
             'Cov = unique in-scope target edges covered by preserved relations / target edges in scope.',
             'NC = preserved correspondences / (preserved + conflicted correspondences); omissions excluded.',
             'H = alpha * P + beta * Cov + gamma * NC.',
             'B = unique mapped target nodes / target nodes (relation-blind baseline).',
             'Zero denominators are reported as undefined.']
    summary += [f"{r['case_id']} {r['case_name']}: P={r['P']}, Cov={r['Cov']}, NC={r['NC']}, B={r['B']}, H_balanced={r['H_balanced']}" for r in scores]
    (results_dir/'run_summary.txt').write_text('\n'.join(summary)+'\n',encoding='utf-8')
    return scores

def _http_get(url, timeout=30):
    req=urllib.request.Request(url,headers={'User-Agent':'HA4-Metaphor-Coherence-Simulator/1.0','Accept':'application/sparql-results+json, application/xml, text/xml;q=0.9, */*;q=0.8'})
    with urllib.request.urlopen(req,timeout=timeout) as r: return r.status, r.headers.get('Content-Type',''), r.read(8_000_000)

def parse_framenet_lu_index(body, content_type='application/xml'):
    """Parse an actual FrameNet LU index, rejecting HTTP-200 HTML error shells."""
    if 'xml' not in content_type.lower():
        raise ValueError(f'Unexpected FrameNet content type: {content_type or "(missing)"}')
    root=ET.fromstring(body)
    records=[]
    for elem in root.iter():
        if elem.tag.rsplit('}',1)[-1].lower() not in {'lu','lexunit','lexicalunit'}:
            continue
        attrs={str(k).lower():v for k,v in elem.attrib.items()}
        if attrs.get('name'):
            records.append({'id':attrs.get('id',''),'name':attrs['name'],'pos':attrs.get('pos',''),
                            'frame':attrs.get('frame',''),'total_annotated':attrs.get('totalannotated',attrs.get('total_annotated','')),
                            'status':attrs.get('status','')})
    if not records:
        raise ValueError('FrameNet response parsed as XML but contained no lexical-unit records')
    return records

def match_framenet_lus(records, terms):
    terms={str(t).strip().lower().replace(' ','_') for t in terms if str(t).strip()}
    return [lu for lu in records if (lemma:=lu['name'].lower().rsplit('.',1)[0].replace(' ','_')) in terms or any(lemma.startswith(t+'_') for t in terms)]

def run_live_lookups(data, include_imageschemas=True):
    """Query ImageSchemaNet per case and parse real FrameNet LU index records."""
    results=[] if include_imageschemas else [r for r in data.get('resource_lookup',{}).get('results',[]) if r.get('resource')=='ImageSchemaNet / Framester']
    now=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
    isn_ok=False
    fn_ok=False
    is_prop='http://www.ontologydesignpatterns.org/ont/is/isnet.owl#'

    # Appendix B of the ImageSchemaNet paper documents lexicalSenseActivation
    # and necessarySP as the path from a lexical entity to an image schema.
    for case in data['cases'] if include_imageschemas else []:
        now=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
        terms=sorted({str(t).strip().lower() for t in case.get('resource_query_terms',[]) if str(t).strip()})
        pattern='|'.join(re.escape(t) for t in terms)
        query=(
            'SELECT DISTINCT ?entity ?imageSchema ?sp WHERE { '
            f'?entity <{is_prop}lexicalSenseActivation> ?sp . '
            f'?sp ^<{is_prop}necessarySP> ?imageSchema . '
            f'FILTER(regex(str(?entity), "{pattern}", "i")) '
            '} LIMIT 100'
        )
        url=ENDPOINT+'?query='+urllib.parse.quote(query)+'&format=application%2Fsparql-results%2Bjson'
        status=''; ctype=''
        try:
            status,ctype,body=_http_get(url,timeout=45)
            payload=json.loads(body.decode('utf-8'))
            bindings=payload.get('results',{}).get('bindings',[])
            results.append({
                'id':f"ISN-{case['case_id']}", 'case_id':case['case_id'],
                'resource':'ImageSchemaNet / Framester', 'executed_at':now,
                'status':'success' if bindings else 'success_no_matches',
                'query':query,
                'result_frame':'',
                'result_schema':'; '.join(sorted({b.get('imageSchema',{}).get('value','') for b in bindings if b.get('imageSchema')})),
                'source_url':url, 'http_status':status, 'content_type':ctype,
                'raw_result':json.dumps(bindings,ensure_ascii=False)
            })
        except urllib.error.HTTPError as e:
            error_body=e.read(100000).decode('utf-8','replace')
            results.append({'id':f"ISN-{case['case_id']}",'case_id':case['case_id'],'resource':'ImageSchemaNet / Framester','executed_at':now,'status':'unavailable_or_error','query':query,'result_frame':'','result_schema':'','source_url':url,'http_status':e.code,'content_type':e.headers.get('Content-Type',''),'raw_result':error_body or str(e)})
        except Exception as e:
            results.append({
                'id':f"ISN-{case['case_id']}", 'case_id':case['case_id'],
                'resource':'ImageSchemaNet / Framester', 'executed_at':now,
                'status':'unavailable_or_error','query':query,'result_frame':'','result_schema':'',
                'source_url':url,'http_status':status,'content_type':ctype,'raw_result':repr(e)
            })

    isn_rows=[r for r in results if r['resource']=='ImageSchemaNet / Framester']
    isn_ok=(not include_imageschemas) or (len(isn_rows)==len(data['cases']) and all(r['status'] in {'success','success_no_matches'} for r in isn_rows))

    # FrameNet's public LU index is XML with lu records carrying ID, name,
    # POS and frame attributes (the NLTK reader uses luIndex/lu).
    fn_executed_at=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
    status=''; ctype=''; body=b''
    try:
        status,ctype,body=_http_get(FN_LU_INDEX,timeout=20)
        lu_records=parse_framenet_lu_index(body,ctype)
        fn_ok=True
        for case in data['cases']:
            terms=case.get('resource_query_terms',[])
            hits=match_framenet_lus(lu_records,terms)
            query='Exact LU lemma match for terms: '+' | '.join(terms)
            results.append({
                'id':f"FN-{case['case_id']}", 'case_id':case['case_id'],
                'resource':'FrameNet LU Index', 'executed_at':fn_executed_at,
                'status':'success' if hits else 'success_no_matches',
                'query':query,
                'result_frame':'; '.join(sorted({h['frame'] for h in hits if h['frame']})),
                'result_schema':'', 'source_url':FN_LU_INDEX,
                'http_status':status, 'content_type':ctype,
                'raw_result':json.dumps(hits,ensure_ascii=False)
            })
    except urllib.error.HTTPError as e:
        error_body=e.read(100000).decode('utf-8','replace')
        status=e.code; ctype=e.headers.get('Content-Type',''); body=error_body.encode('utf-8','replace')
        for case in data['cases']:
            results.append({'id':f"FN-{case['case_id']}",'case_id':case['case_id'],'resource':'FrameNet LU Index','executed_at':fn_executed_at,'status':'unavailable_or_error','query':'Exact LU lemma match blocked by index fetch failure; terms: '+' | '.join(case.get('resource_query_terms',[])),'result_frame':'','result_schema':'','source_url':FN_LU_INDEX,'http_status':status,'content_type':ctype,'raw_result':error_body or str(e)})
    except Exception as e:
        for case in data['cases']:
            results.append({
                'id':f"FN-{case['case_id']}", 'case_id':case['case_id'],
                'resource':'FrameNet LU Index', 'executed_at':fn_executed_at,
                'status':'unavailable_or_error',
                'query':'Exact LU lemma match blocked by index fetch failure; terms: '+' | '.join(case.get('resource_query_terms',[])),
                'result_frame':'','result_schema':'','source_url':FN_LU_INDEX,
                'http_status':status,'content_type':ctype,'raw_result':repr(e)
            })

    if body:
        data['resource_lookup']['framenet_raw_evidence']={
            'url':FN_LU_INDEX,'executed_at':fn_executed_at,'http_status':status,'content_type':ctype,
            'sha256':hashlib.sha256(body).hexdigest(),'body_utf8':body.decode('utf-8','replace')
        }

    data['resource_lookup']['last_attempt']=now
    data['resource_lookup']['status']='LIVE_LOOKUP_EXECUTED' if (isn_ok and fn_ok) else 'LIVE_LOOKUP_ATTEMPTED_WITH_ERRORS'
    data['resource_lookup']['results']=results
    with DATA_PATH.open('w',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2)
    write_csv(HERE/'resource_lookup_results.csv',results)
    return results

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--export-csv',metavar='DIR')
    ap.add_argument('--lookup',action='store_true')
    ap.add_argument('--framenet-only',action='store_true',help='Run only the live FrameNet LU index check, preserving prior ImageSchemaNet records.')
    ap.add_argument('--require-live-lookups',action='store_true')
    args=ap.parse_args()
    data=load_data(); validate(data)
    if args.lookup or args.require_live_lookups or args.framenet_only:
        results=run_live_lookups(data,include_imageschemas=not args.framenet_only)
        for r in results: print(f"{r['resource']}: {r['status']} - {r['raw_result'][:300]}")
        if args.require_live_lookups:
            ok={resource:[r for r in results if r['resource']==resource] for resource in ('ImageSchemaNet / Framester','FrameNet LU Index')}
            if not all(len(rows)==len(data['cases']) and all(r['status'] in {'success','success_no_matches'} for r in rows) for rows in ok.values()):
                raise SystemExit('At least one required resource lookup did not return successfully. Do not mark the live-lookup requirement complete.')
    scores=[score_case(c,data['weight_profiles']) for c in data['cases']]
    export_csv(data,HERE/'data')
    print(f"Validated {len(data['cases'])} cases; {sum(len(c['source_graph']['edges']) for c in data['cases'])} source edge decisions.")
    print('case_id | P | Cov | NC | B | H_balanced')
    for s in scores: print(f"{s['case_id']} | {s['P']} | {s['Cov']} | {s['NC']} | {s['B']} | {s['H_balanced']}")
    if args.export_csv: export_csv(data,Path(args.export_csv)); print('CSV inputs/results written to',args.export_csv)
if __name__=='__main__': main()
