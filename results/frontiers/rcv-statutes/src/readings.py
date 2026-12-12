"""Catalogue of statutory readings compared in this project (see RESULT.md).

Each entry: key -> (jurisdiction, clause, n_candidates, extra ballot features, R1, R2,
               label1, label2)
Candidates are 0..n-1 printed as A,B,C,D,E. Candidate 8 is printed 'X' (excluded).
"""
X = 8

MAINE_STATE = dict(ballot='state', maxskip=1, ovcount='all')
MAINE_RULE = dict(ballot='truncate', maxskip=1)          # rule 535 s.4(2)(B)(1)
RCTAB_ME = dict(ballot='truncate', maxskip=1)            # RCTab exhaustImmediately, maxSkip=1
ALASKA_STOP = dict(ballot='stop', maxskip=1, ovcount='all')

READINGS = {
    # 1. Maine/Hawaii: statutory 'exhausted ballot' definition evaluated each round
    #    vs. the Secretary of State rule / RCTab 'exhaust immediately'.
    'ME_overvote_rule_vs_statute': dict(
        juris='Maine 21-A s.723-A(1)(D),(2) vs 29-250 CMR ch.535 s.4(2)(B)(1)',
        n=5, feats=['ov2fixed'],
        R1=MAINE_STATE, R2=MAINE_RULE,
        L1='statute (overvote at highest continuing ranking)',
        L2='SoS rule / RCTab exhaustImmediately (overvote truncates)'),
    'HI_ME_revival': dict(
        juris='Hawaii HRS 11-100(b)(2),(e); Maine 723-A(2): stateless vs Stop',
        n=4, feats=['ov1'],
        R1=MAINE_STATE, R2=ALASKA_STOP,
        L1='stateless (each round from scratch)', L2='Stop (inactive stays inactive)'),
    'AK_stop_vs_truncate': dict(
        juris='Alaska AS 15.15.350(e)(1),(g)(2): Stop vs Truncate',
        n=5, feats=['ov2fixed'],
        R1=ALASKA_STOP, R2=dict(ballot='truncate', maxskip=1),
        L1='Stop', L2='Truncate (published Alaska reports / RCTab)'),
    'ME_overvote_count': dict(
        juris='Maine/Alaska/Hawaii: overvote counts eliminated marks or not',
        n=4, feats=['ov2fixed'],
        R1=dict(ballot='stop', maxskip=1, ovcount='all'),
        R2=dict(ballot='stop', maxskip=1, ovcount='cont'),
        L1='overvote = >1 candidate marked', L2='overvote = >1 continuing candidate marked'),
    # 2. Maine 2-A excluded candidates vs definition D
    'ME_2A_vs_D': dict(
        juris='Maine 723-A(2-A) vs (1)(D) (PL 2025 c.363)',
        n=3, feats=['xskip2'],
        R1=dict(ballot='state', maxskip=1, excluded=frozenset([X]), rule2A=True),
        R2=dict(ballot='state', maxskip=1, excluded=frozenset([X]), rule2A=False),
        L1='2-A overrides (count for next continuing)', L2='definition D (two skips exhaust) = RCTab'),
    # 3. Minneapolis repeat candidate ranking
    'MPLS_repeat': dict(
        juris='Minneapolis 167.20 "repeat candidate ranking" + 167.60(c)(2)',
        n=3, feats=['dupbullet'],
        R1=dict(ballot='skipov', maxskip=None, dup='first'),
        R2=dict(ballot='skipov', maxskip=None, dup='mpls_all'),
        L1='only later repeats passed over', L2='every ranking of a repeated candidate passed over'),
    # 4. Minneapolis ordinance vs RCTab test config '2013_minneapolis_mayor'
    'MPLS_vs_rctab_cfg': dict(
        juris='Minneapolis 167.60(c)(2) vs RCTab 2013_minneapolis_mayor config',
        n=3, feats=['ov1'],
        R1=dict(ballot='skipov', maxskip=None),
        R2=dict(ballot='truncate', maxskip=1),
        L1='ordinance (skip overvotes, no skip limit)', L2='RCTab test config (exhaustImmediately, maxSkip=1)'),
    # 5. Batch elimination ('mathematically impossible') readings
    'NYC_batch_le_vs_rctab': dict(
        juris='NYC Charter 1057-g(a),(e)(2)(b) vs RCTab batch elimination',
        n=5, feats=[],
        R1=dict(ballot='truncate', maxskip=None, batch=('imp', 'L', 'le', False, True, 'with_last')),
        R2=dict(ballot='truncate', maxskip=None, batch='rctab'),
        L1='Charter (aggregate reading, "not enough to surpass")', L2='RCTab batchElimination'),
    'NYC_batch_P_vs_L': dict(
        juris='NYC Charter 1057-g(a) "votes that could possibly be transferred"',
        n=5, feats=[],
        R1=dict(ballot='truncate', maxskip=None, batch=('imp', 'P', 'le', False, True, 'with_last')),
        R2=dict(ballot='truncate', maxskip=None, batch=('imp', 'L', 'le', False, True, 'with_last')),
        L1='ballot-level reading', L2='aggregate reading'),
    'HI_batch_P_vs_none': dict(
        juris='Hawaii HRS 11-100(d)(2),(e) batch (ballot-level reading, clause (2)) vs no batch',
        n=5, feats=[],
        R1=dict(ballot='state', maxskip=1, batch=('imp', 'P', 'le', True, False, 'instead')),
        R2=dict(ballot='state', maxskip=1),
        L1='batch elimination (ballot-level reading)', L2='one-at-a-time'),
    'MPLS_batch_P_vs_L': dict(
        juris='Minneapolis 167.20 "mathematically impossible" + 167.60(c)(1)b',
        n=5, feats=[],
        R1=dict(ballot='skipov', maxskip=None, batch=('imp', 'P', 'lt', True, False, 'mpls')),
        R2=dict(ballot='skipov', maxskip=None, batch=('imp', 'L', 'lt', True, False, 'mpls')),
        L1='ballot-level reading', L2='aggregate reading'),
    'HI_batch_L_le_vs_none': dict(
        juris='Hawaii HRS 11-100(d)(2): batch (aggregate, "not enough to surpass") vs one-at-a-time',
        n=4, feats=[],
        R1=dict(ballot='state', maxskip=1, batch=('imp', 'L', 'le', True, False, 'instead')),
        R2=dict(ballot='state', maxskip=1),
        L1='batch elimination', L2='one-at-a-time with lot'),
}

# Batch elimination is NOT outcome-neutral for history-dependent ballot readings
READINGS['RCTAB_batch_multicont'] = dict(
    juris='RCTab: batchElimination on/off with overvoteRule=exhaustIfMultipleContinuing',
    n=5, feats=['ov2ll'],
    R1=dict(ballot='multicont', maxskip=None, batch='rctab'),
    R2=dict(ballot='multicont', maxskip=None),
    L1='batch elimination (RCTab rule)', L2='one at a time')
READINGS['STOP_batch_strict'] = dict(
    juris='Stop reading (Alaska-style) with strict bottom-block batch vs one at a time (Hawaii permits batch)',
    n=5, feats=['ov2ll'],
    R1=dict(ballot='stop', maxskip=1, batch='rctab'),
    R2=dict(ballot='stop', maxskip=1),
    L1='Stop + strict batch', L2='Stop, one at a time')
