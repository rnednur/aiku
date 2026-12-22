"""Deterministic synthetic DL radio feature and connectivity evidence fixtures."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, CALC_PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v030 import TARGETS, FIELDS
from aiku.integration import _digest, _key, compile_plan
from aiku.core import _stamp, PackError

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';OUT=EX/'evidence-calculation-v030'
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v029.py'))
CTX=PREVIOUS['CTX']; SCOPE=PREVIOUS['SCOPE']
CRITERIA={**PREVIOUS['CRITERIA'],
    'rank_median_drop':1,'beam_event_impairment_excess':0.25,
    'beam_gap_increase_db':4,'beam_serving_drop_db':3,
    'csi_age_increase_ms':8,'csi_freshness_limit_ms':15,'channel_change_increase_db':3,
    'active_bwp_relative_deficit':0.25,'scell_inactive_fraction_floor':0.7,
    'scell_rsrp_floor_dbm':-100,'scell_rsrp_drop_limit_db':5,'scell_sinr_floor_db':5,'scell_sinr_drop_limit_db':3,
    'peer_goodput_stability_limit':0.1,'device_drop_excess':0.25,'device_ceiling_relative_deficit':0.25,
    'dc_aligned_fraction_floor':0.5,
}
# Invented normalized fields; independent qualification is not derived from raw data.
SEMANTICS={**PREVIOUS['SEMANTICS'],
    'rank_context':'Matched effective antenna, spatial-layer, channel-state and applicable capability stratum.',
    'capability_complete':'Complete applicable decoded UE feature-set coverage attestation; absence of capture is not absence of support.',
    'supported_layers':'Applicable negotiated maximum DL layers in the exact carrier/feature stratum.',
    'expected_layers':'Approved reference expected realizable layer count in the matched stratum.',
    'configured_layers':'Actual effective serving DL layer limit in the applicable configuration.',
    'scheduled_layer_histogram':'Eight bins for actual scheduled layer counts 1 to 8, not RI reports.',
    'scheduled_rank_count':'Qualified eligible scheduled assignments counted by layer histogram.',
    'rank_stratum_matched':'Independently qualified comparable RF/antenna and capability context.',
    'ri_histogram':'Eight bins for actual applicable RI reports 1 to 8, not scheduled layer counts.',
    'ri_eligible_count':'Independent count of eligible observed RI reports for the histogram.',
    'ri_complete':'Complete matched report sampling; unknown or missing reports are not low RI.',
    'bwp_feature_context':'Applicable serving carrier, numerology, feature set and effective BWP resource definition.',
    'max_bwp_prbs':'Maximum supported compatible PRBs at the applicable numerology.',
    'bwp_compatible':'Independent verification of applicable waveform, SCS, band, and UE BWP capability.',
    'expected_bwp_prbs':'Locally approved expected effective BWP PRB width in the matched numerology.',
    'configured_active_bwp_prbs':'Width of the effective active BWP reconciled to its RRC configuration.',
    'configured_wide_bwp_prbs':'Width of one eligible configured wider BWP candidate, or zero if none.',
    'wide_bwp_eligible':'Candidate BWP compatibility and actual effective eligibility attestation.',
    'active_bwp_prbs':'Actual active BWP width in qualified stable state across the bin.',
    'bwp_state_complete':'Effective active state known for complete bin; multiple unmatched state transitions are unqualified.',
    'desired_combo':'Explicit desired band combination and feature-set identity, not number of carriers alone.',
    'combo_supported':'Qualified complete UE feature-set interpretation of the exact desired combination.',
    'scell_context':'Exact eligible candidate secondary carrier identity, not a secondary DC leg.',
    'scell_eligible':'Independently qualified capability and candidate SCell eligibility.',
    'scell_configured_eligible':'Effective configured and eligible secondary carrier in the desired combination.',
    'scell_state_complete':'Complete actual SCell state and scheduled-data observation across eligible backlog time.',
    'scell_backlogged_seconds':'Qualified SCell eligible backlogged bearer seconds, subset of affected bearer backlog.',
    'scell_inactive_backlogged_seconds':'Disjoint actual inactive/dormant SCell time during eligible backlog; not simply no traffic.',
    'scell_scheduled_backlogged_seconds':'Disjoint active SCell scheduled time during eligible backlog.',
    'scell_backlogged_data_bytes':'Qualified delivered SCell payload during those scheduled backlog periods.',
    'scell_measurement_qualified':'Actual candidate carrier data/measurement association independent qualification.',
    'scell_rsrp_samples':'Calibrated candidate carrier reference power samples in dBm in matched cohort.',
    'scell_sinr_samples':'Calibrated candidate carrier reference SINR in dB paired with RSRP samples in the same context.',
    'scell_reference_context':'Matched carrier reference-signal type and measurement definition.',
    'scell_rf_matched':'Independent matched candidate-carrier UE/location band/reference cohort qualification.',
    'device_peer_context':'Distinct target and peer feature cohorts on the same cell with matched service/RF/load/time definitions.',
    'device_peer_matched':'Independent qualification of target and peer non-capability comparison stratum.',
    'distinct_capability_cohorts':'Independent confirmation of disjoint target and peer capability cohorts.',
    'peer_payload_bytes':'Distinct useful peer payload at same boundary, disjoint from target.',
    'peer_active_seconds':'Qualified peer eligible active bearer exposure in seconds under same definition.',
    'peer_eligible_samples':'Support count for peer goodput exposure.',
    'peer_rate_matched':'Independent comparator rate/eligibility accounting qualification.',
    'device_peer_spatial_matched':'Independent same-cell and location/RF comparison qualification for CA cohort contrast.',
    'ceiling_context':'Exact ordered carrier identity vector with matched simultaneous feature-set and resource semantics.',
    'simultaneous_features_qualified':'Simultaneously applicable negotiated features, not separate per-band maxima combined blindly.',
    'ceiling_resources_qualified':'Approved compatible per-carrier upper-envelope resource definition; no duplicate carriers.',
    'target_cap_prbs':'Target capability ceiling PRBs per ordered carrier; zero means known unsupported/unavailable carrier.',
    'peer_cap_prbs':'Peer capability ceiling PRBs per ordered carrier.',
    'target_cap_layers':'Target negotiated layer limits per ordered carrier.',
    'peer_cap_layers':'Peer negotiated layer limits per ordered carrier.',
    'target_mod_bits':'Target applicable modulation bits per symbol per ordered carrier.',
    'peer_mod_bits':'Peer applicable modulation bits per symbol per ordered carrier.',
    'target_code_rate_permille':'Target applicable code-rate ceiling per ordered carrier in integer parts per thousand.',
    'peer_code_rate_permille':'Peer applicable code-rate ceiling per ordered carrier in integer parts per thousand.',
    'target_conf_prbs':'Target effective configured resource ceiling PRBs per ordered carrier.',
    'peer_conf_prbs':'Peer effective configured resource ceiling PRBs per ordered carrier.',
    'target_conf_layers':'Target effective configured layer limit per ordered carrier.',
    'peer_conf_layers':'Peer effective configured layer limit per ordered carrier.',
    'data_re_per_prb_second':'Approved simultaneous per-carrier data RE per PRB per second upper envelope after declared resource exclusions.',
    'csi_age_context':'Exact actual applied CSI origin (measurement or report), timestamp basis, clock alignment and scheduling stratum.',
    'csi_age_lineage':'Unique per-bin matched actual applied CSI and scheduling observation lineage.',
    'csi_age_ms':'Nonnegative elapsed ages from the fixed applicable CSI origin to actual scheduling in ms.',
    'csi_age_complete':'Complete uncensored age observation for eligible assignments.',
    'csi_age_eligible_count':'Independent eligible actual applied CSI-to-scheduling pair count.',
    'csi_age_join_qualified':'Independent temporal ordering, clock and actual applied CSI association qualification.',
    'channel_variation_context':'Matched calibrated channel measure, signal identity, population and time-pair observation definition.',
    'channel_sample_lag_ms':'Fixed positive elapsed lag for comparable channel-observation pairs.',
    'channel_change_db':'Absolute paired channel quality changes in dB at the fixed lag.',
    'channel_pairs_complete':'Qualified matched complete channel-pair sample observation.',
    'beam_event_context':'Qualified same-UE data-beam switch/recovery interval and rate-impairment outcome definition.',
    'beam_event_lineage':'Unique per-bin joined event and rate-impairment comparison lineage.',
    'beam_event_intervals':'Distinct eligible intervals with actual data-beam switching or recovery events.',
    'beam_event_impaired_intervals':'Distinct impaired intervals within the eligible event population.',
    'beam_event_complete':'Complete event/non-event observation; reporting index changes alone are not data-beam events.',
    'beam_compared_intervals':'All comparable disjoint eligible event and non-event intervals.',
    'beam_impaired_intervals':'All qualified impaired intervals in the comparison.',
    'beam_rate_join_qualified':'Independent same-UE/time event and measured rate-outcome join qualification.',
    'beam_pair_context':'Exact simultaneous serving data-beam and viable alternate pair context using the same calibrated quality metric.',
    'beam_pair_lineage':'Unique per-bin lineage of same UE/time serving and alternate observations.',
    'paired_beam_count':'Independent count of complete matched beam-quality pairs.',
    'serving_beam_quality_db':'Qualified serving data-beam quality samples (same dB metric as alternate).',
    'alternate_beam_quality_db':'Qualified viable alternate beam quality paired in the same order and dB metric.',
    'beam_pairs_complete':'Independently confirmed complete same-UE/time quality pair observation.',
    'actual_data_beam_qualified':'Actual PDSCH beam association qualified; reference beam index alone is insufficient.',
    'viable_alternate_qualified':'Alternate beam viability and comparable measurement independently qualified.',
    'dc_context':'Exact same bearer and distinct secondary DC path, not CA carrier or NR indicator.',
    'dc_supported':'Applicable decoded compatible dual-connectivity capability.',
    'dc_configured':'Effective compatible prior dual-connectivity bearer configuration.',
    'dc_event_lineage':'Unique per-bin reconciled same-bearer SCG event, secondary-path loss and goodput outcome lineage.',
    'dc_path_complete':'Complete effective secondary path state and unique payload accounting.',
    'secondary_active':'Effective secondary DC data path active in the qualified bin.',
    'secondary_unique_bytes':'Distinct delivered useful payload attributed to secondary leg, subset of total useful delivery.',
    'dc_eligible_intervals':'Distinct eligible same-bearer comparison intervals for SCG event/path/rate evidence.',
    'dc_aligned_loss_intervals':'Distinct qualified intervals with ordered SCG event, loss of prior delivering path and observed rate decline.',
    'dc_rate_join_qualified':'Independent same-bearer ordered SCG/path/rate outcome reconciliation.',
    'dc_event_order_qualified':'Qualified actual event-to-path-loss-to-rate ordering across affected intervals; no cause inferred.',
}
SCENARIOS=('low-rank','beam-quality','stale-csi','narrow-bwp','scell-inactive','ca-limited',
           'device-limited','secondary-leg-loss','incomplete')

def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
                    EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v030.normalization','version':'0.3.0',
              'title':'Invented normalized radio DL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.dl.calculation.overlay.v030',
             'version':'0.3.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-dl-calculation-radio-demo',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.3.0'},
             'context':CTX,'requests':[]}
    targets=[]
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.dl.calculation.definition.v030',
                'version':'0.3.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.dl.illustrative.criteria.v030','version':'0.3.0','values':CRITERIA},
                'sources':[],'targets':targets}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.3.0'},
            'locator':'invented radio fixture fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('hist','rsrp','mcs_hist','mcs_indices','ms_samples','rank_hist','integer_vector','nonnegative_samples') else 'aggregate',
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v030-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('cap','beam','mob'):
            continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z',
               'trace_token':'synthetic-v030-'+scenario+'-'+code+'-trace','records':[]}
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
    rank=active and scenario in ('low-rank','incomplete')
    beam=active and scenario=='beam-quality'
    csi=active and scenario=='stale-csi'
    bwp=active and scenario=='narrow-bwp'
    scell=active and scenario=='scell-inactive'
    ca=scenario=='ca-limited'
    device=scenario in ('ca-limited','device-limited')
    dc=active and scenario=='secondary-leg-loss'
    r=PREVIOUS['records']('normal',phase,i)
    # All fixture complaints preserve the same qualified DL symptom (40 vs 80 Mbit/s).
    # A real network may not have these independent normalized observations.
    token=lambda label:'synthetic-v030-'+label
    lineage=lambda label:token(label+'-'+phase+'-'+str(i))
    rank_hist=[0]*8;rank_hist[1 if rank else 3]=100
    width=50 if bwp else 100
    r['cap']={'rank_context':token('rank'),'capability_complete':True,'supported_layers':4,'expected_layers':4,
        'bwp_feature_context':token('bwp'),'max_bwp_prbs':100,'bwp_compatible':True,
        'desired_combo':token('combo'),'combo_supported':not ca,'scell_context':token('scell'),'scell_eligible':not ca,
        'device_peer_context':token('device-peer'),'device_peer_matched':True,'distinct_capability_cohorts':True,
        'ceiling_context':token('ordered-carriers'),'simultaneous_features_qualified':True,
        'target_cap_prbs':[100,0 if ca else 50 if device else 100],'peer_cap_prbs':[100,100],
        'target_cap_layers':[4,4],'peer_cap_layers':[4,4],'target_mod_bits':[6,6],'peer_mod_bits':[6,6],
        'target_code_rate_permille':[900,900],'peer_code_rate_permille':[900,900],
        'dc_context':token('dc-bearer'),'dc_supported':True}
    r['conf'].update(rank_context=token('rank'),expected_layers=4,configured_layers=4,
        bwp_feature_context=token('bwp'),expected_bwp_prbs=100,configured_active_bwp_prbs=width,
        configured_wide_bwp_prbs=100,wide_bwp_eligible=True,desired_combo=token('combo'),
        scell_context=token('scell'),scell_configured_eligible=not ca,ceiling_context=token('ordered-carriers'),
        ceiling_resources_qualified=True,target_conf_prbs=[100,0 if ca else 100],peer_conf_prbs=[100,100],
        target_conf_layers=[4,4],peer_conf_layers=[4,4],data_re_per_prb_second=[120000,120000],
        dc_context=token('dc-bearer'),dc_configured=True)
    r['sched'].update(rank_context=token('rank'),scheduled_layer_histogram=rank_hist,scheduled_rank_count=100,
        csi_age_context=token('csi-applied-origin'),csi_age_lineage=lineage('csi'),
        csi_age_ms=[v+(25 if csi else 0) for v in [3,4,5,5,6,7]],csi_age_complete=True,
        bwp_feature_context=token('bwp'),active_bwp_prbs=width,bwp_state_complete=True,
        scell_context=token('scell'),scell_state_complete=True,
        scell_inactive_backlogged_seconds=0 if ca else 240 if scell else 10,
        scell_scheduled_backlogged_seconds=0 if scell or ca else 180,
        scell_backlogged_data_bytes=0 if scell or ca else 200000)
    r['rf'].update(rank_context=token('rank'),rank_stratum_matched=True,ri_histogram=rank_hist,
        ri_eligible_count=100,ri_complete=True,csi_age_context=token('csi-applied-origin'),
        csi_age_lineage=lineage('csi'),csi_age_eligible_count=6,csi_age_join_qualified=True,
        channel_variation_context=token('fixed-signal-lag'),channel_sample_lag_ms=10,
        channel_change_db=[v+(6 if csi else 0) for v in [1,1,2,2,3,3]],channel_pairs_complete=True,
        beam_pair_context=token('actual-beam-pair'),beam_pair_lineage=lineage('beam-pair'),
        serving_beam_quality_db=[v-(9 if beam else 0) for v in [12,13,14,14,15,16]],
        alternate_beam_quality_db=[13,14,15,15,16,17],beam_pairs_complete=True,
        scell_context=token('scell'),scell_rsrp_samples=[-87,-88,-89,-89,-90,-91],scell_sinr_samples=[12,13,14,14,15,16],
        scell_reference_context=token('scell-reference'),scell_rf_matched=True)
    r['beam']={'beam_event_context':token('actual-beam-events'),'beam_event_lineage':lineage('beam-event'),
        'beam_event_intervals':20,'beam_event_impaired_intervals':16 if beam else 4,'beam_event_complete':True,
        'beam_pair_context':token('actual-beam-pair'),'beam_pair_lineage':lineage('beam-pair'),
        'paired_beam_count':6,'actual_data_beam_qualified':True,'viable_alternate_qualified':True,
        'scell_context':token('scell'),'scell_measurement_qualified':True}
    # Stable, disjoint matched peers in device-limited examples; normal peers
    # share the decline in other fixtures, which is not evidence of a device-specific issue.
    r['rate'].update(beam_event_context=token('actual-beam-events'),beam_event_lineage=lineage('beam-event'),
        beam_compared_intervals=100,beam_impaired_intervals=32 if beam else 20,
        beam_event_impaired_intervals=16 if beam else 4,beam_rate_join_qualified=True,
        device_peer_context=token('device-peer'),peer_payload_bytes=3000000000 if device or not active else 1500000000,
        peer_active_seconds=300,peer_eligible_samples=100,peer_rate_matched=True,
        dc_context=token('dc-bearer'),dc_event_lineage=lineage('dc-event'),
        dc_eligible_intervals=20,dc_aligned_loss_intervals=16 if dc else 0,dc_rate_join_qualified=True)
    r['spatial'].update(beam_pair_context=token('actual-beam-pair'),device_peer_context=token('device-peer'),
        device_peer_spatial_matched=True)
    r['demand'].update(scell_context=token('scell'),scell_backlogged_seconds=0 if ca else 250)
    r['paths'].update(dc_context=token('dc-bearer'),dc_event_lineage=lineage('dc-event'),dc_path_complete=True,
        secondary_active=not dc,secondary_unique_bytes=0 if dc else 300000000 if active else 600000000,
        dc_aligned_loss_intervals=16 if dc else 0)
    r['mob']={'dc_context':token('dc-bearer'),'dc_event_lineage':lineage('dc-event'),
              'dc_eligible_intervals':20,'dc_aligned_loss_intervals':16 if dc else 0,'dc_event_order_qualified':True}
    if csi:r['harq']['initial_decode_failures']=25
    return r


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    if not args.check:OUT.mkdir(parents=True,exist_ok=True)
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name
        # Compact machine-readable snapshots; the Python generator is the readable source.
        rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if name in {n+'.json' for n in SCENARIOS} else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError(f'Stale v0.30 calculation artifact: {name}')
        else:path.write_text(rendered)
    print(f'Radio feature synthetic calculation artifacts reproducible: {len(outputs)}')

if __name__=='__main__':main()
