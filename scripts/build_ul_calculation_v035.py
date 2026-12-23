"""Build advanced NR UL radio calculation fixtures, retaining exact v0.33 targets."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v035 import TARGETS,FIELDS,DEFS,GROUPS,CALC_PREFIX

from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v035'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-ul-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-ul-band-a',
       'measurement_context_token':'synthetic-ul-payload-context-a','direction':'UL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-ul-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_ul_calculation_v034.py'))
CRITERIA={**PREVIOUS['CRITERIA'],
 'srs_poor_floor':.2,'srs_prediction_error_db':3,'channel_variation_increase':.2,'estimate_age_gap_ms':10,
 'reference_disparity_db':4,'cohort_backlog_tolerance':.1,'spatial_min_sinr_db':5,'repetition_share_floor':.2,
 'timing_uncertainty_max_us':.5,'timing_loss_excess':.15,'bwp_width_deficit':.25,'bwp_ceiling_fraction':.9,
 'bwp_margin_min_db':3,'carrier_unavailable_floor':.6,'carrier_contribution_ratio_max':.1,
 'reference_carrier_share_floor':.2,'device_gap_portion_floor':.5,
}
FIELD_DEFS={k:{**PREVIOUS['FIELD_DEFS'].get(k,{}),**DEFS.get(k,{})} for k in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for group,codes in GROUPS.items():
    SEMANTICS.update({group+'_context':'Exact independently qualified UL observation population and measurement/comparator semantics for '+group+'.',
                      group+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+group+'.',
                      group+'_complete':'Complete independent matched qualified UL observation for '+group+'; actual identity and outcome completeness resolved upstream.'})
SCENARIOS=('srs-quality','channel-aging','pathloss-reference','ul-rank-low','pusch-repetition','timing-alignment',
           'narrow-ul-bwp','ul-ca-inactive','ul-ca-unsupported','device-capability','normal','incomplete')
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
                    EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v035.normalization','version':'0.8.0',
              'title':'Invented normalized UL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.ul.calculation.overlay.v035',
             'version':'0.8.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-ul-calculation-demo-v035',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.8.0'},'context':CTX,'requests':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.ul.calculation.definition.v035',
                'version':'0.8.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.ul.illustrative.criteria.v035','version':'0.8.0','values':CRITERIA},
                'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.8.0'},
            'locator':'invented UL normalization fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('rsrp','ms_samples','integer_vector','bounded_numeric_vector','fraction_samples','binary_vector') else 'aggregate',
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v035-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('sound','beam','cap','sync','harq'):continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z','trace_token':'synthetic-v035-'+scenario+'-'+code+'-trace','records':[]}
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
    srs=case('srs-quality');age=case('channel-aging');ref=case('pathloss-reference');rank=case('ul-rank-low')
    repeat=case('pusch-repetition');timing=case('timing-alignment');bwp=case('narrow-ul-bwp');inactive=case('ul-ca-inactive')
    unsupported=case('ul-ca-unsupported');device=case('device-capability')
    impaired=cur and scenario!='normal'
    r=PREVIOUS['records']('normal',phase,i)
    for code in FIELDS:r.setdefault(code,{})
    token=lambda x:'synthetic-v035-'+x
    six=lambda x:[x]*6
    for group,codes in GROUPS.items():
        for code in codes:r[code].update({group+'_context':token(group+'-ul-scope'),group+'_lineage':token(group+'-'+phase+'-'+str(i)),group+'_complete':True})
    if impaired:r['rate']['unique_payload_bytes']=750000000
    if age:r['harq'].update(first_attempts=100,first_crc_ok=70,first_crc_fail=25,first_dtx=5,first_unresolved=0)
    width=50 if bwp or device else 100
    supported_width=50 if device else 100
    r['conf'].update(srs_expected_occasions=100,srs_expected_applicable=True,
        ref_selected_identity=token('reference-a'),ref_selection_authorized=True,
        ref_before_identity=token('reference-b'),ref_after_identity=token('reference-a'),ref_switch_qualified=True,
        rep_config_applicable=True,rep_eligible_payloads=100,timing_error_limit_us=2,timing_context_valid=True,
        bwp_intended_prbs=six(supported_width),bwp_configured_active_prbs=six(width),bwp_config_applicable=True,
        ca_expected_carrier=token('carrier-b'),ca_carrier_intended=not unsupported,
        contrib_expected_carrier=token('carrier-b'),contrib_intended=not unsupported,
        ca_reference_expected_combination=token('combo-ab'),ca_reference_depends_on_combo=True,
        device_feature_definition=token('features-prbs-layers-qm-support'),device_reference_requirements=[100,2,6,1],device_reference_qualified=True)
    r['sound'].update(srs_expected_occasions=100,srs_usable_occasions=60 if srs else 98,srs_degraded_occasions=20 if srs else 1,
        srs_confirmed_missing=20 if srs else 1,srs_unresolved_occasions=0,srs_predicted_pusch_sinr_db=six(14 if srs else 10),srs_prediction_valid=True,
        variation_similarity=six(.5 if age else .95),variation_lag_ms=5,
        age_early_ms=six(2),age_late_ms=six(20),age_early_pred_sinr_db=six(10),age_late_pred_sinr_db=six(10),
        age_applied_estimate_known=True,spatial_candidate_layers=six(2),spatial_channel_qualified=True)
    r['rf'].update(srs_actual_pusch_sinr_db=six(5 if srs else 10),variation_similarity=six(.5 if age else .95),variation_lag_ms=5,
        age_early_rx_sinr_db=six(10),age_late_rx_sinr_db=six(4 if age else 10),
        ref_serving_loss_change_db=six(0),ref_serving_link_qualified=True,ref_before_sinr_db=six(10),ref_after_sinr_db=six(4 if ref else 10),
        spatial_min_layer_sinr_db=six(12),spatial_current_layers=six(1 if rank else 2),bwp_ceiling_sinr_db=six(12),
        device_supported_sinr_db=six(10),device_lacking_sinr_db=six(10))
    r['sched'].update(srs_prediction_occasions=6,age_early_first=7,age_late_first=7,age_resources_matched=True,
        layers_actual=six(1 if rank else 2),layers_viable=six(2),rep_eligible_payloads=100,rep_repeated_payloads=50 if repeat else 10,
        rep_observed_occasions=100 if repeat else 20,rep_cost_total=10000,
        timing_normal_issued=100,timing_abnormal_issued=100,timing_grant_context_matched=True,
        bwp_actual_prbs=six(width),bwp_ceiling_available_prbs=six(width),bwp_ceiling_allocated_prbs=six(48 if bwp else int(width*.6)),
        ca_state_carrier=token('carrier-b'),ca_state_eligible_seconds=300,ca_state_unavailable_seconds=270 if inactive or unsupported else 15,
        contrib_carrier=token('carrier-b'),contrib_eligible_seconds=300)
    r['harq'].update(age_early_ok=5,age_early_fail=1,age_early_dtx=1,age_early_unresolved=0,
        age_late_ok=3 if age else 5,age_late_fail=3 if age else 1,age_late_dtx=1,age_late_unresolved=0,
        rep_repeated_payloads=50 if repeat else 10,rep_observed_occasions=100 if repeat else 20,rep_unresolved_occasions=0,
        rep_cost_new=5400 if repeat else 8100,rep_cost_retx=600 if repeat else 900,
        rep_cost_repetition=4000 if repeat else 1000,rep_cost_other=0,rep_cost_unresolved=0,
        timing_normal_ok=95,timing_normal_fail=3,timing_normal_missing=2,timing_normal_unresolved=0,
        timing_abnormal_ok=60 if timing else 95,timing_abnormal_fail=25 if timing else 3,
        timing_abnormal_missing=15 if timing else 2,timing_abnormal_unresolved=0)
    r['power'].update(ref_selected_identity=token('reference-a'),ref_selected_loss_change_db=six(8 if ref else 0),
        ref_before_residual_db=six(0),ref_after_residual_db=six(-6 if ref else 0),bwp_ceiling_margin_db=six(6))
    r['demand'].update(ref_before_backlog_fraction=six(.9),ref_after_backlog_fraction=six(.9),bwp_ceiling_backlogged=True,
        contrib_eligible_seconds=300,contrib_backlogged_seconds=270,device_supported_seconds=300,device_supported_backlog_seconds=270,
        device_lacking_seconds=300,device_lacking_backlog_seconds=270)
    r['interf'].update(ref_before_interference_dbm=six(-100),ref_after_interference_dbm=six(-100))
    r['cap'].update(layers_supported=six(2),spatial_supported_layers=six(2),bwp_supported_prbs=six(supported_width),
        ca_state_carrier=token('carrier-b'),ca_state_supported=not unsupported,ca_requested_combo=token('combo-ab'),
        ca_capability_known=True,ca_combination_supported=not unsupported,ca_ref_combo=token('combo-ab'),ca_ref_supported=True,
        ca_ref_affected_supported=not unsupported,device_feature_definition=token('features-prbs-layers-qm-support'),
        device_actual_features=[50 if device else 100,2,6,1],device_capability_known=True,device_cohort_feature_matched=True)
    r['beam'].update(spatial_beam_matched=True)
    r['ctrl'].update(timing_expired=six(0),timing_state_qualified=True,timing_normal_issued=100,timing_abnormal_issued=100)
    r['sync'].update(timing_error_us=six(5 if timing else .5),timing_uncertainty_us=.1,
        timing_normal_issued=100,timing_abnormal_issued=100,timing_strata_qualified=True)
    r['rate'].update(rep_cost_useful_bytes=600000 if repeat else 900000,
        contrib_bytes=0 if inactive or unsupported else 300000000,contrib_expected_bps=8000000,contrib_eligible_seconds=300,
        ca_ref_extra_bytes=600000000,ca_ref_total_bytes=1500000000,ca_ref_seconds=300,
        device_supported_bytes=1500000000 if device or not impaired else 750000000,device_supported_seconds=300,
        device_lacking_bytes=750000000 if impaired else 1500000000,device_lacking_seconds=300)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic UL fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic UL spatial/connectivity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()
