"""Exact historical FWA boundary contracts: no cross-scope inference."""
from fractions import Fraction
from .calculation import _require,_q
from .calculation_v038 import sustain,m
from .reliability_calculation import BASE_CRITERIA
CRITERIA={**BASE_CRITERIA,'rf_drop_db':5}
BASE_SCOPE=('premise_token','gateway_token','window_start','window_end','session_token','cell_token','path_token','direction','local_link_token')
COMMON={
 'fwa_service_inventory':'premise_mapping_verified profile_verified',
 'fwa_service_observations':'service_context_matched',
 'radio_measurements':'radio_context_matched rf_shift',
 'demand':'eligible_bytes:n active_demand',
 'delivery_outcomes':'unresolved_bytes:n',
 'gateway_health_events':'gateway_context_matched gateway_limit',
 'home_link_observations':'local_context_matched local_limit',
 'session_path_inventory':'path_verified path_changed',
 'transport_measurements':'transport_context_matched transport_limit',
}
EXTRA={
 'qualification':{'premise_geometry':'install_verified wrong_install','fwa_qualification_forecasts':'forecast_lower:n forecast_upper:n forecast_verified policy_changed',
                  'cell_metrics':'serving_candidate_verified load_changed','configuration':'config_context_matched','scheduler_events':'resource_context_matched'},
 'busy-hour':{'cell_metrics':'used_resources:n usable_resources:n resource_context_matched','scheduler_events':'grant_context_matched granted_bytes:n',
              'radio_delivery':'radio_unique_bytes:n','qos_profiles':'rate_policy','core_user_plane':'core_context_matched core_limit'},
 'wifi':{'radio_delivery':'wan_unique_bytes:n wan_eligible_bytes:n radio_delivery_matched','bearer_inventory':'bearer_verified',
         }
}
SLUGS={'qualification':'qualification-calibration-gap','busy-hour':'busy-hour-capacity','wifi':'home-wifi-bottleneck'}
RELEASES={'qualification':92,'busy-hour':94,'wifi':95}

