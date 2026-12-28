"""NR initial access and RRC establishment, qualified synthetic transaction ledgers."""
from .reliability_calculation import *
R=Registry(54)
def deficit(a,b):return (a-b)/a
def chain(x,c):return 0<x.preambles and x.resolved<=x.msg3_decoded<=x.msg3_sent<=x.rar_received<=x.rar_sent<=x.detected<=x.preambles
def four(x,c):return x.mode=='synthetic-four-step'
def access_counts(x,c):return x.intent>0 and x.initiated<=x.intent
R.hypothesis('cell-barred',dict(detected=1,intent=1,initiated=1,barred=0,eligible=1,decoded=1,intentional=0,band_supported=1,synchronized=1,identity_matched=1),dict(initiated=0,barred=1))
R.add('cell-barred',1,lambda x,c:x.detected and x.initiated<x.intent,
      valid=access_counts,access='intent:n initiated:n',rf='detected',metrics={'mean_access_intent_deficit':('fraction',lambda x,c:deficit(x.intent,x.initiated))})
R.add('cell-barred',2,lambda x,c:x.decoded and x.eligible and x.barred and x.initiated<x.intent,
      valid=access_counts,access='intent:n initiated:n eligible',conf='barred',rrc='decoded')
R.add('cell-barred',3,lambda x,c:x.barred and not x.intentional and x.band_supported and x.synchronized and x.identity_matched,
      cap='band_supported',conf='barred intentional',sync='synchronized',topo='identity_matched')

R.hypothesis('uac-deferral',dict(intent=1,initiated=1,deferred=0,category_matched=1,uac_barred=0,wait_active=0,intentional_management=0,demand_active=1),dict(initiated=0,deferred=1,uac_barred=1))
uac=lambda x,c:access_counts(x,c) and x.initiated+x.deferred<=x.intent
R.add('uac-deferral',1,lambda x,c:x.deferred and x.initiated<x.intent,valid=uac,access='intent:n initiated:n',rrc='deferred')
R.add('uac-deferral',2,lambda x,c:x.category_matched and x.uac_barred and x.deferred and x.initiated<x.intent,valid=uac,access='intent:n initiated:n category_matched',conf='uac_barred',rrc='deferred')
R.add('uac-deferral',3,lambda x,c:x.demand_active and x.deferred and not(x.intentional_management or x.wait_active),conf='intentional_management',demand='demand_active',rrc='deferred wait_active')

R.hypothesis('system-information-gap',dict(cell_detected=1,si_required=1,si_acquired=1,intent=1,initiated=1,scheduled=1,rx_quality=12,quality_floor=5,band_supported=1,restricted=0,si_mode='scheduled',inventory_complete=1),dict(si_acquired=0,initiated=0,rx_quality=0))
R.add('system-information-gap',1,lambda x,c:x.cell_detected and x.si_required and not x.si_acquired and x.initiated<x.intent,valid=access_counts,access='intent:n initiated:n',rf='cell_detected',rrc='si_required si_acquired')
R.add('system-information-gap',2,lambda x,c:x.scheduled and x.si_required and not x.si_acquired and x.rx_quality<x.quality_floor,ctrl='scheduled',rf='rx_quality:db quality_floor:db',rrc='si_required si_acquired')
R.add('system-information-gap',3,lambda x,c:x.band_supported and not x.restricted and x.si_mode=='synthetic-scheduled' and not x.si_acquired,valid=lambda x,c:x.inventory_complete and x.si_mode in ('synthetic-scheduled','synthetic-on-demand'),cap='band_supported',conf='restricted si_mode:t',measurement='inventory_complete si_acquired')

