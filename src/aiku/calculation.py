"""Deterministic synthetic evidence calculation over exact, qualified input records.

Only explicit, versioned Python calculators are permitted. No expression eval,
SQL, source acquisition, policy decisions, diagnosis selection or network action.
"""
from __future__ import annotations

from datetime import timedelta
from fractions import Fraction
from pathlib import Path
from statistics import median

from .core import PackError, load_pack, read_yaml, validate_data, _stamp
from .coverage import resolve_overlay_routes
from .data_capabilities import load_capabilities
from .evidence_bindings import load_bindings
from .integration import _digest, _index, _key, compile_plan, replay_results

VERSION = '0.1.0'
PREFIX = 'synthetic.ran_comparison.'
CALC_PREFIX = 'synthetic.calculator.dl.'
# Explicit field semantics are part of the calculator implementation, not a
# native counter mapping. Each record must contain the unit with its value.
# Kind: nonnegative integer, nonnegative number, token, bool, CQI histogram,
# or calibrated RSRP observations (dBm, not a sum of logarithmic powers).
FIELDS = {
    'ctx': {'comparison_eligible': ('flag', 'bool'), 'baseline_approved': ('flag', 'bool')},
    'rate': {'unique_payload_bytes': ('bytes', 'int'), 'eligible_active_seconds': ('s', 'num'),
             'eligible_samples': ('count', 'int'), 'payload_definition': ('token', 'token'),
             'time_definition': ('token', 'token')},
    'demand': {'backlogged_bearer_seconds': ('s', 'num'), 'eligible_bearer_seconds': ('s', 'num'),
               'controlled_transfer_absent': ('flag', 'bool')},
    'sched': {'allocated_prb_symbols': ('prb_symbol', 'int'), 'available_prb_symbols': ('prb_symbol', 'int'),
              'usable_dl_symbols': ('symbol', 'int'), 'candidate_symbols': ('symbol', 'int'),
              'resource_definition': ('token', 'token'), 'symbol_definition': ('token', 'token')},
    'conf': {'resource_definition': ('token', 'token'), 'symbol_definition': ('token', 'token'),
             'cqi_table': ('token', 'token'), 'bwp_context': ('token', 'token')},
    'rf': {'cqi_histogram': ('count', 'hist'), 'rsrp_dbm_samples': ('dBm', 'rsrp'),
           'cqi_table': ('token', 'token'), 'rf_context': ('token', 'token'),
           'reference_signal_type': ('token', 'token'), 'bwp_context': ('token', 'token')},
    'spatial': {'matched_location_band_device': ('flag', 'bool')},
}
TARGETS = {
    ('nr.dl.dl-slot-scarcity', 'symptom'): 'throughput_drop',
    ('nr.dl.dl-slot-scarcity', 'e1'): 'slot_fraction_drop',
    ('nr.dl.dl-slot-scarcity', 'e2'): 'resource_saturation',
    ('nr.dl.dl-slot-scarcity', 'e3'): 'sustained_demand',
    ('nr.dl.prb-congestion', 'symptom'): 'throughput_drop',
    ('nr.dl.prb-congestion', 'e1'): 'resource_saturation',
    ('nr.dl.prb-congestion', 'e2'): 'sustained_demand',
    ('nr.dl.prb-congestion', 'e3'): 'cqi_normal',
    ('nr.dl.weak-coverage', 'symptom'): 'throughput_drop',
    ('nr.dl.weak-coverage', 'e1'): 'rsrp_drop',
    ('nr.dl.weak-coverage', 'e2'): 'cqi_downshift',
    ('nr.dl.weak-coverage', 'e3'): 'sustained_demand',
}
# Pin source families to the operation, refusing any substitution or
# unaccounted dependency even if a different logical route emits same metric.
REQUIRED = {
    'throughput_drop': {'ctx', 'rate'}, 'slot_fraction_drop': {'ctx', 'sched', 'conf'},
    'resource_saturation': {'ctx', 'sched', 'conf', 'demand'}, 'sustained_demand': {'ctx', 'demand'},
    'cqi_normal': {'ctx', 'rf'}, 'rsrp_drop': {'ctx', 'rf', 'spatial'},
    'cqi_downshift': {'ctx', 'rf', 'conf'},
}
METRICS = {
    'throughput_drop':'dl_throughput_below_baseline', 'slot_fraction_drop':'dl_symbol_fraction_low',
    'resource_saturation':'prb_saturated', 'sustained_demand':'demand_present',
    'cqi_normal':'cqi_good', 'rsrp_drop':'rsrp_low', 'cqi_downshift':'cqi_low',
}


