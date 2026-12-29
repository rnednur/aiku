"""Original directional stream-scoped media-gap predicates; metadata only."""
from fractions import Fraction
from .calculation import _require,_q
from .calculation_v038 import sustain,m

FIELDS={
 'sip_events':{'dialog_verified':('flag','binary_vector'),'early_media':('flag','binary_vector')},
 'media_negotiation':{'direction_expected':('flag','binary_vector'),'hold':('flag','binary_vector'),'mute':('flag','binary_vector')},
 'bearer_inventory':{'path_verified':('flag','binary_vector'),'direction_matched':('flag','binary_vector')},
 'delivery_outcomes':{'generated':('flag','binary_vector'),'received':('flag','binary_vector'),'lost':('flag','binary_vector'),'unknown':('flag','binary_vector')},
 'rtp_receiver_reports':{'received':('flag','binary_vector'),'receiver_verified':('flag','binary_vector'),'dtx':('flag','binary_vector')},
 'media_boundary_reports':{'boundary_seen':('flag','binary_vector'),'boundary_verified':('flag','binary_vector')},
}
for f in FIELDS.values():f.update(sample_ids=('count','integer_vector'),session=('token','token'),stream=('token','token'),capture_complete=('flag','bool'))
TARGETS={('ims.voice.media-one-way','e2'):'stream_media_corroboration',('ims.voice.media-one-way','e3'):'stream_media_discriminator'}

def evaluate(b,discriminator=False):
    columns={src:b.values(src,'current',list(fields)) for src,fields in FIELDS.items()}
    flags=[];details=[];seen=set()
    for group in zip(*columns.values()):
        merged={};ids=group[0]['sample_ids'];n=len(ids)
        _require(n>=b.criteria['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'invalid or insufficient distinct media observations')
        seen.update(ids)
        for row in group:
            _require(row['capture_complete'] and row['session']==b.scope['session_token'] and row['stream']==b.scope['stream_token'] and row['sample_ids']==ids,'incomplete or unmatched stream capture')
            for key,vector in row.items():
                if key in ('sample_ids','session','stream','capture_complete'):continue
                _require(len(vector)==n,'misaligned stream metadata')
                if key in merged:_require(vector==merged[key],'independent receiver outcome conflict')
                else:merged[key]=vector
        generated=received=lost=before_boundary=after_boundary=excluded=0
        for i in range(n):
            x={k:_q(v[i]) for k,v in merged.items()}
            _require(x['dialog_verified'] and x['path_verified'] and x['direction_matched'] and x['receiver_verified'] and x['boundary_verified'],'unqualified dialog, path or independent receiver boundary')
            _require(x['received']+x['lost']+x['unknown']==x['generated'] and not x['unknown'] and x['received']<=x['boundary_seen']<=x['generated'],'inconsistent or unresolved packet outcome')
            if not x['direction_expected'] or x['hold'] or x['mute'] or x['dtx'] or x['early_media']:
                excluded+=1;continue
            generated+=int(x['generated']);received+=int(x['received']);lost+=int(x['lost'])
            before_boundary+=int(x['generated']-x['boundary_seen']);after_boundary+=int(x['boundary_seen']-x['received'])
        if discriminator:
            _require(excluded>0 or generated>=b.criteria['min_events'],'insufficient known generation')
            flags.append(excluded==0)
        else:
            _require(excluded==0 and generated>=b.criteria['min_events'],'ineligible direction or insufficient known generation')
            flags.append(received==0 and lost==generated)
        details.append({k:m(Fraction(v),'count') for k,v in [('generated',generated),('received',received),('lost',lost),('before_boundary',before_boundary),('after_boundary',after_boundary),('excluded',excluded)]})
    return sustain(b,flags,details)

FAMILY=dict(definition_version='0.48.1',definition_schema='calculation-definition-v075',snapshot_schema='calculation-snapshot-v075',
 target_map=TARGETS,required_map={s:set(FIELDS) for s in TARGETS.values()},
 metrics={'stream_media_corroboration':'voice_media_one_way_corroboration','stream_media_discriminator':'voice_media_one_way_discriminator'},
 fields=FIELDS,calculators={'stream_media_corroboration':evaluate,'stream_media_discriminator':lambda b:evaluate(b,True)},
 calculator_prefix='synthetic.calculator.voice.',direction=('DL','UL'),source_prefix='synthetic.',comparison=False,
 session_scope_fields=('session_token','stream_token','window_start','window_end','direction'))