R.hypothesis('preamble-undetected',dict(mode='four-step',preambles=2,detected=2,rar_sent=2,rar_received=2,msg3_sent=2,msg3_decoded=2,resolved=2,rx_quality=10,quality_floor=5,beam_matched=1,collision=0,scope_matched=1,inventory_complete=1),dict(detected=0,rar_sent=0,rar_received=0,msg3_sent=0,msg3_decoded=0,resolved=0,rx_quality=0))
R.add('preamble-undetected',1,lambda x,c:x.detected<x.preambles,valid=lambda x,c:four(x,c) and 0<x.preambles and x.detected<=x.preambles,rach='mode:t preambles:n detected:n',metrics={'mean_detection_deficit':('fraction',lambda x,c:deficit(x.preambles,x.detected))})
R.add('preamble-undetected',2,lambda x,c:x.beam_matched and x.detected<x.preambles and x.rx_quality<x.quality_floor,valid=lambda x,c:four(x,c) and 0<x.preambles and x.detected<=x.preambles,beam='beam_matched',rach='mode:t preambles:n detected:n',rf='rx_quality:db quality_floor:db')
R.add('preamble-undetected',3,lambda x,c:x.scope_matched and not x.collision and x.detected<x.preambles and x.rar_sent==x.detected,valid=lambda x,c:four(x,c) and x.inventory_complete and 0<x.preambles and x.rar_sent<=x.detected<=x.preambles,measurement='inventory_complete',rach='mode:t preambles:n detected:n rar_sent:n collision',topo='scope_matched')

R.hypothesis('response-undelivered',dict(mode='four-step',detected=2,rar_sent=2,rar_received=2,scheduled=2,identity_matched=1,inventory_complete=1),dict(rar_received=0))
def rar_valid(x,c):return four(x,c) and 0<x.detected and x.rar_received<=x.rar_sent<=x.detected
R.add('response-undelivered',1,lambda x,c:x.rar_received<x.detected,valid=rar_valid,rach='mode:t detected:n rar_sent:n rar_received:n')
R.add('response-undelivered',2,lambda x,c:x.scheduled==x.detected and x.rar_sent==x.scheduled and x.rar_received<x.rar_sent,valid=lambda x,c:rar_valid(x,c) and x.rar_sent<=x.scheduled<=x.detected,ctrl='scheduled:n',rach='mode:t detected:n rar_sent:n rar_received:n')
R.add('response-undelivered',3,lambda x,c:x.identity_matched and x.rar_received<x.rar_sent,valid=lambda x,c:rar_valid(x,c) and x.inventory_complete,measurement='inventory_complete identity_matched',rach='mode:t detected:n rar_sent:n rar_received:n')

R.hypothesis('msg3-incomplete',dict(mode='four-step',rar_received=2,msg3_sent=2,msg3_decoded=2,grant_count=2,ul_quality=12,quality_floor=5,resolved=2,inventory_complete=1),dict(msg3_decoded=0,resolved=0,ul_quality=0))
def msg3valid(x,c):return four(x,c) and 0<x.rar_received and x.msg3_decoded<=x.msg3_sent<=x.rar_received
R.add('msg3-incomplete',1,lambda x,c:x.msg3_decoded<x.rar_received,valid=msg3valid,rach='mode:t rar_received:n msg3_sent:n msg3_decoded:n')
R.add('msg3-incomplete',2,lambda x,c:x.grant_count==x.rar_received and x.msg3_sent==x.grant_count and x.msg3_decoded<x.msg3_sent and x.ul_quality<x.quality_floor,valid=lambda x,c:msg3valid(x,c) and x.msg3_sent<=x.grant_count<=x.rar_received,ctrl='grant_count:n',rach='mode:t rar_received:n msg3_sent:n msg3_decoded:n',rf='ul_quality:db quality_floor:db')
R.add('msg3-incomplete',3,lambda x,c:x.msg3_decoded<x.rar_received and x.resolved==x.msg3_decoded,valid=lambda x,c:msg3valid(x,c) and x.inventory_complete and x.resolved<=x.msg3_decoded,measurement='inventory_complete',rach='mode:t rar_received:n msg3_sent:n msg3_decoded:n resolved:n')

R.hypothesis('contention-unresolved',dict(mode='four-step',msg3_decoded=2,resolution_sent=2,resolved=2,dl_observed=2,identity_matched=1,inventory_complete=1),dict(resolved=0))
def resolutionvalid(x,c):return four(x,c) and 0<x.msg3_decoded and x.resolved<=x.resolution_sent<=x.msg3_decoded
R.add('contention-unresolved',1,lambda x,c:x.resolved<x.msg3_decoded,valid=resolutionvalid,rach='mode:t msg3_decoded:n resolution_sent:n resolved:n')
R.add('contention-unresolved',2,lambda x,c:x.resolution_sent==x.msg3_decoded and x.resolved<x.resolution_sent,valid=resolutionvalid,rach='mode:t msg3_decoded:n resolution_sent:n resolved:n')
R.add('contention-unresolved',3,lambda x,c:x.identity_matched and x.dl_observed==x.resolution_sent and x.resolved<x.msg3_decoded,valid=lambda x,c:resolutionvalid(x,c) and x.inventory_complete and x.dl_observed<=x.resolution_sent,ctrl='dl_observed:n',measurement='inventory_complete',rach='mode:t msg3_decoded:n resolution_sent:n resolved:n',topo='identity_matched')