class Unqualified(Exception):
    """Well-formed but insufficient or incomparable data; never a refutation."""


def _require(condition, reason):
    if not condition:
        raise Unqualified(reason)


def _q(value):
    return Fraction(str(value))


def _ratio(numerator, denominator, label, *, bounded=False):
    _require(denominator > 0, f'zero denominator: {label}')
    if bounded:
        _require(0 <= numerator <= denominator, f'inconsistent numerator/denominator: {label}')
    return numerator / denominator


def _metric(value, unit):
    """Exact fraction plus rounded display (display is not used for decisions)."""
    n = Fraction(value)
    return {'numerator': n.numerator, 'denominator': n.denominator,
            'display': round(float(n), 8), 'unit': unit}


def _field_value(value, kind):
    if kind == 'bool':
        return type(value) is bool
    if kind in ('int', 'num'):
        return type(value) in ((int,) if kind == 'int' else (int, float)) and 0 <= value <= 10**15 and (value == 0 or value >= 0.000001)
    if kind == 'token':
        return isinstance(value, str) and value.startswith('synthetic-')
    if kind in ('hist','mcs_hist'):
        return isinstance(value,list) and len(value)==(16 if kind=='hist' else 32) and all(type(v) is int and 0<=v<=10**9 for v in value)
    if kind in ('binary_vector','direction_vector'):
        allowed=(0,1) if kind=='binary_vector' else (0,1,2)
        return isinstance(value,list) and 0<len(value)<=10000 and all(type(v) is int and v in allowed for v in value)
    if kind == 'fraction_samples':
        return isinstance(value,list) and 0<len(value)<=10000 and all(type(v) in (int,float) and 0<=v<=1 for v in value)
    if kind == 'rank_hist':
        return isinstance(value,list) and len(value)==8 and all(type(v) is int and 0<=v<=10**9 for v in value)
    if kind == 'bounded_numeric_vector':
        return isinstance(value,list) and 0<len(value)<=32 and all(type(v) in (int,float) and 0<=v<=10**15 and (v==0 or v>=0.000001) for v in value)
    if kind == 'integer_vector':
        return isinstance(value,list) and 0<len(value)<=32 and all(type(v) is int and 0<=v<=10**9 for v in value)
    if kind == 'nonnegative_samples':
        return isinstance(value,list) and 0<len(value)<=10000 and all(type(v) in (int,float) and 0<=v<=200 for v in value)
    if kind == 'mcs_indices':
        return (isinstance(value,list) and 0<len(value)<=32 and
                all(type(v) is int and 0<=v<=31 for v in value) and sorted(set(value))==value)
    if kind == 'rsrp':
        return (isinstance(value,list) and 0<len(value)<=10000 and
                all(type(v) in (int,float) and -200<=v<=100 for v in value))
    if kind == 'ms_samples':
        return (isinstance(value,list) and 0<len(value)<=10000 and
                all(type(v) in (int,float) and 0<=v<=10**9 and (v==0 or v>=0.000001) for v in value))
    return False


def load_pilot_contracts(pack_path, binding_path, catalog_path):
    """The same route resolver as corpus coverage, scoped to one pack."""
    pack = load_pack(Path(pack_path))
    binding = load_bindings(Path(binding_path), pack)
    catalog = load_capabilities(Path(catalog_path))
    routes = resolve_overlay_routes(binding, catalog, include_contract=True)
    return {(pack.manifest['pack_id'],pack.manifest['version']):pack}, routes, catalog