def family(kind):
    specs={**COMMON,**EXTRA[kind]}
    if kind=='qualification':specs['fwa_service_observations']+=' measured_rate:n'
    elif kind=='busy-hour':specs['fwa_service_observations']+=' reference_rate:n actual_rate:n'
    else:
        specs['home_link_observations']+=' wifi_unique_bytes:n wifi_eligible_bytes:n wifi_link_limit'
        specs['fwa_service_observations']+=' matched_independent_tests'
    scope_fields=BASE_SCOPE+(('candidate_cell_token',) if kind=='qualification' else ())
    tokens=tuple(k for k in scope_fields if k not in ('window_start','window_end','direction'))
    fields={}
    for src,ss in specs.items():
        fs={}
        for item in ss.split():
            k,t=item.split(':') if ':' in item else (item,'b')
            unit='bit/s' if k.endswith('_rate') or k.startswith('forecast_') and t=='n' else 'prb_symbol' if k.endswith('_resources') else 'bytes'
            fs[k]=(unit,'integer_vector') if t=='n' else ('flag','binary_vector')
        fs.update(sample_ids=('count','integer_vector'),capture_complete=('flag','bool'),source_qualified=('flag','binary_vector'))
        fs.update({k:('token','token') for k in tokens});fields[src]=fs
    targets={('fwa.exp.'+SLUGS[kind],'e2'):kind.replace('-','_')+'_session_corroboration',('fwa.exp.'+SLUGS[kind],'e3'):kind.replace('-','_')+'_session_discriminator'}
    def eval(b,discriminator=False):
        rows={src:b.values(src,'current',list(fs)) for src,fs in fields.items()}
        flags=[];details=[];seen=set();c=b.criteria
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=c['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient independent premise observations')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and all(row[k]==b.scope[k] for k in tokens) and row['sample_ids']==ids,'incomplete or mismatched exact premise/gateway/path scope')
                _require(len(row['source_qualified'])==n and all(row['source_qualified']),'unqualified source observation')
                for k,vec in row.items():
                    if k in (*tokens,'sample_ids','capture_complete','source_qualified'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'misaligned or conflicting source observation')
                    merged[k]=vec
            eligible=adverse=excluded=0;metrics={}
            for i in range(n):
                x={k:vec[i] for k,vec in merged.items()}
                required=('premise_mapping_verified','profile_verified','service_context_matched','radio_context_matched','gateway_context_matched','local_context_matched','path_verified','transport_context_matched')
                _require(all(x[k] for k in required) and not x['unresolved_bytes'],'unqualified boundary or unresolved payload')
                confounded=not x['active_demand'] or not x['eligible_bytes'] or x['rf_shift'] or x['gateway_limit'] or x['local_limit'] or x['path_changed'] or x['transport_limit']
                if kind=='qualification':
                    _require(all(x[k] for k in ('install_verified','forecast_verified','serving_candidate_verified','config_context_matched','resource_context_matched')) and 0<x['forecast_lower']<=x['forecast_upper'],'unverified forecast/install or invalid interval')
                    confounded=confounded or x['wrong_install'] or x['policy_changed'] or x['load_changed']
                    distance=max(0,x['forecast_lower']-x['measured_rate'],x['measured_rate']-x['forecast_upper'])
                    condition=Fraction(distance,x['forecast_lower'])>=_q(c['deficit_increase'])
                    metrics['forecast_distance_bit_s']=metrics.get('forecast_distance_bit_s',0)+distance
                elif kind=='busy-hour':
                    _require(all(x[k] for k in ('resource_context_matched','grant_context_matched','core_context_matched')) and x['reference_rate']>0 and 0<x['usable_resources'] and x['used_resources']<=x['usable_resources'] and x['radio_unique_bytes']<=x['granted_bytes']<=x['eligible_bytes'],'impossible or unmatched resource/delivery account')
                    confounded=confounded or x['rate_policy'] or x['core_limit']
                    condition=(Fraction(x['used_resources'],x['usable_resources'])>=_q(c['adverse_floor']) and Fraction(x['radio_unique_bytes'],max(1,x['eligible_bytes']))<=1-_q(c['adverse_floor']) and Fraction(x['reference_rate']-x['actual_rate'],x['reference_rate'])>=_q(c['deficit_increase']))
                    for k in ('used_resources','usable_resources','granted_bytes','radio_unique_bytes'):metrics[k]=metrics.get(k,0)+x[k]
                else:
                    _require(all(x[k] for k in ('radio_delivery_matched','bearer_verified','matched_independent_tests')) and x['wifi_unique_bytes']<=x['wifi_eligible_bytes'] and x['wan_unique_bytes']<=x['wan_eligible_bytes'] and x['wifi_eligible_bytes']>0 and x['wan_eligible_bytes']>0,'unmatched local/WAN tests or impossible delivery')
                    # Qualified WAN and local tests have independent denominators:
                    # do not compare byte totals or infer end-to-end packet identity.
                    wan_ratio=Fraction(x['wan_unique_bytes'],x['wan_eligible_bytes'])
                    wifi_ratio=Fraction(x['wifi_unique_bytes'],x['wifi_eligible_bytes'])
                    confounded=confounded or wan_ratio<_q(c['adverse_floor'])
                    condition=bool(x['wifi_link_limit']) and wan_ratio-wifi_ratio>=_q(c['deficit_increase']) and wifi_ratio<=1-_q(c['adverse_floor'])
                    for k in ('wifi_unique_bytes','wifi_eligible_bytes','wan_unique_bytes','wan_eligible_bytes'):metrics[k]=metrics.get(k,0)+x[k]
                if confounded:excluded+=1;continue
                eligible+=1;adverse+=int(condition)
            if discriminator:
                _require(excluded or eligible>=c['min_events'],'insufficient eligible service exposure');flags.append(excluded==0)
            else:
                _require(not excluded and eligible>=c['min_events'],'confounded or insufficient eligible service exposure');flags.append(Fraction(adverse,eligible)>=_q(c['adverse_floor']))
            details.append({'eligible_observations':m(eligible,'count'),'adverse_observations':m(adverse,'count'),'excluded_observations':m(excluded,'count'),
              **{k:m(v, 'bit/s' if k.endswith('bit_s') else 'prb_symbol' if k.endswith('_resources') else 'bytes') for k,v in metrics.items()}})
        return sustain(b,flags,details)
    a,d=targets.values();v=RELEASES[kind]
    return dict(definition_version=f'0.{v-27}.1',definition_schema=f'calculation-definition-v{v:03}',snapshot_schema=f'calculation-snapshot-v{v:03}',
     target_map=targets,required_map={x:set(fields) for x in targets.values()},
     metrics={a:'fwa_'+SLUGS[kind].replace('-','_')+'_corroboration',d:'fwa_'+SLUGS[kind].replace('-','_')+'_discriminator'},
     fields=fields,calculators={a:eval,d:lambda b:eval(b,True)},calculator_prefix='synthetic.calculator.fwa.',
     direction=('DL','UL'),source_prefix='synthetic.',comparison=False,session_scope_fields=scope_fields)