R.hypothesis('two-step-incomplete',dict(mode='two-step',attempted=2,msga_payload=2,msgb_received=2,direct_success=2,fallback_started=0,fallback_success=0,failed=0,inventory_complete=1),dict(msgb_received=0,direct_success=0,failed=2))
def two(x,c):return x.mode=='synthetic-two-step' and x.attempted>0 and x.msga_payload<=x.attempted and x.msgb_received<=x.msga_payload and x.direct_success+x.fallback_started<=x.msgb_received and x.fallback_success<=x.fallback_started and x.direct_success+x.fallback_success+x.failed==x.attempted
R.add('two-step-incomplete',1,lambda x,c:x.failed>0,valid=two,rach='mode:t attempted:n msga_payload:n msgb_received:n direct_success:n fallback_started:n fallback_success:n failed:n',metrics={'mean_failed_access_share':('fraction',lambda x,c:x.failed/x.attempted)})
R.add('two-step-incomplete',2,lambda x,c:x.msga_payload>x.msgb_received and x.failed>0,valid=two,rach='mode:t attempted:n msga_payload:n msgb_received:n direct_success:n fallback_started:n fallback_success:n failed:n')
R.add('two-step-incomplete',3,lambda x,c:x.failed>0 and x.fallback_started==x.fallback_success,valid=lambda x,c:two(x,c) and x.inventory_complete,measurement='inventory_complete',rach='mode:t attempted:n msga_payload:n msgb_received:n direct_success:n fallback_started:n fallback_success:n failed:n')

R.hypothesis('rrc-request-unseen',dict(request_sent=1,request_received=1,access_completed=1,deferred=0,reject_received=0,inventory_complete=1),dict(request_received=0))
R.add('rrc-request-unseen',1,lambda x,c:x.request_sent and not x.request_received,valid=lambda x,c:x.request_received<=x.request_sent,rrc='request_sent request_received')
R.add('rrc-request-unseen',2,lambda x,c:x.access_completed and x.request_sent and not x.request_received,valid=lambda x,c:x.request_received<=x.request_sent,rach='access_completed',rrc='request_sent request_received')
R.add('rrc-request-unseen',3,lambda x,c:not(x.deferred or x.reject_received) and x.request_sent and not x.request_received,valid=lambda x,c:x.inventory_complete and x.request_received<=x.request_sent and x.reject_received<=x.request_received,access='deferred',measurement='inventory_complete',rrc='request_sent request_received reject_received')

R.hypothesis('rrc-reject',dict(procedure='setup',request_received=1,reject_sent=0,reject_received=0,setup_received=1,resource_used=3,resource_available=10,policy_allowed=1,access_completed=1,wait_ms=0),dict(reject_sent=1,reject_received=1,setup_received=0,resource_used=10,wait_ms=200))
def reject_valid(x,c):return x.procedure=='synthetic-setup' and x.reject_received<=x.reject_sent<=x.request_received and x.setup_received+x.reject_received<=x.request_received
R.add('rrc-reject',1,lambda x,c:x.reject_received,valid=reject_valid,rrc='procedure:t request_received reject_sent reject_received setup_received')
R.add('rrc-reject',2,lambda x,c:x.reject_received and x.policy_allowed and x.resource_used/x.resource_available>=c.admission_pressure,valid=lambda x,c:reject_valid(x,c) and 0<x.resource_available and x.resource_used<=x.resource_available,admission='resource_used:n resource_available:n',conf='policy_allowed',rrc='procedure:t request_received reject_sent reject_received setup_received',metrics={'mean_resource_occupancy':('fraction',lambda x,c:x.resource_used/x.resource_available)})
R.add('rrc-reject',3,lambda x,c:x.access_completed and x.reject_received and x.wait_ms>0,valid=reject_valid,rach='access_completed',rrc='procedure:t request_received reject_sent reject_received setup_received wait_ms:ms')
FAMILY=R.family