def _validate_definition(definition, overlay, packs, routes, catalog, *,
                         definition_version=VERSION, definition_schema='calculation-definition',
                         target_map=TARGETS, required_map=REQUIRED, metrics=METRICS, fields=FIELDS,
                         calculator_prefix=CALC_PREFIX,source_prefix=PREFIX):
    validate_data(definition, definition_schema)
    if definition['version'] != definition_version or definition['catalog'] != {
            'id':catalog['catalog_id'],'version':catalog['version']}:
        raise PackError('Calculation definition version or exact catalog pin mismatch')
    if definition['overlay_digest'] != _digest(overlay):
        raise PackError('Calculation definition overlay digest mismatch')
    units = {uid:u for p in packs.values() for uid,u in p.units.items()}
    caps = {c['id']:c for c in catalog['capabilities']}
    sources = {_key(s):s for s in catalog['sources']}
    declared = _index(definition['sources'], lambda s:_key(s['source']), 'calculation source')
    targets = _index(definition['targets'], lambda t:(t['unit_id'],t['evidence_id']), 'calculation target')
    mappings = _index(overlay['evidence_mappings'], lambda m:(m['unit_id'],m['evidence_id']), 'overlay mapping')
    if targets.keys() != target_map.keys() or mappings.keys() != targets.keys():
        raise PackError('Definition must enumerate the exact versioned calculation target set')
    used = set()
    for (uid,eid), t in targets.items():
        unit = units.get(uid)
        route = routes.get(uid,{}).get(eid)
        predicate = next((e for e in unit['evidence'] if e['id']==eid),None) if unit else None
        calc = target_map[(uid,eid)]
        if (not unit or not route or not predicate or t['unit_revision']!=unit['revision']
                or t['route_digest']!=_digest(route) or t['predicate_digest']!=_digest(predicate)
                or t['capability_digest']!=_digest(caps[route['capability_id']])
                or t['calculator']!={'id':calculator_prefix+calc,'version':VERSION}
                or route['output_metric'] != metrics[calc]
                or mappings[(uid,eid)]['harness_recipe']!=t['calculator']):
            raise PackError(f'Exact calculation target, predicate, capability or recipe mismatch: {uid}/{eid}')
        required = {_key(s) for s in route['source_contracts']}
        expected = {(source_prefix+s,VERSION) for s in required_map[calc]}
        if required != expected:
            raise PackError(f'Calculator source contracts differ from route: {uid}/{eid}')
        used |= required
    if declared.keys() != used or not used <= sources.keys():
        raise PackError('Calculation source set differs from pinned target sources')
    source_mappings=_index(overlay['source_mappings'],lambda s:_key(s['source']),'overlay source')
    if source_mappings.keys()!=used:
        raise PackError('Calculation requires exactly the explicit synthetic source mappings')
    for k,s in declared.items():
        if s['contract_digest'] != _digest(sources[k]):
            raise PackError('Calculation source contract digest mismatch')
        code=k[0].removeprefix(source_prefix)
        expected={'synthetic.calc.'+code+'.'+field:spec[0] for field,spec in fields[code].items()}
        actual={f['id']:f['unit'] for f in source_mappings[k]['native_fields']}
        if actual != expected:
            raise PackError('Synthetic field mappings differ from typed calculator inputs')
    return targets, declared


