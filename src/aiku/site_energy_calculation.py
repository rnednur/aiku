"""Read-only site energy/accounting evidence over qualified, normalized synthetic observations.

No physical controls, tariff pricing, individual tracking or investment selection.
"""
from .temporal_calculation import *
from .mc_calculation import _field
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q
T.update(kwh=('kWh','bounded_numeric_vector'),watts=('W','bounded_numeric_vector'),
         gb=('GB','bounded_numeric_vector'),celsius=('degC','bounded_numeric_vector'),
         kwhgb=('kWh/GB','bounded_numeric_vector'))
HISTORICAL={'meter-boundary-gap','energy-per-gb','energy-per-active-user','idle-baseload',
            'cooling-overhead','low-utilization','coverage-obligation','sector-band-imbalance',
            'sleep-opportunity','cluster-energy-comparison','post-saving-service-gap','investment-priority-gap'}
class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.criteria['rf_drop_db']=5
            self.add_group('anomaly',None,all_valid,{},energy='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('energy','service'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible energy/service discrepancy ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('nr.rel.','site.en.'),e):op for (u,e),op in f['target_map'].items() if u.removeprefix('nr.rel.') not in HISTORICAL}
        f['calculator_prefix']='synthetic.calculator.site_energy.'
        f['metrics']={op:'site_energy_anomaly_observed' if op=='anomaly' else 'site_energy_'+op for op in self.groups}
        return f

def EnergyUnit(meter,metadata):
    """Independently normalized W and complete seconds -> kWh, exactly."""
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((meter,'mean_power_w','watts',12000,12000),(metadata,'duration_s','sec',300,300),(meter,'reported_kwh','kwh',1,1000)))
    def expected(x,c):return _q(x.mean_power_w)*_q(x.duration_s)/3600000
    def valid(x,c):return x.mean_power_w>0 and 0<x.duration_s<=c.bin_seconds
    def discrepancy(x,c):return _q(x.reported_kwh)-expected(x,c)
    return Clause(fs,lambda x,c:abs(discrepancy(x,c))/expected(x,c)>=_q(c.deficit_increase),valid,{'integrated_energy_kwh':('kWh',expected),'reported_minus_integrated_kwh':('kWh',discrepancy)})

def MeterCounter(meter,state):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((meter,'register_before','kwh',100,990),(meter,'register_after','kwh',150,10),(meter,'reported_interval_kwh','kwh',50,980),(state,'register_modulus','kwh',1000,1000)))
    def expected(x,c):return (_q(x.register_after)-_q(x.register_before))%_q(x.register_modulus)
    def valid(x,c):return 0<x.register_modulus and max(x.register_before,x.register_after)<x.register_modulus
    return Clause(fs,lambda x,c:x.register_after<x.register_before and abs(_q(x.reported_interval_kwh)-expected(x,c))>=_q(c.deficit_increase)*max(1,expected(x,c)),valid,{'qualified_rollover_energy_kwh':('kWh',expected),'reported_interval_error_kwh':('kWh',lambda x,c:_q(x.reported_interval_kwh)-expected(x,c))})

def MeterBalance(meter,other,overlap=False):
    """Reconcile exact input to known components and qualified signed flows.
    The residual is not assigned to an unmetered device."""
    fs=tuple(_field(s+':'+k,'kwh',n,a) for s,k,n,a in ((meter,'parent_input',100,100),(other,'child_sum',80,130 if overlap else 40),(other,'known_loss',10,10),(other,'export_or_storage',10,10)))
    def residual(x,c):return _q(x.parent_input)-_q(x.child_sum)-_q(x.known_loss)-_q(x.export_or_storage)
    def valid(x,c):return x.parent_input>0 and x.known_loss+x.export_or_storage<=x.parent_input
    return Clause(fs,lambda x,c:(-residual(x,c) if overlap else residual(x,c))/_q(x.parent_input)>=_q(c.deficit_increase),valid,{'unreconciled_energy_kwh':('kWh',residual)})

def Intensity(meter,volume,kind='gb'):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((meter,'measured_energy','kwh',10,20),(meter,'reference_energy','kwh',10,10),(volume,'measured_exposure',kind,10,10),(volume,'reference_exposure',kind,10,10)))
    def valid(x,c):return min(x.measured_exposure,x.reference_exposure)>0 and x.reference_energy>0
    def current(x,c):return _q(x.measured_energy)/_q(x.measured_exposure)
    def ref(x,c):return _q(x.reference_energy)/_q(x.reference_exposure)
    unit='kWh/GB' if kind=='gb' else 'kWh/count'
    return Clause(fs,lambda x,c:(current(x,c)-ref(x,c))/ref(x,c)>=_q(c.deficit_increase),valid,{'energy_intensity':(unit,current),'reference_intensity':(unit,ref)})

def Slope(meter,demand):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((meter,'low_load_energy','kwh',10,10),(meter,'high_load_energy','kwh',20,30),(demand,'low_load_gb','gb',10,10),(demand,'high_load_gb','gb',20,20),(meter,'reference_slope','kwhgb',1,1)))
    def valid(x,c):return x.high_load_gb>x.low_load_gb and x.high_load_energy>=x.low_load_energy and x.reference_slope>0
    def slope(x,c):return (_q(x.high_load_energy)-_q(x.low_load_energy))/(_q(x.high_load_gb)-_q(x.low_load_gb))
    return Clause(fs,lambda x,c:abs(slope(x,c)-_q(x.reference_slope))/_q(x.reference_slope)>=_q(c.deficit_increase),valid,{'conditional_load_energy_slope':('kWh/GB',slope)})

