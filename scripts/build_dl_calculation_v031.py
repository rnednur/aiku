"""Reproducible synthetic interference, temporal and mobility fixtures."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, CALC_PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v031 import TARGETS, FIELDS, INTERVAL_SOURCES
from aiku.integration import _digest, _key, compile_plan
from aiku.core import _stamp, PackError

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';OUT=EX/'evidence-calculation-v031'
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v030.py'))
CTX=PREVIOUS['CTX']; SCOPE=PREVIOUS['SCOPE']
CRITERIA={**PREVIOUS['CRITERIA'],
    'sinr_median_drop_db':5,'rsrp_stability_limit_db':2,
    'neighbor_corr_abs_min':0.7,'neighbor_load_range_min':0.4,'neighbor_matched_range_max':0.1,
    'tdd_clock_uncertainty_max_us':1,'tdd_opposite_pattern_floor':0.3,'tdd_overlap_impairment_excess':0.25,
    'drx_impairment_excess':0.25,'measurement_gap_impairment_excess':0.25,'ho_interruption_excess':0.25,
    'min_mobility_ue_seconds_per_bin':1000,'ho_rate_increase_per_ue_hour':5,
    'pingpong_window_seconds':60,'pingpong_fraction_increase':0.2,
    'mobility_position_uncertainty_max_m':5,'mobility_speed_uncertainty_max_mps':0.5,
    'mobility_speed_upper_mps':1.5,'mobility_displacement_upper_m':15,'mobility_low_sample_fraction':0.75,
}
SEMANTICS={**PREVIOUS['SEMANTICS'],
    'serving_sinr_db_samples':'Calibrated serving SINR samples in dB for the exact qualified reference-signal type and actual DL measurement context.',
    'serving_rf_compare_qualified':'Independent comparable serving measurement, signal identity and matched RF/device/location stratum attestation.',
    'neighbor_corr_context':'Same plausible cochannel neighbor and victim direction, calibrated metric, UE/location, demand and serving-resource comparator definition.',
    'neighbor_corr_lineage':'Unique ordered same-interval paired observation identity across RF, undesired energy, serving/neighbor load, demand, topology and spatial records.',
    'neighbor_corr_complete':'Source-specific independent complete same-time ordered observation qualification, including spatial matching and alternative load context.',
    'neighbor_serving_sinr_db':'Serving calibrated SINR dB at each qualified paired interval.',
    'neighbor_undesired_dbm':'Calibrated undesired received energy in dBm on the same victim resource and intervals, not desired RSRP.',
    'neighbor_load_fraction':'Actual qualified candidate co-channel neighbor allocation fraction on comparable paired intervals.',
    'serving_load_fraction':'Actual serving eligible resource allocation fractions on paired intervals; verify serving load matched.',
    'neighbor_compare_backlog_fraction':'Qualified target backlogged bearer-time fractions on paired intervals; verify demand matched.',
    'neighbor_cochannel_plausible':'Independently resolved actual neighbor identity, same frequency resources and plausible exposure, not PCI-only or assumed distance.',
    'tdd_context':'Resolved victim carrier and aggressor neighbor, common symbol grid/numerology, overlapping frequency and actual effective DL/UL direction semantics.',
    'tdd_lineage':'Unique per-bin ordered common-symbol observation lineage; no unresolved flexible symbols.',
    'tdd_grid_complete':'Effective resolved directional pattern on qualified common grid; all symbols accounted.',
    'tdd_victim_directions':'Victim effective direction by aligned symbol: 0 known guard/unavailable, 1 DL, 2 UL; never unresolved flexible direction.',
    'tdd_neighbor_directions':'Aggressor neighbor effective direction by aligned symbol with same codes, not merely nominal TDD pattern.',
    'tdd_neighbor_actual_tx':'Actually observed neighbor transmit direction per symbol: 0 known no emission, 1 gNB DL, 2 UE UL; missing capture is not zero.',
    'tdd_victim_dl_observed':'Binary actual eligible victim DL receive observation by symbol, distinct from DL potential opportunity.',
    'tdd_actual_tx_complete':'Independent complete actual aggressor UL/DL emission and victim receive-opportunity association qualification.',
    'tdd_interference_events':'Binary independently measured direction-qualified victim DL interference impairment on observed receive symbols, not inferred from nominal pattern.',
    'tdd_overlap_complete':'Complete calibrated interference classification on the same actual received-symbol lineage.',
    'tdd_grid_qualified':'Resolved same-frequency candidate TDD neighbors and comparable actual common symbol grid.',
    'tdd_alignment_complete':'Independent effective common time-grid alignment and timestamp quality qualification.',
    'tdd_clock_uncertainty_us':'Calibrated relative clock-alignment uncertainty in microseconds; criterion is illustrative, not a timing standard.',
    'drx_configured':'Actual applicable DRX configuration during the matched qualified affected UE intervals.',
    'measurement_gap_context':'Effective UE capability, serving carrier and applicable measurement-gap configuration context.',
    'measurement_gap_config_known':'Explicit complete effective RRC gap configuration coverage; absent capture does not mean no gap.',
    'measurement_gap_configured':'Applicable measurement gap actually configured under the declared effective configuration.',
    'gap_interrupts_serving':'Decoded applicable UE capability implies interruption for this configured concurrent measurement; not universal.',
    'ho_rate_context':'Matched complete eligible mobility UE-time, serving-change definition and population scope.',
    'ho_trace_complete':'Complete actual completed serving-cell changes and matched eligible mobility exposure.',
    'completed_serving_changes':'Distinct completed effective serving-cell changes, excluding attempted or repeated log records.',
    'eligible_mobility_ue_seconds':'Sum of qualified nonoverlapping eligible mobility UE observation seconds within the bin.',
    'pingpong_context':'Same outward change population, actual A-to-B then B-to-A return definition and complete eligible follow-up.',
    'pingpong_lineage':'Unique per-bin cohort of distinct outward changes with qualified follow-up; no repeated outward changes across phases.',
    'pingpong_complete':'Independent complete return follow-up for all eligible actual outward serving changes, including observed non-return.',
    'pingpong_followup_seconds':'Guaranteed complete follow-up horizon in seconds for every eligible outward change.',
    'pingpong_outward_changes':'Distinct eligible completed outward serving-cell changes with full follow-up, subset of completed changes.',
    'pingpong_return_seconds':'Elapsed positive seconds to actual return to previous cell after each outward change; 0 means qualified no-return through complete follow-up, not missing or instantaneous return.',
    'motion_context':'Same affected mobility-event population, fixed motion observation interval and independently qualified speed/displacement definition.',
    'motion_lineage':'Unique per-bin matched actual movement observation lineage associated with mobility event cohort.',
    'motion_complete':'Independent qualified same-UE/time actual movement observation, not inferred from cell identity or signal change.',
    'motion_eligible_count':'Independent count of eligible movement observations for the mobility-event cohort.',
    'motion_speed_mps':'Independently measured physical UE speed in meters per second, not handover frequency.',
    'motion_speed_uncertainty_mps':'Nonnegative qualified speed uncertainty bound in meters per second.',
    'motion_displacement_m':'Independently measured same-UE displacement in meters in the declared fixed observation interval.',
    'motion_displacement_uncertainty_m':'Nonnegative qualified displacement uncertainty bound in meters.',
}
INTERVAL_MEANINGS={
    'drx':('actual DRX non-monitoring versus monitoring among independently matched backlogged eligible opportunities',
           'qualified missed or delayed valid DL grant at those opportunities'),
    'gap':('actual applicable measurement gap versus non-gap in matched serving opportunities excluding unrelated mobility interruptions',
           'joint observed packet-delivery and grant interruption, independently reconciled'),
    'ho':('one distinct actual serving-cell-change event interval versus matched non-event interval',
          'qualified observed packet-delivery interruption aligned to actual serving change')
}
for prefix,(exposure,impairment) in INTERVAL_MEANINGS.items():
    SEMANTICS.update({prefix+'_context':'Matched '+exposure+'.',
        prefix+'_lineage':'Unique ordered same-UE/time exposure and outcome join identity across source families.',
        prefix+'_complete':'Source-specific complete independent effective exposure/outcome qualification; no assumed missing events.',
        prefix+'_eligible':'Total comparable distinct eligible intervals in '+exposure+'.',
        prefix+'_event':'Distinct eligible event-state intervals in '+exposure+'.',
        prefix+'_impaired':'All distinct eligible intervals with '+impairment+'.',
        prefix+'_event_impaired':'Distinct eligible event-state intervals with '+impairment+'.'})
SCENARIOS=('interference','tdd-crosslink','drx-latency','measurement-gap','handover-interruption','pingpong','incomplete')

def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
                    EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v031.normalization','version':'0.4.0',
              'title':'Invented normalized radio DL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.dl.calculation.overlay.v031',
             'version':'0.4.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-dl-calculation-radio-demo',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.4.0'},
             'context':CTX,'requests':[]}
    targets=[]
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.dl.calculation.definition.v031',
                'version':'0.4.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.dl.illustrative.criteria.v031','version':'0.4.0','values':CRITERIA},
                'sources':[],'targets':targets}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.4.0'},
            'locator':'invented interference and temporal fixture fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('hist','rsrp','mcs_hist','mcs_indices','ms_samples','rank_hist','integer_vector','nonnegative_samples','direction_vector','binary_vector','fraction_samples') else 'aggregate',
              'unit':spec[0],'semantics':SEMANTICS[field]} for field,spec in FIELDS[code].items()],
            'normalization_notes':'Fabricated prequalified typed records, not a native vendor or operator mapping.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid]; predicate=next(e for e in unit['evidence'] if e['id']==eid)
        route=routes[uid][eid];pin={'id':CALC_PREFIX+calc,'version':VERSION}
        targets.append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
                        'route_digest':_digest(route),'predicate_digest':_digest(predicate),
                        'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
            'route':route,'harness_recipe':pin})
        request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,
                                    'unit_revision':unit['revision'],'evidence_id':eid,'scope':SCOPE})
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v031-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('interf','sync','mob'):
            continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z',
               'trace_token':'synthetic-v031-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',SCOPE['window_start']),('baseline',SCOPE['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code]
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),
                    'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified',
                    'values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot


def records(scenario,phase,i):
    active=phase=='current'
    interfer=active and scenario in ('interference','incomplete')
    cross=active and scenario=='tdd-crosslink'
    drx=active and scenario=='drx-latency'
    gap=active and scenario=='measurement-gap'
    ho=active and scenario in ('handover-interruption','pingpong')
    ping=active and scenario=='pingpong'
    r=PREVIOUS['records']('normal',phase,i)
    token=lambda label:'synthetic-v031-'+label
    lineage=lambda label:token(label+'-'+phase+'-'+str(i))
    # Serving signal quality falls in both interference cases; stable RSRP
    # alone does not distinguish cross-link from other interference.
    r['rf'].update(serving_sinr_db_samples=[v-(10 if interfer or cross else 0) for v in [13,14,15,15,16,17]],
                   serving_rf_compare_qualified=True)
    r['interf']={};r['topo']={};r['sync']={}
    for code in ('demand','interf','rf','sched','spatial','topo'):
        r[code].update(neighbor_corr_context=token('cochannel-paired'),neighbor_corr_lineage=lineage('cochannel'),
                       neighbor_corr_complete=True)
    r['topo']['neighbor_cochannel_plausible']=True
    r['sched'].update(neighbor_load_fraction=[.1,.2,.3,.4,.5,.6,.7,.8],
                      serving_load_fraction=[.59,.60,.61,.60,.59,.60,.61,.60])
    r['demand']['neighbor_compare_backlog_fraction']=[.89,.90,.91,.90,.89,.90,.91,.90]
    r['rf']['neighbor_serving_sinr_db']=([11,9,8,6,5,3,2,0] if interfer else
        [x-(10 if cross else 0) for x in [14,16,16,14,14,16,16,14]])
    r['interf']['neighbor_undesired_dbm']=([-110,-105,-100,-95,-90,-85,-80,-75] if interfer else
                                          [-100,-98,-98,-100,-100,-98,-98,-100])
    # Sixty aligned eligible DL receive symbols, plus twenty UL/guard positions.
    # Low mismatch in the qualified comparison is not a high-mismatch assertion.
    opp=30 if cross else 15
    v=[1]*60+[2]*10+[0]*10
    n=[2]*opp+[1]*(60-opp)+[2]*10+[0]*10
    observed=[1]*60+[0]*20
    bad=([1]*24+[0]*6+[1]*6+[0]*24 if cross else
         [1]*3+[0]*12+[1]*9+[0]*36)+[0]*20
    for code in ('conf','sched','interf','sync','topo'):
        r[code].update(tdd_context=token('actual-common-grid'),tdd_lineage=lineage('grid'))
    for code in ('conf','sched'):
        r[code].update(tdd_grid_complete=True,tdd_victim_directions=v,tdd_neighbor_directions=n)
    r['sched'].update(tdd_actual_tx_complete=True,tdd_neighbor_actual_tx=n,tdd_victim_dl_observed=observed)
    r['interf'].update(tdd_overlap_complete=True,tdd_interference_events=bad)
    r['sync'].update(tdd_alignment_complete=True,tdd_clock_uncertainty_us=.2)
    r['topo']['tdd_grid_qualified']=True
    # Each group independently has 20 event and 80 non-event observations.
    # 16 of 20 versus 16 of 80 impaired in the engineered mechanism case.
    for prefix,affected in [('drx',drx),('gap',gap),('ho',ho)]:
        fields={'eligible':100,'event':20,'impaired':32 if affected else 20,'event_impaired':16 if affected else 4}
        for code,names in INTERVAL_SOURCES[prefix].items():
            r[code].update({prefix+'_'+f:fields[f] for f in names})
            r[code].update({prefix+'_context':token(prefix+'-compare'),prefix+'_lineage':lineage(prefix),
                            prefix+'_complete':True})
    r['conf'].update(drx_context=token('drx-compare'),drx_configured=True,
                     measurement_gap_context=token('effective-gap'),measurement_gap_config_known=True,
                     measurement_gap_configured=True)
    r['cap'].update(measurement_gap_context=token('effective-gap'),gap_interrupts_serving=True)
    if drx:
        r['sched']['grant_wait_ms']=[v+20 for v in [3,4,5,5,6,7]]
    r['mob'].update(ho_rate_context=token('mobility-time'),ho_trace_complete=True,
                    completed_serving_changes=80 if active and scenario=='handover-interruption' else 40,
                    eligible_mobility_ue_seconds=12000,pingpong_context=token('completed-return'),
                    pingpong_lineage=lineage('return'),pingpong_complete=True,pingpong_followup_seconds=90,
                    pingpong_outward_changes=20,pingpong_return_seconds=([20]*9+[75]+[0]*10 if ping else [20]+[75]+[0]*18),
                    motion_context=token('mobility-motion'),motion_lineage=lineage('motion'),motion_complete=True,
                    motion_eligible_count=6)
    r['spatial'].update(motion_context=token('mobility-motion'),motion_lineage=lineage('motion'),motion_complete=True,
        motion_speed_mps=[.5,.6,.7,.7,.8,.9] if ping else [4,5,6,6,7,8],
        motion_speed_uncertainty_mps=[.1]*6,motion_displacement_m=[5,6,7,7,8,9] if ping else [30,40,50,50,60,70],
        motion_displacement_uncertainty_m=[2]*6)
    return r


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    if not args.check:OUT.mkdir(parents=True,exist_ok=True)
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name
        rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if name in {n+'.json' for n in SCENARIOS}
                  else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError(f'Stale v0.31 calculation artifact: {name}')
        else:path.write_text(rendered)
    print(f'Interference and temporal DL calculation artifacts reproducible: {len(outputs)}')

if __name__=='__main__':main()