class QualifiedBins:
    """Exact fixed closed comparison windows; bins are disjoint [start,end)."""
    def __init__(self, snapshot, plan, definition, declared, fields=FIELDS, snapshot_schema='calculation-snapshot', *, direction='DL',source_prefix=PREFIX,comparison=True,session_scope_fields=('session_token','window_start','window_end','direction')):
        self.fields=fields
        validate_data(snapshot,snapshot_schema)
        if (snapshot['plan_digest']!=plan['plan_digest'] or snapshot['definition_digest']!=_digest(definition)
                or snapshot['context']!=plan['context']):
            raise PackError('Snapshot plan, definition or equipment context mismatch')
        rows = plan['requests']
        self.scope = rows[0]['scope']
        allowed=(direction,) if isinstance(direction,str) else direction
        # Historical site/cluster accounting is not directional. Keep the exact
        # route contract, and never synthesize a DL/UL interpretation.
        bad_direction=('direction' in self.scope) if direction is None else self.scope.get('direction') not in allowed
        if any(r['scope'] != self.scope for r in rows) or bad_direction:
            raise PackError(f'Calculation requires one exact {direction} comparison scope' if isinstance(direction,str) else f'Calculation requires one exact comparison scope with direction in {allowed}')
        self.as_of = _stamp(plan['as_of'])
        self.criteria = definition['criteria']['values']
        start,end = (_stamp(self.scope['window_'+k]) for k in ('start','end'))
        phases=[('current',start,end)]
        if comparison:
            before,after = (_stamp(self.scope['baseline_'+k]) for k in ('start','end'))
            if after > start or (end-start)!=(after-before):
                raise PackError('Current and baseline windows must be disjoint, ordered and equal duration')
            phases.append(('baseline',before,after))
        elif set(self.scope)!=set(session_scope_fields):
            raise PackError('Session calculation requires the exact historical session scope')
        self.bins = {}
        step = timedelta(seconds=self.criteria['bin_seconds'])
        for phase,s,e in phases:
            if (e-s)%step or not 0<(e-s)//step<=288:
                raise PackError('Window must partition exactly into 1–288 complete fixed bins')
            self.bins[phase] = [(s+step*i,s+step*(i+1)) for i in range((e-s)//step)]
        self.sources = {}
        self.records = {}
        selected={_key(s) for r in rows for s in r['route']['source_contracts']}
        seen_traces=set()
        for source in snapshot['sources']:
            k=_key(source['source'])
            if (k in self.sources or k not in selected or k not in declared
                    or source['scope']!=self.scope or source['contract_digest']!=declared[k]['contract_digest']):
                raise PackError('Duplicate, unrequested, scope-mismatched or contract-mismatched source')
            if source['trace_token'] in seen_traces:
                raise PackError('Duplicate source trace token; source lineage must be explicit')
            seen_traces.add(source['trace_token'])
            code=k[0].removeprefix(source_prefix)
            self.sources[k]=source
            records={}
            self.records[code]=records
            for record in source['records']:
                phase=record['phase']; pair=(_stamp(record['start']),_stamp(record['end']))
                if phase not in self.bins or pair not in self.bins[phase] or (phase,pair) in records:
                    raise PackError('Unexpected, overlapping or duplicate source bin')
                records[phase,pair]=record
                for field,datum in record['values'].items():
                    spec=self.fields[code].get(field)
                    if spec is None or datum['unit']!=spec[0] or not _field_value(datum['value'],spec[1]):
                        raise PackError(f'Invalid typed source field: {code}/{field}')

    def qualify_sources(self, row):
        for pin in row['route']['source_contracts']:
            source=self.sources.get(_key(pin))
            _require(source is not None, f'missing required source: {pin["id"]}')
            stamp=_stamp(source['observed_at'])
            _require(_stamp(self.scope['window_end'])<=stamp<=self.as_of,
                     f'source observation outside qualified time: {pin["id"]}')
            _require((self.as_of-stamp).total_seconds() <= row['predicate']['condition']['max_age_seconds'],
                     f'stale source: {pin["id"]}')

    def values(self, code, phase, fields):
        result=[]
        for pair in self.bins[phase]:
            record=self.records.get(code,{}).get((phase,pair))
            _require(record is not None, f'missing {code}/{phase} bin')
            _require(record['quality']=='qualified', f'unqualified {code}/{phase} bin')
            _require(all(f in record['values'] for f in fields), f'missing typed field in {code}/{phase}')
            values={}
            for f in fields:
                value=record['values'][f]['value']
                values[f]=_q(value) if self.fields[code][f][1] in ('num','int') else value
            result.append(values)
        return result

    def context(self, *phases, baseline_normal=False):
        for phase in phases:
            fields=['comparison_eligible']+(['baseline_approved'] if baseline_normal and phase=='baseline' else [])
            values=self.values('ctx',phase,fields)
            _require(all(all(v.values()) for v in values), f'unqualified comparison context: {phase}')

    def matched(self, code, fields, phases=('current','baseline')):
        rows=[v for phase in phases for v in self.values(code,phase,fields)]
        _require(all(v==rows[0] for v in rows), f'incompatible {code} definitions: {", ".join(fields)}')
        return rows[0]


def _fraction_true(values):
    return Fraction(sum(values),len(values))


def _paired_rate(bins, phase):
    rows=bins.values('rate',phase,['unique_payload_bytes','eligible_active_seconds','eligible_samples'])
    _require(all(r['eligible_samples']>=bins.criteria['min_eligible_samples_per_bin'] and
                 r['eligible_active_seconds']>0 for r in rows), f'insufficient rate support: {phase}')
    return _ratio(8*sum(r['unique_payload_bytes'] for r in rows),
                  sum(r['eligible_active_seconds'] for r in rows),'eligible active seconds')


def _throughput(b):
    b.context('current','baseline',baseline_normal=True)
    b.matched('rate',['payload_definition','time_definition'])
    current,baseline=(_paired_rate(b,p) for p in ('current','baseline'))
    threshold=_q(b.criteria['throughput_drop_fraction'])
    drop=_ratio(baseline-current,baseline,'baseline goodput')
    return drop>=threshold, {'current_goodput':_metric(current/10**6,'Mbit/s'),
                             'baseline_goodput':_metric(baseline/10**6,'Mbit/s'),
                             'relative_drop':_metric(drop,'fraction'),'criterion':_metric(threshold,'fraction')}


def _backlog(b):
    rows=b.values('demand','current',['backlogged_bearer_seconds','eligible_bearer_seconds','controlled_transfer_absent'])
    fractions=[_ratio(r['backlogged_bearer_seconds'],r['eligible_bearer_seconds'],'eligible bearer time',bounded=True) for r in rows]
    active=[x>=_q(b.criteria['backlog_time_fraction_floor']) for x in fractions]
    return rows,fractions,active


def _demand(b):
    b.context('current')
    rows,fractions,active=_backlog(b)
    sustained=_fraction_true(active)
    threshold=_q(b.criteria['sustained_bin_fraction'])
    if sustained<threshold:
        _require(all(r['controlled_transfer_absent'] for r in rows),'controlled-transfer alternative unresolved')
    return sustained>=threshold, {'backlogged_bin_fraction':_metric(sustained,'fraction'),
        'backlog_time_fractions':[_metric(x,'fraction') for x in fractions],
        'criterion':_metric(threshold,'fraction'),
        'per_bin_backlog_time_floor':_metric(_q(b.criteria['backlog_time_fraction_floor']),'fraction')}


def _saturation(b):
    b.context('current')
    conf=b.matched('conf',['resource_definition'],('current',))
    sched=b.matched('sched',['resource_definition'],('current',))
    _require(conf==sched,'incompatible configured and measured resource denominator')
    _,_,active=_backlog(b)
    _require(_fraction_true(active)>=_q(b.criteria['sustained_bin_fraction']),
             'insufficient sustained qualified backlog for resource comparison')
    rows=b.values('sched','current',['allocated_prb_symbols','available_prb_symbols'])
    fractions=[_ratio(r['allocated_prb_symbols'],r['available_prb_symbols'],'available PRB-symbols',bounded=True) for r in rows]
    pressure=_fraction_true([a and f>=_q(b.criteria['prb_utilization_floor']) for a,f in zip(active,fractions)])
    threshold=_q(b.criteria['sustained_bin_fraction'])
    return pressure>=threshold, {'saturated_backlogged_bin_fraction':_metric(pressure,'fraction'),
        'per_bin_utilization':[_metric(x,'fraction') for x in fractions],
        'criterion':_metric(threshold,'fraction'),
        'per_bin_utilization_floor':_metric(_q(b.criteria['prb_utilization_floor']),'fraction')}


def _slots(b):
    phases=('current','baseline')
    b.context(*phases,baseline_normal=True)
    _require(b.matched('conf',['symbol_definition'])==b.matched('sched',['symbol_definition']),
             'incompatible configured and measured symbol eligibility')
    fractions=[]
    for phase in phases:
        rows=b.values('sched',phase,['usable_dl_symbols','candidate_symbols'])
        for r in rows:
            _ratio(r['usable_dl_symbols'],r['candidate_symbols'],'candidate symbols',bounded=True)
        fractions.append(_ratio(sum(r['usable_dl_symbols'] for r in rows),
                                sum(r['candidate_symbols'] for r in rows),'candidate symbols',bounded=True))
    current,baseline=fractions
    drop=_ratio(baseline-current,baseline,'baseline usable DL fraction')
    threshold=_q(b.criteria['dl_symbol_fraction_drop'])
    return drop>=threshold, {'current_dl_fraction':_metric(current,'fraction'),
        'baseline_dl_fraction':_metric(baseline,'fraction'),'relative_drop':_metric(drop,'fraction'),
        'criterion':_metric(threshold,'fraction')}


def _histograms(b):
    b.context('current','baseline',baseline_normal=True)
    b.matched('rf',['cqi_table','bwp_context','rf_context'])
    outputs=[]
    for phase in ('current','baseline'):
        rows=b.values('rf',phase,['cqi_histogram'])
        _require(all(sum(r['cqi_histogram'])>=b.criteria['min_rf_samples_per_bin'] for r in rows),
                 f'insufficient CQI samples: {phase}')
        outputs.append([sum(r['cqi_histogram'][i] for r in rows) for i in range(16)])
    return outputs


def _cdf(hist):
    return [Fraction(sum(hist[:i+1]),sum(hist)) for i in range(16)]


def _cqi_normal(b):
    current,baseline=_histograms(b)
    dist=max(abs(a-c) for a,c in zip(_cdf(current),_cdf(baseline)))
    threshold=_q(b.criteria['normal_cqi_cdf_distance_max'])
    return dist<=threshold, {'cdf_max_distance':_metric(dist,'fraction'),'criterion':_metric(threshold,'fraction'),
        'current_histogram':current,'baseline_histogram':baseline}


def _median_cqi(hist):
    return next(i for i,v in enumerate(_cdf(hist)) if v>=Fraction(1,2))


def _cqi_low(b):
    current,baseline=_histograms(b)
    _require(b.matched('conf',['cqi_table','bwp_context'])==b.matched('rf',['cqi_table','bwp_context']),
             'CQI table/BWP configuration does not match qualified RF observations')
    cut=b.criteria['low_cqi_cutoff']
    change=_cdf(current)[cut-1]-_cdf(baseline)[cut-1]
    median_drop=_median_cqi(baseline)-_median_cqi(current)
    criterion=_q(b.criteria['low_cqi_share_increase'])
    median_criterion=b.criteria['median_cqi_drop']
    low_share=change>=criterion
    lower_median=median_drop>=median_criterion
    _require(low_share==lower_median,'CQI shift indicators disagree')
    return low_share and lower_median, {'low_share_increase':_metric(change,'fraction'),
            'median_cqi_drop':_metric(median_drop,'CQI_index'),
            'low_share_criterion':_metric(criterion,'fraction'),
            'median_criterion':_metric(median_criterion,'CQI_index'),
            'current_histogram':current,'baseline_histogram':baseline}


def _rsrp(b):
    b.context('current','baseline',baseline_normal=True)
    b.matched('rf',['reference_signal_type','rf_context'])
    medians=[]
    for phase in ('current','baseline'):
        _require(all(v['matched_location_band_device'] for v in b.values('spatial',phase,['matched_location_band_device'])),
                 f'location/band/device comparator not qualified: {phase}')
        rows=b.values('rf',phase,['rsrp_dbm_samples'])
        _require(all(len(r['rsrp_dbm_samples'])>=b.criteria['min_rf_samples_per_bin'] for r in rows),
                 f'insufficient RSRP samples: {phase}')
        medians.append(median([_q(v) for r in rows for v in r['rsrp_dbm_samples']]))
    current,baseline=medians
    drop=baseline-current
    threshold=_q(b.criteria['rsrp_median_drop_db'])
    return drop>=threshold, {'current_median':_metric(current,'dBm'),'baseline_median':_metric(baseline,'dBm'),
                             'median_drop':_metric(drop,'dB'),'criterion':_metric(threshold,'dB')}


CALCULATORS={
    'throughput_drop':_throughput, 'slot_fraction_drop':_slots, 'resource_saturation':_saturation,
    'sustained_demand':_demand, 'cqi_normal':_cqi_normal, 'rsrp_drop':_rsrp, 'cqi_downshift':_cqi_low,
}


def calculate_evidence(definition, snapshot, overlay, request, packs, routes, catalog):
    """Turn qualified synthetic source records into the existing replay envelope.

    All routes validated independently, even when arithmetic is shared. Missing
    evidence stays unknown; report preserves exact input and computation pins.
    """
    if isinstance(definition,dict) and definition.get('version') in ('0.94.1', '0.94.2', '0.95.1', '0.95.2', '0.96.1', '0.96.2', '0.96.3', '0.96.4', '0.96.5', '0.97.1'):
        from .investigation_session_calculation import CONTRACTS,family
        kind=next(k for k,(r,p,_,_) in CONTRACTS.items() if f'0.{r-27}.{p}'==definition['version'])
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family(kind))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(94,98)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version') in ('0.89.1', '0.90.1', '0.90.2', '0.90.3', '0.90.4', '0.91.1', '0.91.2', '0.91.3', '0.92.1', '0.92.2', '0.92.3', '0.93.1'):
        from .site_energy_session_calculation import CONTRACTS,family
        kind=next(k for k,(r,p,_,_) in CONTRACTS.items() if f'0.{r-27}.{p}'==definition['version'])
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family(kind))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(89,94)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version') in ('0.82.1', '0.82.2', '0.83.1', '0.86.1', '0.87.1', '0.88.1'):
        from .temporal_session_calculation import family
        kind={'0.82.1': 'silent', '0.82.2': 'cohort', '0.83.1': 'flapping', '0.86.1': 'change', '0.87.1': 'forecast', '0.88.1': 'priority'}[definition['version']]
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family(kind))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(81,89)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version') in ('0.74.1', '0.75.1', '0.78.1', '0.80.1'):
        from .geo_session_calculation import family
        kind={'0.74.1': 'coverage', '0.75.1': 'corridor', '0.78.1': 'residual', '0.80.1': 'outage'}[definition['version']]
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family(kind))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(73,81)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version') in ('0.65.1','0.67.1','0.68.1'):
        from .fwa_session_calculation import family
        kind={'0.65.1':'qualification','0.67.1':'busy-hour','0.68.1':'wifi'}[definition['version']]
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family(kind))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(65,73)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.60.1':
        from .mc_session_calculation import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(59,65)):
        from importlib import import_module
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**R.family)
    if isinstance(definition,dict) and definition.get('version') in ('0.53.1','0.56.1'):
        from .path_session_calculation import family
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family('upf' if definition['version']=='0.56.1' else 'boundary'))
    if isinstance(definition,dict) and definition.get('version') in tuple(f'0.{v}.0' for v in range(52,59)):
        from importlib import import_module
        from .qos_calculation import family_for
        release=int(definition['version'].split('.')[1])+27
        R=import_module(f'aiku.calculation_v{release:03}').R
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.51.0':
        from .calculation_v078 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.50.0':
        from .calculation_v077 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.49.0':
        from .calculation_v076 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.48.1':
        from .voice_stream_calculation import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.48.0':
        from .calculation_v075 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.47.0':
        from .calculation_v074 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.46.0':
        from .calculation_v073 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.45.1':
        from .qos_session_calculation import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.45.0':
        from .calculation_v072 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.44.0':
        from .calculation_v071 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.43.0':
        from .calculation_v070 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.42.0':
        from .calculation_v069 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.41.0':
        from .calculation_v068 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.40.0':
        from .calculation_v067 import R
        from .qos_calculation import family_for
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**family_for(R,packs,overlay['context']['technology']))
    if isinstance(definition,dict) and definition.get('version')=='0.39.0':
        from .calculation_v066 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.38.0':
        from .calculation_v065 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.37.0':
        from .calculation_v064 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.36.0':
        from .calculation_v063 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.35.0':
        from .calculation_v062 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.34.0':
        from .calculation_v061 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.33.0':
        from .calculation_v060 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.32.0':
        from .calculation_v059 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.31.0':
        from .calculation_v058 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.30.0':
        from .calculation_v057 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.29.0':
        from .calculation_v056 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.28.0':
        from .calculation_v055 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.27.0':
        from .calculation_v054 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.26.0':
        from .calculation_v053 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.25.0':
        from .calculation_v052 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.24.0':
        from .calculation_v051 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.23.0':
        from .calculation_v050 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.22.0':
        from .calculation_v049 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.21.0':
        from .calculation_v048 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.20.0':
        from .calculation_v047 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.19.0':
        from .calculation_v046 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.18.0':
        from .calculation_v045 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.17.0':
        from .calculation_v044 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.16.0':
        from .calculation_v043 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.15.0':
        from .calculation_v042 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.14.0':
        from .calculation_v041 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.13.0':
        from .calculation_v040 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.12.0':
        from .calculation_v039 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.11.0':
        from .calculation_v038 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.10.0':
        from .calculation_v037 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.9.0':
        from .calculation_v036 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.8.0':
        from .calculation_v035 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.7.0':
        from .calculation_v034 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.6.0':
        from .calculation_v033 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.5.0':
        from .calculation_v032 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.4.0':
        from .calculation_v031 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.3.0':
        from .calculation_v030 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    if isinstance(definition,dict) and definition.get('version')=='0.2.0':
        from .calculation_v029 import FAMILY
        return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,**FAMILY)
    return _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog)