def ConversionLoss(meter):
    fs=tuple(_field(meter+':'+k,'kwh',n,a) for k,n,a in (('ac_input',100,100),('dc_output',90,60),('reference_ac_input',100,100),('reference_dc_output',90,90)))
    def valid(x,c):return min(x.ac_input,x.reference_ac_input)>0 and x.dc_output<=x.ac_input and x.reference_dc_output<=x.reference_ac_input
    def loss(x,c):return 1-_q(x.dc_output)/_q(x.ac_input)
    def delta(x,c):return loss(x,c)-(1-_q(x.reference_dc_output)/_q(x.reference_ac_input))
    return Clause(fs,lambda x,c:delta(x,c)>=_q(c.deficit_increase),valid,{'conversion_loss_fraction':('fraction',loss),'loss_fraction_increase':('fraction',delta)})

def ChargingContribution(meter,state):
    fs=tuple(_field(s+':'+k,'kwh',n,a) for s,k,n,a in ((meter,'input_energy',100,140),(meter,'reference_energy',100,100),(state,'storage_charge_energy',0,40)))
    def valid(x,c):return x.reference_energy>0 and x.storage_charge_energy<=x.input_energy
    def residual(x,c):return _q(x.input_energy)-_q(x.reference_energy)-_q(x.storage_charge_energy)
    return Clause(fs,lambda x,c:_q(x.storage_charge_energy)/_q(x.reference_energy)>=_q(c.deficit_increase) and abs(residual(x,c))<=_q(c.deficit_increase)*_q(x.reference_energy),valid,{'charge_adjusted_energy_change_kwh':('kWh',residual)})

def Rebound(meter):
    fs=tuple(_field(meter+':'+k,'kwh',n,a) for k,n,a in (('local_before',100,100),('local_after',60,60),('recipient_before',100,100),('recipient_after',100,145)))
    def valid(x,c):return x.local_before>0 and x.recipient_before>0
    def net(x,c):return _q(x.local_after)+_q(x.recipient_after)-_q(x.local_before)-_q(x.recipient_before)
    return Clause(fs,lambda x,c:x.local_after<x.local_before and x.recipient_after>x.recipient_before and net(x,c)>=0,valid,{'net_cluster_energy_change_kwh':('kWh',net)})

def ModelResidual(meter,model):
    fs=tuple(_field(s+':'+k,'kwh',n,a) for s,k,n,a in ((meter,'measured_kwh',100,140),(model,'expected_kwh',100,100),(model,'lower_kwh',90,90),(model,'upper_kwh',110,110)))
    def valid(x,c):return x.lower_kwh<=x.expected_kwh<=x.upper_kwh and x.expected_kwh>0
    def delta(x,c):return _q(x.measured_kwh)-_q(x.expected_kwh)
    return Clause(fs,lambda x,c:(x.measured_kwh<x.lower_kwh or x.measured_kwh>x.upper_kwh) and abs(delta(x,c))/_q(x.expected_kwh)>=_q(c.deficit_increase),valid,{'signed_energy_residual_kwh':('kWh',delta)})

def Allocation(meter,policy):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((meter,'parent_kwh','kwh',100,100),(policy,'share_a','f',.5,.7),(policy,'share_b','f',.5,.7)))
    def excess(x,c):return _q(x.parent_kwh)*(_q(x.share_a)+_q(x.share_b)-1)
    return Clause(fs,lambda x,c:excess(x,c)>0,lambda x,c:x.parent_kwh>0,{'allocated_excess_kwh':('kWh',excess)})

def BenefitOverlap(scenario):
    fs=tuple(_field(scenario+':'+k,'kwh',n,a) for k,n,a in (('candidate_a_saving',40,40),('candidate_b_saving',40,40),('joint_saving',80,50)))
    def extra(x,c):return _q(x.candidate_a_saving)+_q(x.candidate_b_saving)-_q(x.joint_saving)
    return Clause(fs,lambda x,c:extra(x,c)>=_q(c.deficit_increase)*max(1,_q(x.joint_saving)),all_valid,{'nonadditive_saving_overstatement_kwh':('kWh',extra)})

def Headroom(demand,budget):
    fs=tuple(_field(s+':'+k,'prb',n,a) for s,k,n,a in ((demand,'displaced_demand',20,60),(budget,'recipient_usable',100,100),(budget,'recipient_used',60,60)))
    def valid(x,c):return 0<x.recipient_usable and x.recipient_used<=x.recipient_usable
    def deficit(x,c):return x.displaced_demand-(x.recipient_usable-x.recipient_used)
    return Clause(fs,lambda x,c:deficit(x,c)>0,valid,{'recipient_resource_shortfall':('prb_symbol',deficit)})

def MixAdjusted(energy,volume):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((volume,'current_dl_share','f',.8,.4),(volume,'reference_dl_share','f',.8,.8),(energy,'raw_intensity_gap','kwhgb',.01,.5),(energy,'matched_intensity_gap','kwhgb',.01,.05)))
    def valid(x,c):return x.raw_intensity_gap>0 and x.matched_intensity_gap<=x.raw_intensity_gap
    def attenuation(x,c):return 1-_q(x.matched_intensity_gap)/_q(x.raw_intensity_gap)
    return Clause(fs,lambda x,c:abs(_q(x.current_dl_share)-_q(x.reference_dl_share))>=_q(c.deficit_increase) and attenuation(x,c)>=_q(c.adverse_floor),valid,{'direction_mix_gap_attenuation':('fraction',attenuation)})
