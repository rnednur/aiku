"""Historical exact session/path directional loss; no packet content or subscriber data."""
from fractions import Fraction
from .calculation import _require
from .calculation_v038 import sustain,m

def family(kind):
    upf=kind=='upf'
    slug='upf-forwarding-gap' if upf else 'transport-boundary-loss'
    v=83 if upf else 80
    specs={
        'session_path_inventory':'path_verified path_changed',
        'path_interface_inventory':'boundary_verified',
        'transport_measurements':'segment_verified nonlocal_loss policy_discard',
        'delivery_outcomes':'sent delivered lost unresolved',
        'packet_timing':'timeout_verified late_arrival clock_verified',
        'bearer_inventory':'bearer_verified',
        'demand':'eligible',
    }
    if upf:specs.update(core_user_plane='ingress_seen egress_seen rule_verified',qos_profiles='intended_gate',session_events='anchor_changed')
    else:specs.update(interface_traffic='ingress_seen egress_seen',radio_delivery='radio_loss')
    fields={s:{k:('flag','binary_vector') for k in fs.split()} for s,fs in specs.items()}
    for fs in fields.values():fs.update(sample_ids=('count','integer_vector'),session=('token','token'),path=('token','token'),capture_complete=('flag','bool'))
    targets={('net.path.'+slug,'e2'):kind+'_session_corroboration',('net.path.'+slug,'e3'):kind+'_session_discriminator'}
    def evaluate(b,discriminator=False):
        rows={s:b.values(s,'current',list(fs)) for s,fs in fields.items()}
        flags=[];details=[];seen=set()
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=b.criteria['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient packet identity')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and row['session']==b.scope['session_token'] and row['path']==b.scope['path_token'] and row['sample_ids']==ids,'incomplete or unmatched session/path capture')
                for k,vec in row.items():
                    if k in ('sample_ids','session','path','capture_complete'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'inconsistent aligned packet observations')
                    merged[k]=vec
            eligible=loss=excluded=0
            for i in range(n):
                x={k:vec[i] for k,vec in merged.items()}
                _require(all(x[k] for k in ('path_verified','boundary_verified','segment_verified','timeout_verified','clock_verified','bearer_verified')),'unqualified boundary or timing')
                if upf:_require(x['rule_verified'],'unknown effective UPF rule')
                _require(x['sent']==x['delivered']+x['lost']+x['unresolved'] and not x['unresolved'] and x['delivered']<=x['egress_seen']<=x['ingress_seen']<=x['sent'],'unresolved or inconsistent packet outcome')
                if not x['eligible'] or x['path_changed'] or x['nonlocal_loss'] or x['policy_discard'] or x['late_arrival'] or (upf and (x['intended_gate'] or x['anchor_changed'])) or (not upf and x['radio_loss']):
                    excluded+=1;continue
                eligible+=x['ingress_seen']
                loss+=int(x['ingress_seen'] and not x['egress_seen'] and x['lost'])
            if discriminator:
                _require(excluded>0 or eligible>=b.criteria['min_events'],'insufficient known eligible ingress')
                flags.append(excluded==0)
            else:
                _require(not excluded and eligible>=b.criteria['min_events'],'ineligible or insufficient known ingress')
                flags.append(Fraction(loss,eligible)>=Fraction(str(b.criteria['deficit_increase'])))
            details.append({'eligible_ingress':m(eligible,'count'),'confirmed_segment_loss':m(loss,'count'),'excluded':m(excluded,'count')})
        return sustain(b,flags,details)
    a,c=targets.values()
    return dict(definition_version=f'0.{v-27}.1',definition_schema=f'calculation-definition-v{v:03}',snapshot_schema=f'calculation-snapshot-v{v:03}',
        target_map=targets,required_map={x:set(fields) for x in targets.values()},
        metrics={a:'path_'+slug.replace('-','_')+'_corroboration',c:'path_'+slug.replace('-','_')+'_discriminator'},fields=fields,
        calculators={a:evaluate,c:lambda b:evaluate(b,True)},calculator_prefix='synthetic.calculator.path.',direction=('DL','UL'),
        source_prefix='synthetic.',comparison=False,session_scope_fields=('session_token','path_token','window_start','window_end','direction'))