def _calculate_family(definition,snapshot,overlay,request,packs,routes,catalog,*,
                      definition_version=VERSION,definition_schema='calculation-definition',snapshot_schema='calculation-snapshot',
                      target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS,
                      calculator_prefix=CALC_PREFIX,direction='DL',source_prefix=PREFIX,comparison=True,session_scope_fields=('session_token','window_start','window_end','direction')):
    targets,declared=_validate_definition(definition,overlay,packs,routes,catalog,
        definition_version=definition_version,definition_schema=definition_schema,target_map=target_map,
        required_map=required_map,metrics=metrics,fields=fields,calculator_prefix=calculator_prefix,source_prefix=source_prefix)
    plan=compile_plan(overlay,request,packs,routes)
    bins=QualifiedBins(snapshot,plan,definition,declared,fields,snapshot_schema,direction=direction,source_prefix=source_prefix,comparison=comparison,session_scope_fields=session_scope_fields)
    definition_digest=_digest(definition)
    snapshot_digest=_digest(snapshot)
    run_token='synthetic-calculation-'+_digest({'definition':definition_digest,'snapshot':snapshot_digest,'plan':plan['plan_digest']})
    results=[]
    traces=[]
    for row in plan['requests']:
        calc=target_map[(row['unit_id'],row['evidence_id'])]
        pins=row['route']['source_contracts']
        trace_refs=[{'source':pin,'trace_token':bins.sources[_key(pin)]['trace_token']}
                    for pin in pins if _key(pin) in bins.sources]
        result={'request_id':row['request_id'],'request_digest':row['request_digest'],
                'metric':row['route']['output_metric'],'unit':'flag','run_token':run_token,
                'observed_at':plan['as_of'],'source_evidence':trace_refs}
        details={}
        try:
            bins.qualify_sources(row)
            supported,details=calculators[calc](bins)
            result['state']='supported' if supported else 'refuted'
            result['observed_at']=min((bins.sources[_key(pin)]['observed_at'] for pin in pins),key=_stamp)
        except Unqualified as exc:
            result.update(state='unknown',reason=str(exc))
        results.append(result)
        traces.append({'request_id':row['request_id'],'request_digest':row['request_digest'],
                       'unit_id':row['unit_id'],'evidence_id':row['evidence_id'],
                       'calculator':targets[(row['unit_id'],row['evidence_id'])]['calculator'],
                       'route_digest':_digest(row['route']),'state':result['state'],
                       'reason':result.get('reason','qualified synthetic criterion comparison'),
                       'measurements':details,
                       'source_digests':[{'source':pin,'digest':_digest(bins.sources[_key(pin)])}
                                         for pin in pins if _key(pin) in bins.sources]})
    envelope={'schema_version':'0.1','mode':'synthetic','plan_digest':plan['plan_digest'],'results':results}
    validate_data(envelope,'evidence-results')
    replay=replay_results(overlay,request,envelope,packs,routes)
    # A supported flag is not a causal diagnosis or authorization.
    return {'schema_version':'0.1','mode':'synthetic','definition_digest':definition_digest,
            'snapshot_digest':snapshot_digest,'plan_digest':plan['plan_digest'],
            'criteria':definition['criteria'],'run_token':run_token,'traces':traces,
            'evidence_results':envelope,'replay':replay,'collection_authorized':False,
            'execution_authorized':False,
            'note':'Synthetic qualifying arithmetic only; input attestations are external. No source access, causal diagnosis, change or production validation.'}


def calculation_files(definition_path,snapshot_path,overlay_path,request_path,pack_path,binding_path,catalog_path):
    packs,routes,catalog=load_pilot_contracts(pack_path,binding_path,catalog_path)
    return calculate_evidence(*(read_yaml(Path(p)) for p in (definition_path,snapshot_path,overlay_path,request_path)),
                              packs,routes,catalog)
