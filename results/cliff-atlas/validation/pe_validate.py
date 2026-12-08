"""Differential test: our model (model.py, identical to the Lean model) vs PolicyEngine-US.
Run with the PolicyEngine venv:  /tmp/pe/venv/bin/python pe_validate.py"""
import sys, json
sys.path.insert(0, './lean-frontiers/cliff-atlas')
import model as M
from policyengine_us import Simulation

COUNTY = {'TX': 'HARRIS_COUNTY_TX', 'PA': 'PHILADELPHIA_COUNTY_PA'}
Y = 2026

def situation(state, hh, e):
    (status,), adults, kids, married = M.HH[hh]
    people, members = {}, []
    for i, a in enumerate(adults):
        p = f'adult{i}'
        people[p] = {'age': {Y: a}, 'employment_income': {Y: e if i == 0 else 0}}
        members.append(p)
    for i, a in enumerate(kids):
        p = f'kid{i}'
        people[p] = {'age': {Y: a}, 'is_tax_unit_dependent': {Y: True}}
        members.append(p)
    people['adult0']['rent'] = {Y: 12 * M.RENT}
    return {
        'people': people,
        'tax_units': {'tu': {'members': members}},
        'families': {'f': {'members': members}},
        'marital_units': ({'mu': {'members': ['adult0', 'adult1']}} if married else {'mu': {'members': ['adult0']}}),
        'spm_units': {'s': {'members': members, 'takes_up_snap_if_eligible': {Y: True},
                             'has_heating_cooling_expense': {Y: True}}},
        'households': {'h': {'members': members, 'state_code': {Y: state}, 'county_str': {Y: COUNTY[state]}}},
    }

VARS_TU = ['income_tax', 'income_tax_before_credits', 'eitc', 'refundable_ctc', 'non_refundable_ctc',
           'aca_ptc', 'slcsp', 'state_income_tax']
def pe_calc(state, hh, e):
    sim = Simulation(situation=situation(state, hh, e))
    out = {}
    for v in VARS_TU:
        try: out[v] = float(sim.calculate(v, Y).sum())
        except Exception as ex: out[v] = f'ERR {type(ex).__name__}'
    try: out['snap'] = float(sim.calculate('snap', Y).sum())
    except Exception as ex: out['snap'] = f'ERR {ex}'
    for v in ['is_medicaid_eligible', 'is_chip_eligible']:
        try: out[v] = [bool(x) for x in sim.calculate(v, Y)]
        except Exception as ex: out[v] = f'ERR {type(ex).__name__}'
    return out

def ours(state, hh, e):
    (status,), adults, kids, married = M.HH[hh]
    k = len(kids); n = len(adults) + k
    E = M.F(e)
    ti = max(M.F(0), E - M.STD[status]); t = M.bracket_tax(status, ti)
    ctc = M.F(2200 * k); nonref = min(ctc, t)
    actc = min(ctc - nonref, M.F(1700 * k), M.F(15, 100) * max(M.F(0), E - 2500))
    ei = M.eitc(status, k, E)
    return {'income_tax': float(t - nonref - actc - ei), 'income_tax_before_credits': float(t),
            'eitc': float(ei), 'refundable_ctc': float(actc), 'non_refundable_ctc': float(nonref),
            'snap': float(12 * M.snap_month(state, n, E)),
            'state_income_tax': float(M.pa_tax(married, k, e, ei)) if state == 'PA' else 0.0}

POINTS = [('TX', 'single40', 12000), ('TX', 'single40', 20000), ('TX', 'single40', 25000), ('TX', 'single40', 40000),
          ('TX', 'single60', 62600), ('TX', 'single60', 62601),
          ('TX', 'parent1', 20000), ('TX', 'parent2', 30000), ('TX', 'parent2', 45000), ('TX', 'couple2', 50000),
          ('PA', 'single40', 15000), ('PA', 'single40', 25000), ('PA', 'parent1', 35000),
          ('PA', 'parent2', 40000), ('PA', 'parent2', 60000), ('PA', 'couple2', 50000), ('PA', 'couple2', 100000)]

if __name__ == '__main__':
    rows = []
    for st, hh, e in POINTS:
        pe = pe_calc(st, hh, e); us = ours(st, hh, e)
        (status,), adults, kids, married = M.HH[hh]; n = len(adults) + len(kids)
        if isinstance(pe['slcsp'], float):
            us['aca_ptc_at_pe_slcsp'] = float(M.ptc(n, M.F(e), M.F(pe['slcsp']).limit_denominator(100)))
        rows.append({'state': st, 'hh': hh, 'e': e, 'pe': pe, 'ours': us})
        print(json.dumps(rows[-1]))
    json.dump(rows, open('./lean-frontiers/cliff-atlas/validation/pe_results.json', 'w'), indent=1)
