"""Build advanced NR UL radio calculation fixtures, retaining exact v0.33 targets."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v034 import TARGETS,FIELDS,DEFS,GROUPS,CALC_PREFIX
from aiku.calculation_v033 import FIELD_DEFS as OLD_DEFS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v034'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-ul-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-ul-band-a',
       'measurement_context_token':'synthetic-ul-payload-context-a','direction':'UL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-ul-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_ul_calculation_v033.py'))
CRITERIA={**PREVIOUS['CRITERIA'],
 'pathloss_increase_db':5,'power_residual_db':3,'power_alignment_r2':.64,'max_reduction_db':3,
 'concurrent_share_floor':.25,'mcs_index_margin':2,'mcs_density_margin':.15,
 'retx_context_stability':.05,'bler_normal_floor_max':.1,'bler_stability_max':.05,
 'symbol_deficit':.25,'symbol_efficiency_stability':.1,
 'crosslink_uncertainty_us':2,'crosslink_overlap_floor':.2,
 'phr_change_uncertainty_ms':2,'phr_disagreement_db':4,
}
FIELD_DEFS={k:{**OLD_DEFS.get(k,{}),**DEFS.get(k,{})} for k in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for group,codes in GROUPS.items():
    SEMANTICS.update({group+'_context':'Exact independently qualified matched UL observation population and measurement/comparator semantics for '+group+'.',
                      group+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+group+'.',
                      group+'_complete':'Complete independent matched qualified UL observation for '+group+'; sample identity, pair order and exposure accounting resolved upstream.'})
SCENARIOS=('high-pathloss','power-control-bias','power-backoff','power-sharing','aggressive-mcs','conservative-mcs',
           'ul-slot-scarcity','crosslink','power-headroom-stale','normal','incomplete')
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
                    EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v034.normalization','version':'0.7.0',
              'title':'Invented normalized UL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.ul.calculation.overlay.v034',
             'version':'0.7.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-ul-calculation-demo-v034',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.7.0'},'context':CTX,'requests':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.ul.calculation.definition.v034',
                'version':'0.7.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.ul.illustrative.criteria.v034','version':'0.7.0','values':CRITERIA},
                'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.7.0'},
            'locator':'invented UL normalization fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('rsrp','ms_samples','integer_vector','bounded_numeric_vector') else 'aggregate',
              'unit':spec[0],'semantics':FIELD_DEFS.get(code,{}).get(field,('', '',SEMANTICS.get(field)))[2]} for field,spec in FIELDS[code].items()],
            'normalization_notes':'Fabricated prequalified UL records, not native vendor counters, physical queries or operator policy.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
                          'route_digest':_digest(route),'predicate_digest':_digest(predicate),
                          'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
            'route':route,'harness_recipe':pin})
        request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'scope':SCOPE})
    definition['overlay_digest']=_digest(overlay)
    plan=compile_plan(overlay,request,packs,routes)
    outputs={'definition.json':definition,'overlay.json':overlay,'request.json':request};summary={}
    for scenario in SCENARIOS:
        snapshot=make_snapshot(scenario,plan,definition)
        report=calculate_evidence(definition,snapshot,overlay,request,packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
                           'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
                           'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary
    return outputs

def make_snapshot(scenario,plan,definition):
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v034-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('power','sync','spatial','harq','interf'):continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z','trace_token':'synthetic-v034-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',SCOPE['window_start']),('baseline',SCOPE['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code]
                assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),
                    'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified',
                    'values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    cur=phase=='current'
    case=lambda label:cur and scenario==label
    path=case('high-pathloss');bias=case('power-control-bias');backoff=case('power-backoff');sharing=case('power-sharing')
    aggressive=case('aggressive-mcs');conservative=case('conservative-mcs');scarce=case('ul-slot-scarcity')
    cross=case('crosslink');stale=case('power-headroom-stale')
    r=PREVIOUS['records']('normal',phase,i)
    for code in FIELDS:r.setdefault(code,{})
    token=lambda x:'synthetic-v034-'+x
    six=lambda x:[x]*6
    # Distinct independently qualified matched observations per bin, fictional values.
    for group,codes in GROUPS.items():
        for code in codes:
            r[code].update({group+'_context':token(group+'-ul-scope'),group+'_lineage':token(group+'-'+phase+'-'+str(i)),
                            group+'_complete':True})
    if cur and scenario!='normal':r['rate']['unique_payload_bytes']=750000000
    if path or cross or bias:r['rf']['rx_sinr_db']=six(1)
    if aggressive:r['harq'].update(first_attempts=100,first_crc_ok=70,first_crc_fail=25,first_dtx=5,first_unresolved=0)
    if backoff or sharing:r['power'].update(phr_db=six(1),phr_tx_dbm=six(17.5),phr_ceiling_dbm=six(18),tx_dbm=six(17.5),tx_ceiling_dbm=six(18))
    # Normal cases have small but complete nonzero overlap and comparison support.
    actual=[8,9,10,11,12,13] if bias else six(18)
    expected=six(18);sinr=[0,1,2,3,4,5] if bias else six(10)
    r['power'].update(linkbudget_tx_dbm=six(18),spatial_tx_dbm=six(18),
        residual_actual_dbm=actual,residual_ceiling_dbm=six(18 if backoff or sharing else 23),
        alignment_actual_dbm=actual,alignment_expected_dbm=expected,
        max_nominal_dbm=six(23),max_effective_dbm=six(18 if backoff or sharing else 23),max_authorized=True,
        backoff_nominal_dbm=six(23),backoff_effective_dbm=six(18 if backoff else 23),backoff_other_limits_excluded=True,
        concurrent_eligible=100,concurrent_overlap=50 if sharing else 10,
        leg_overlap_tx_dbm=six(16 if sharing else 20),leg_nonoverlap_tx_dbm=six(20),leg_overlap_actual=True,
        stale_phr_report_age_ms=six(100 if stale else 10),stale_phr_context_applicable=True,
        phr_pair_old_db=six(10),phr_pair_new_db=six(1 if stale else 10),
        phr_pair_old_age_ms=six(100 if stale else 30),phr_pair_new_age_ms=six(5),phr_pair_valid=True)
    r['rf'].update(linkbudget_rx_dbm=six(-90 if path else -80),spatial_rx_dbm=six(-90 if path else -80),
        alignment_sinr_db=sinr,alignment_expected_sinr_db=six(10),mcs_high_quality_matched=True,scarcity_sinr_db=six(10))
    r['spatial'].update(linkbudget_matched=True,spatial_loss_matched=True)
    r['interf'].update(spatial_loss_interference_dbm=six(-104),alignment_interference_dbm=six(-104),alignment_expected_interference_dbm=six(-104),
        crosslink_victim_ul=1000,crosslink_overlap=400 if cross else 20,
        pattern_overlap_dbm=six(-84 if cross else -104),pattern_nonoverlap_dbm=six(-104))
    r['conf'].update(residual_expected_dbm=expected,residual_expectation_approved=True,
        backoff_min_db=six(4),backoff_max_db=six(6),backoff_regime_applicable=backoff,
        mcs_high_table=token('ul-mcs-table'),mcs_high_max_index=six(18),mcs_high_max_efficiency=six(100),
        mcs_low_table=token('ul-mcs-table'),mcs_low_min_index=six(12),mcs_low_min_efficiency=six(80),
        slot_expected_symbols=800,slot_candidate_symbols=1000)
    r['cap'].update(backoff_supported_profile=True,mcs_low_supported=True)
    r['sched'].update(spatial_loss_prbs=20,residual_occasions=6,alignment_occasions=6,concurrent_eligible=100,
        concurrent_overlap=50 if sharing else 10,
        mcs_high_table=token('ul-mcs-table'),mcs_high_actual_index=six(24 if aggressive else 7 if conservative else 16),
        mcs_high_tbs_bits=six(14000 if aggressive else 5000 if conservative else 9000),mcs_high_resource=six(100),
        mcs_low_table=token('ul-mcs-table'),mcs_low_actual_index=six(24 if aggressive else 7 if conservative else 16),
        mcs_low_tbs_bits=six(14000 if aggressive else 5000 if conservative else 9000),mcs_low_resource=six(100),
        format_comparators_qualified=True,format_high_first=100,format_alt_first=100,payload_resource_total=10000,
        slot_actual_symbols=400 if scarce else 800,slot_candidate_symbols=1000,
        scarcity_symbols=400 if scarce else 800,scarcity_prbs=100,
        crosslink_victim_ul=1000,crosslink_overlap=400 if cross else 20,
        pattern_overlap_count=6,pattern_nonoverlap_count=6,
        stale_phr_change_age_ms=six(20 if stale else 100),stale_phr_change_observed=stale)
    r['harq'].update(format_high_ok=70 if aggressive else 90,format_high_fail=25 if aggressive else 5,
        format_high_dtx=5,format_high_unresolved=0,format_alt_ok=90,format_alt_fail=5,format_alt_dtx=5,format_alt_unresolved=0,
        payload_resource_new=8000,payload_resource_retx=1000,payload_resource_repetition=500,payload_resource_other=500,payload_resource_unresolved=0)
    r['rate'].update(leg_overlap_bytes=5000000 if sharing else 10000000,leg_overlap_seconds=10,
        leg_nonoverlap_bytes=10000000,leg_nonoverlap_seconds=10,payload_resource_bytes=500000 if conservative else 1000000,
        scarcity_bytes=750000000 if scarce else 1500000000,scarcity_seconds=300)
    r['demand'].update(scarcity_seconds=300,scarcity_backlogged_seconds=270)
    r['paths'].update(leg_effective_matched=True)
    r['sync'].update(crosslink_clock_uncertainty_us=1,crosslink_alignment_verified=True)
    r['topo'].update(crosslink_coupling_plausible=True)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name
        # Snapshot bulk records are compact to avoid duplicating whitespace;
        # definition/overlay/request/summary remain human-readable.
        rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic UL fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic advanced UL calculation fixtures reproducible:',len(outputs))

if __name__=='__main__':main()
