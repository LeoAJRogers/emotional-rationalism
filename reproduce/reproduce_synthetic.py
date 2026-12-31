"""One-command reproduction of the public synthetic and exact results (ER #39, synthetic path).

Run from the repository root:

    python3 -I reproduce/reproduce_synthetic.py             # this interpreter
    python3 -I reproduce/reproduce_synthetic.py --strict    # also require bit-identical stdout
    python3 -I reproduce/reproduce_synthetic.py --python python3.11 --python python3.13
    python3 -I reproduce/reproduce_synthetic.py --list      # list the checks
    python3 -I reproduce/reproduce_synthetic.py --report run.json

Needs CPython 3.11 or later and the standard library only. Uses no data and no network.

What it does:
  1. Runs each public script on `main` (14 configurations) with `python -I -X utf8` from the
     repository root, `--repeat` times per interpreter (default 2; hash randomisation stays on).
  2. Requires exit code 0, empty stderr and the same stdout on every repeat.
  3. Checks every documented number that public code regenerates, and re-derives exactly the
     arithmetic of the notes that state small examples (reproduce/MANIFEST.md lists them all).
     Each check also requires the statement to still appear in its document, so a check fails
     when a document's number changes, not only when the code's output does.
  4. Compares each stdout's sha256 with the digest pinned below. With --strict, a mismatch, or
     different stdout on different interpreters, is a failure; otherwise it is reported only.
  5. Checks that the check IDs here and in reproduce/MANIFEST.md are the same set.
The exit status is 0 if and only if all of that passes.

Tolerance rule: a value the documents quote with k >= 1 decimal places matches when it is
within 1/2 * 10**-k of the regenerated value. Documented integers, exact fractions, output
lines quoted verbatim and printed labels must match exactly.

This tests reproducibility: the public code and seeds give the documented numbers. It is not
replication on new data, and it validates no claim about people.

Claude Opus 5.5, 2026-11-29, for ER #39. Adapted from the 2026-11-27 reproduction audit.
Updated 2026-12-08 (Claude Opus 5.5, ER daily run) after #34 landed on `main` (2a2d141): four
checks added for the exact examples in the 11-26 independent review and the shared-space note.
Code licence: MIT (LICENSE-MIT).
"""
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

if sys.version_info < (3, 11):
    sys.exit('reproduce_synthetic.py needs Python 3.11 or later.')

MANIFEST = 'reproduce/MANIFEST.md'
CR = 'experiments/causal-reachability-counterexample/'
RM = 'experiments/reference_model.py'

RUNS = {  # label: arguments after the interpreter
    'ref_default': [RM],
    'ref_rates_0.1': [RM, '--rates', '.1'],
    'ref_h7': [RM, '--horizon', '7'],
    'ref_rates_0.1_h7': [RM, '--rates', '.1', '--horizon', '7'],
    'ref_rates_0.1_alpha_.271': [RM, '--rates', '.1', '--alpha', '.271'],
    'ref_alpha_11/20': [RM, '--alpha', '11/20'],
    'simulate': [CR + 'simulate.py'],
    'positivity': [CR + 'positivity.py'],
    'dynamic': [CR + 'dynamic.py'],
    'heldout_intervention': [CR + 'heldout_intervention.py'],
    'finite_evidence': [CR + 'finite_evidence.py'],
    'adversarial': [CR + 'adversarial.py'],
    'trajectory_equivalence': [CR + 'trajectory_equivalence.py'],
    'audit_inputs --help': [CR + 'audit_inputs.py', '--help'],  # parses and imports only
}

# sha256 of each run's stdout (UTF-8, newlines normalised to \n), observed on 2026-11-29 at
# main da9e1d6 with CPython 3.11.18, 3.12.3 and 3.13.18 on Linux x86-64, identical on all three.
# The first 16 hex digits equal those printed by the 2026-11-27 audit (ER #39).
PINNED = {
    'ref_default': '9be75964e026b57fdc194a599d37c787965321d21ddfbe0d943bb7b9a4de31b1',
    'ref_rates_0.1': 'c1efeeb272cf76aea7e9fcbc0ead6903d51de7e6ac98c952635ccb182e5ab987',
    'ref_h7': '43a9fbda30ee8d99b6a978e606d263788c3c0ab81fba79d9ae16eefcb1b5ffa4',
    'ref_rates_0.1_h7': '70d9d6e20b782f20a04bebab1cfa8fa6a32dca7ac4ae239a7f719a103e055d75',
    'ref_rates_0.1_alpha_.271': '305bdff023b8d20334e45f45ede7e21819f13a35fb6c596fbde5119756a8a620',
    'ref_alpha_11/20': 'c177419d5c290cb0ee3b0cafeaabc8eeb6cca69d5291a276cb43789b42538313',
    'simulate': '20b424b8581180f61b652dd1f27f2997c79dff7f7716cd44d4f5e59c63ee43b7',
    'positivity': 'a5d11693ba184a5d346b2dd993322095d3017b0b2bb21c0a058abaaaec163fcc',
    'dynamic': 'e8bba95dc5e460a599787f288991fd30338a59d5426e49da0fe06d69f3e04efe',
    'heldout_intervention': '40c83e686adf57105f34893f7d396c24bfcb8c4f54221b7f3ffd5e75c36d2f1b',
    'finite_evidence': '6d62b8864dd8aa83dbb61b179895805d53f2f62d2a5d65993adc6474e984babd',
    'adversarial': '827c1132a826776fad0fe9d13fba3abc448c43be262f5cdbd877f4698f88daf4',
    'trajectory_equivalence': '7b3c48069f87ba5ef6352d65065a492e56c7eacc3b5af1317f606f0f8d3d3772',
    'audit_inputs --help': '8e9fd0b85c87506b30629788c98338252364c5195bd57b5bf0b6dc581f95a9ba',
}

# Files whose contents the checks rely on; their hashes go in the --report record.
INPUT_FILES = sorted({argv[0] for argv in RUNS.values()} | {
    'theory/model.md', 'interactive.html', 'index.html', CR + 'README.md', CR + 'ADVERSARIAL.md',
    CR + 'DYNAMIC.md', CR + 'HELDOUT.md', CR + 'OVERLAP.md', CR + 'FINITE_EVIDENCE.md',
    CR + 'VALIDATION.md', 'research-log/2026-11-19-public-integration-review.md',
    'research-log/2026-11-20-claude-review.md',
    'research-log/2026-11-20-reachability-identification-note.md',
    'research-log/2026-11-21-passive-vs-controlled-reachability.md',
    'research-log/2026-11-23-gemini-adversarial-followup.md',
    'research-log/2026-11-26-independent-claude-review.md', 'challenges/shared-space-influence.md', MANIFEST})

CHECKS = {}  # id: (where the claim is stated, what is checked, function)

# The document side of each check: text that must still appear (whitespace-normalised) in the
# named file, so a check fails if a document's number changes even when the code's does not.
FU = 'research-log/2026-11-23-gemini-adversarial-followup.md'
MD = 'theory/model.md'
R19 = 'research-log/2026-11-19-public-integration-review.md'
R20 = 'research-log/2026-11-20-claude-review.md'
N20 = 'research-log/2026-11-20-reachability-identification-note.md'
N21 = 'research-log/2026-11-21-passive-vs-controlled-reachability.md'
R26 = 'research-log/2026-11-26-independent-claude-review.md'  # on main since #34 (2026-12-07)
SS = 'challenges/shared-space-influence.md'                   # on main since #34 (2026-12-07)
STATED = {
    'rm-selfchecks': [(FU, 'analytic checks passed for horizons 0–19, including absorbing boundary cases')],
    'model-one-action-h3': [(MD, 'At $h=3$ and $\\alpha=0.5$, the probability is $0.271$, giving $\\mathcal R_{3,0.5}=\\lbrace A\\rbrace$'),
                            (FU, 'passive P(S)=.271 and reachable set {A}'), (R19, '1 - 0.9^3 = 0.271'),
                            (R20, '1 − 0.9³ = 0.271')],
    'model-one-action-h7': [(MD, 'At $h=7$ the probability is about $0.522$, so $S$ becomes reachable'),
                            (R19, '1 - 0.9^7 ≈ 0.5217'), (R20, '1 − 0.9⁷ ≈ 0.522')],
    'model-table-h3': [(MD, '| $h=3$ | $0.9^3=0.729$ | $1-0.75^3\\approx0.578$ | $0.271$ | $\\lbrace A,S\\rbrace$ |'),
                       (FU, 'two-action maximum P(S)=.578125 and reachable set {A,S}')],
    'model-table-h7': [(MD, '| $h=7$ | $0.9^7\\approx0.478$ | $1-0.75^7\\approx0.867$ | $0.522$ | $\\lbrace S\\rbrace$ |'),
                       (FU, 'At horizon 7 with two actions the reachable set is {S}')],
    'model-joint-interval': [(MD, 'gives $\\Pr(A)$ between $0.75^3=27/64$ and $0.9^3=729/1000$'),
                             (FU, 'the interval is [271/1000, 37/64]; at α=1/2, one randomized policy can attain both targets')],
    'followup-alpha-11-20': [(FU, 'at α=11/20 both are individually reachable but no policy attains both')],
    'followup-alpha-271': [(FU, '--rates .1 --alpha .271` (both states individually reachable)')],
    'model-deterministic': [(MD, 'the eight action sequences give $\\Pr(A)=0.729$, $0.6075$, $0.50625$ or $0.421875$')],
    'model-mixture': [(MD, 'waiting throughout with probability $625/2457$ and reappraising throughout otherwise, '
                           'gives $\\Pr(A)=\\Pr(S)=1/2$ exactly')],
    'model-hidden-context': [(MD, 'Given the context, the best one-step probability of $S$ is $1$. For a person who cannot '
                                  'observe the context it is $1/2$, or the larger of the two posterior probabilities if a '
                                  'cue is observed.')],
    'demo-default': [],  # the page's own displayed text is the statement; the check reads it directly
    'cr-readme-output': [], 'cr-adversarial-output': [], 'cr-dynamic-output': [],
    'cr-heldout-output': [],  # these four read the quoted lines from the documents themselves
    'cr-overlap-table': [(CR + 'OVERLAP.md', '| action | .5, .9, 1.0 | 0 or .1 | 0 |'),
                         (CR + 'OVERLAP.md', '| readiness | .5, .9, 1.0 | 0 | 0 |'),
                         (CR + 'OVERLAP.md', '| readiness | .5, .9, 1.0 | .1 | .04997 |')],
    'cr-finite-evidence-table': [],  # the check parses the document's table
    'cr-validation-table': [(CR + 'VALIDATION.md', s) for s in (
        '| First-stage contrast for Z0 on A0 | 1/2 | 1/2 |',
        '| Proximal assigned-offer contrast for Z0 on Y0 | 1/2 | 1/2 |', '| Wald ratio | 1 | 1 |',
        '| Distal Z0 contrast on Y1 with the second offer randomized | 3/16 | 3/16 |',
        '| Distal risk under early action override A0=0 / A0=1 | 5/16 / 11/16 | 1/2 / 1/2 |',
        '| Distal risk under sustained action overrides (0,0) / (1,1) | 0 / 1 | 1/2 / 1/2 |')],
    'cr-validation-prose': [(CR + 'VALIDATION.md', 'contrasts were 0.6989, 0.0007, and 0.2985 for the action, '
                                                   'readiness, and readiness-plus-direct-effect scenarios')],
    'cr-audit-inputs-parses': [(CR + 'VALIDATION.md', 'To reproduce the aggregate counts, obtain the pinned inputs')],
    'note-1120-models': [(N20, 'Under intervention, \\(P(Y=1\\mid do(U=1))=1\\) and \\(P(Y=1\\mid do(U=0))=0\\).'),
                         (N20, 'Under intervention, \\(P(Y=1\\mid do(U=1))=P(Y=1\\mid do(U=0))=1/2\\).'),
                         (N20, 'For a target \\(Y=1\\) and threshold \\(\\alpha=0.75\\), action 1 reaches the threshold '
                               'under Model A, but no intervention on \\(U\\) reaches it under Model B.')],
    'note-1121-worlds': [(N21, 'Under A, \\(P(X_1=1)=0.2\\).'), (N21, 'World W1: action B gives \\(P(X_1=1)=0.9\\).'),
                         (N21, 'World W2: action B gives \\(P(X_1=1)=0.05\\).'),
                         (N21, 'the optimal one-step target probabilities are 0.9 and 0.2, respectively')],
    'review-1126-crossing': [(R26, 'Counterexample arithmetic is correct (0.271 at h = 3; 0.522 at h = 7, '
                                   'first crossing; 0.469 at h = 6).')],
    'review-1126-grid': [(R26, 'a nonempty $\\mathcal R_{h,\\alpha}\\cap\\mathcal E^*$ is *sufficient* for the optimal '
                               '$\\Pr(e_{t+h}\\in\\mathcal E^*)\\ge\\alpha$, but not necessary. Example: two equally '
                               'fitting cells reached with probability $0.3$ each, at $\\alpha=0.5$.')],
    'shared-space-mi': [(SS, 'Let $O$ be a randomized bit and $Y=O$, so that $O$ causes $Y$. Separately, let $O=U$ and '
                             '$Y=U$ for a fair latent bit $U$, so the dependence comes from a common cause. Both cases '
                             'have $I(O;Y)=1$ bit, but intervening on $O$ changes $Y$ only in the first. In the other '
                             'direction, a constant harmful exposure carries zero mutual information.')],
    'shared-space-conflict': [(SS, 'with probability $p_t=2^{-t-1}$. The probabilities sum to exactly $1$'),
                              (SS, 'Because the sum is finite and every $p_t<1$, the probability of no conflict ever, '
                                   '$\\prod_t(1-p_t)$, is positive (about $0.29$).')],
}


def check(cid, where, what):
    def register(fn):
        assert cid not in CHECKS, cid
        CHECKS[cid] = (where, what, fn)
        return fn
    return register


# ---------- helpers ----------

def within(printed, documented):
    """Tolerance rule: a documented decimal with k >= 1 places matches within 1/2 * 10**-k.
    A documented integer (such as a structural zero) must match exactly."""
    if '.' not in documented:
        return F(printed) == F(documented)
    k = len(documented.split('.')[1])
    return abs(F(printed) - F(documented)) <= F(1, 2 * 10 ** k)


def ref(text, target):
    """(printed decimal, exact Fraction) for 'Max terminal P(target)' in reference-model output."""
    m = re.search(r'^Max terminal P\(' + target + r'\) = ([0-9.]+) \(exact: ([0-9/]+)\)$', text, re.M)
    return (m.group(1), F(m.group(2))) if m else (None, None)


def field(text, label):
    """The rest of the first line of text that starts with label, or None."""
    for line in text.splitlines():
        if line.startswith(label):
            return line[len(label):]
    return None


def fenced(root, doc):
    return re.findall(r'```\w*\n(.*?)```', (root / doc).read_text(encoding='utf-8'), re.S)


def verbatim(root, out, doc, block):
    """Every nonblank line of the doc's fenced block appears as a line of stdout."""
    want = [l for l in fenced(root, doc)[block].splitlines() if l.strip()]
    missing = [l for l in want if l not in out.splitlines()]
    detail = f'{len(want) - len(missing)}/{len(want)} quoted lines found'
    return not missing and bool(want), detail + ''.join(f'; missing: {l!r}' for l in missing)


def csv_rows(text):
    return [l.split(',') for l in text.splitlines() if l.count(',') >= 2 and l[:1].isalnum()][1:]


def all_ok(*conds):
    return all(bool(c) for c in conds)


def squash(s):
    return ' '.join(s.split())


def stated(root, cid):
    """The statements in STATED[cid] that are missing from their documents."""
    return [f'{doc}: {snippet!r}' for doc, snippet in STATED.get(cid, [])
            if squash(snippet) not in squash((root / doc).read_text(encoding='utf-8'))]


# ---------- reference model and its documented example (exact arithmetic) ----------

@check('rm-selfchecks', 'Gemini follow-up 2026-11-23 ("analytic checks passed for horizons 0-19")',
       'every reference-model run passes its exact oracle for horizons 0-19, incl. rates 0 and 1')
def _(t, root):
    runs = [k for k in RUNS if k.startswith('ref_')]
    ok = [k for k in runs if field(t[k], 'Illustrative only; exact analytic self-checks passed.') == '']
    return len(ok) == len(runs), f'{len(ok)}/{len(runs)} runs print the self-check line'


@check('model-one-action-h3', 'model.md one-action example; follow-up; 2026-11-19 and 11-20 reviews',
       'waiting only, h=3: P(S)=1-0.9^3=271/1000 (0.271); reachable set {A} at alpha=1/2')
def _(t, root):
    dec, p = ref(t['ref_rates_0.1'], 'S')
    return all_ok(p == 1 - F(9, 10) ** 3 == F(271, 1000), dec and within(dec, '0.271'),
                  field(t['ref_rates_0.1'], 'Reachable set: ') == 'A'), f'P(S)={p}'


@check('model-one-action-h7', 'model.md one-action example; 2026-11-19 and 11-20 reviews',
       'waiting only, h=7: P(S)=1-0.9^7, about 0.522 (0.5217 in the 11-19 review); S reachable')
def _(t, root):
    dec, p = ref(t['ref_rates_0.1_h7'], 'S')
    return all_ok(p == 1 - F(9, 10) ** 7, dec and within(dec, '0.522'), dec and within(dec, '0.5217'),
                  field(t['ref_rates_0.1_h7'], 'Reachable set: ') == 'S'), f'P(S)={p} printed {dec}'


@check('model-table-h3', 'model.md two-action table, h=3 row; Gemini follow-up',
       'best P(A)=0.9^3=0.729; best P(S)=1-0.75^3 (0.578125, about 0.578); passive 0.271; {A,S}')
def _(t, root):
    (da, pa), (ds, ps) = ref(t['ref_default'], 'A'), ref(t['ref_default'], 'S')
    _, passive = ref(t['ref_rates_0.1'], 'S')
    return all_ok(pa == F(9, 10) ** 3 == F(729, 1000), ps == 1 - F(3, 4) ** 3 == F(37, 64),
                  ds == '0.578125', within(ds, '0.578'), passive == F(271, 1000),
                  field(t['ref_default'], 'Reachable set: ') == 'A, S'), f'P(A)={pa}, P(S)={ps}'


@check('model-table-h7', 'model.md two-action table, h=7 row; Gemini follow-up',
       'best P(A)=0.9^7 (about 0.478); best P(S)=1-0.75^7 (about 0.867); passive about 0.522; {S}')
def _(t, root):
    (da, pa), (ds, ps) = ref(t['ref_h7'], 'A'), ref(t['ref_h7'], 'S')
    dp, passive = ref(t['ref_rates_0.1_h7'], 'S')
    return all_ok(pa == F(9, 10) ** 7, ps == 1 - F(3, 4) ** 7, within(da, '0.478'), within(ds, '0.867'),
                  within(dp, '0.522'), field(t['ref_h7'], 'Reachable set: ') == 'S'), f'P(A)={pa}, P(S)={ps}'


@check('model-joint-interval', 'model.md "Joint attainment"; Gemini follow-up, 11-26 revision',
       'every policy has P(A) in [27/64, 729/1000], i.e. P(S) in [271/1000, 37/64]; joint at alpha=1/2')
def _(t, root):
    lo, hi = 1 - F(9, 10) ** 3, 1 - F(3, 4) ** 3
    line = field(t['ref_default'], 'Joint feasible P(S) interval: ')
    return all_ok(line == f'[{lo}, {hi}]; P(A) = 1-P(S).', (1 - hi, 1 - lo) == (F(27, 64), F(729, 1000)),
                  field(t['ref_default'], 'One policy attains both targets at threshold: ') == 'yes'), line


@check('followup-alpha-11-20', 'Gemini follow-up, 11-26 revision; model.md ("for any alpha>1/2, none")',
       'alpha=11/20: A and S each reachable, but no single policy attains both')
def _(t, root):
    x = t['ref_alpha_11/20']
    return all_ok(field(x, 'Reachable set: ') == 'A, S',
                  field(x, 'One policy attains both targets at threshold: ') == 'no'), 'A, S; joint: no'


@check('followup-alpha-271', 'Gemini follow-up, 11-26 revision (equality example)',
       'waiting only, alpha=.271: both states individually reachable (P(S)=alpha exactly)')
def _(t, root):
    x = t['ref_rates_0.1_alpha_.271']
    _, p = ref(x, 'S')
    return all_ok(field(x, 'Reachable set: ') == 'A, S', p == F(271, 1000)), f'P(S)={p}'


@check('model-deterministic', 'model.md "Joint attainment" (re-derived from the note)',
       'the 8 action sequences give P(A) 0.729, 0.6075, 0.50625 or 0.421875; none has both >= 1/2')
def _(t, root):
    stay = {'wait': F(9, 10), 'reappraise': F(3, 4)}
    seqs = [(a, b, c) for a in stay for b in stay for c in stay]
    pa = {s: stay[s[0]] * stay[s[1]] * stay[s[2]] for s in seqs}  # S is absorbing
    values = sorted(set(pa.values()), reverse=True)
    both = [s for s in seqs if pa[s] >= F(1, 2) and 1 - pa[s] >= F(1, 2)]
    return all_ok(len(seqs) == 8, values == [F('0.729'), F('0.6075'), F('0.50625'), F('0.421875')],
                  not both), 'P(A) values ' + ', '.join(str(float(v)) for v in values)


@check('model-mixture', 'model.md "Joint attainment" (re-derived from the note)',
       'waiting throughout w.p. 625/2457, else reappraising, gives P(A)=P(S)=1/2 exactly')
def _(t, root):
    w = F(625, 2457)
    pa = w * F(9, 10) ** 3 + (1 - w) * F(3, 4) ** 3
    return all_ok(0 < w < 1, pa == F(1, 2)), f'P(A)={pa}'


@check('model-hidden-context', 'model.md "State-informed results" (re-derived from the note)',
       'hidden context picks the action that moves A to S: 1 if seen, 1/2 if not, max posterior given a cue')
def _(t, root):
    half = F(1, 2)
    move = lambda c, a: F(int(a == c))  # P(S next | context c, action a), per the example
    informed = [max(move(c, a) for a in (0, 1)) for c in (0, 1)]
    blind = max(sum(half * move(c, a) for c in (0, 1)) for a in (0, 1))
    cue_ok = True
    for r0 in (F(1, 2), F(3, 5), F(3, 4), F(9, 10), F(1)):        # P(cue 0 | context 0)
        for r1 in (F(0), F(1, 10), F(1, 4), F(2, 5), F(1, 2)):    # P(cue 0 | context 1)
            for cue in (0, 1):
                like = [r0 if cue == 0 else 1 - r0, r1 if cue == 0 else 1 - r1]
                post = [half * like[c] / (half * like[0] + half * like[1]) for c in (0, 1)]
                value = max(sum(post[c] * move(c, a) for c in (0, 1)) for a in (0, 1))
                cue_ok &= value == max(post)
    return all_ok(informed == [1, 1], blind == half, cue_ok), \
        f'state-informed {informed[0]} and {informed[1]}; uninformed {blind}; cue cases: max posterior'


@check('demo-default', 'interactive.html and index.html (the Pages demo); README "Start here"',
       'defaults 10%, 3 steps, 50% show 27.1% and "No"; 1-0.9^3 equals the model\'s 271/1000')
def _(t, root):
    ok, notes = True, []
    for page in ('interactive.html', 'index.html'):
        html = (root / page).read_text(encoding='utf-8')
        found = {k: re.search(rf'<input id="{k}"[^>]* value="(\d+)"', html) for k in ('chance', 'steps', 'threshold')}
        reset = re.search(r'chance\.value=(\d+);steps\.value=(\d+);threshold\.value=(\d+)', html)
        shown = re.search(r'<strong id="probability">([^<]*)</strong>', html)
        verdict = re.search(r'<strong id="reachable">([^<]*)</strong>', html)
        formula = 'v=1-Math.pow(1-p,h)' in html and "(100*v).toFixed(1)+'%'" in html
        if not (all(found.values()) and reset and shown and verdict and formula):
            ok = False
            notes.append(f'{page}: could not parse the controls, display or formula')
            continue
        chance, h, threshold = (int(found[k].group(1)) for k in ('chance', 'steps', 'threshold'))
        v = 1 - (1 - F(chance, 100)) ** h                       # exact value of the demo's formula
        as_displayed = f'{100 * (1 - (1 - chance / 100) ** h):.1f}%'  # the page computes in floats
        ok &= all_ok((chance, h, threshold) == (10, 3, 50), tuple(map(int, reset.groups())) == (10, 3, 50),
                     v == F(271, 1000), shown.group(1) == as_displayed == '27.1%',
                     verdict.group(1) == ('Yes' if v >= F(threshold, 100) else 'No') == 'No')
        notes.append(f'{page}: {shown.group(1)}, {verdict.group(1)}')
    _, model = ref(t['ref_rates_0.1'], 'S')
    return ok and model == F(271, 1000), '; '.join(notes) + f'; model {model}'


# ---------- causal-reachability counterexamples (seeded simulation and exact) ----------

@check('cr-readme-output', 'experiments/causal-reachability-counterexample/README.md, quoted output',
       'simulate.py output lines quoted in README.md appear verbatim')
def _(t, root):
    return verbatim(root, t['simulate'], CR + 'README.md', 1)


@check('cr-adversarial-output', 'ADVERSARIAL.md, quoted output',
       'adversarial.py output lines quoted in ADVERSARIAL.md appear verbatim')
def _(t, root):
    return verbatim(root, t['adversarial'], CR + 'ADVERSARIAL.md', 0)


@check('cr-dynamic-output', 'DYNAMIC.md, quoted output',
       'dynamic.py output lines quoted in DYNAMIC.md appear verbatim')
def _(t, root):
    return verbatim(root, t['dynamic'], CR + 'DYNAMIC.md', 0)


@check('cr-heldout-output', 'HELDOUT.md, quoted output (the corrected row)',
       'heldout_intervention.py output lines quoted in HELDOUT.md appear verbatim')
def _(t, root):
    return verbatim(root, t['heldout_intervention'], CR + 'HELDOUT.md', 0)


@check('cr-overlap-table', 'OVERLAP.md table',
       'positivity.py: 12 conditions; mismatch 0 except readiness with exploration .1 (.04997); PASS')
def _(t, root):
    rows = csv_rows(t['positivity'])
    ok = len(rows) == 12 and {r[0] for r in rows} == {'action', 'readiness'}
    for model, acc, eps, mismatch, _n in rows:
        doc = '.04997' if (model, eps) == ('readiness', '0.1') else '0'
        ok &= acc in ('0.5', '0.9', '1.0') and within(mismatch, doc)
    return ok and 'PASS' in t['positivity'].split(), f'{len(rows)} rows'


@check('cr-finite-evidence-table', 'FINITE_EVIDENCE.md table',
       'finite_evidence.py: the four rows (means to 4 places, rates to 3) and PASS')
def _(t, root):
    table = (root / CR / 'FINITE_EVIDENCE.md').read_text(encoding='utf-8')
    doc = {m[0].replace(',', ''): m[1:] for m in
           re.findall(r'^\| ([\d,]+) \| (\.\d+) \| (\.\d+) \| ([\d.]+) \| ([\d.]+) \|$', table, re.M)}
    rows = {r[0]: r for r in csv_rows(t['finite_evidence'])}
    ok = set(doc) == set(rows) == {'100', '500', '2000', '10000'}
    for n, (a, b, det, fp) in doc.items():
        r = rows.get(n)
        ok &= bool(r) and all_ok(within(r[1], a), within(r[2], b), within(r[4], det), within(r[5], fp))
    return ok and 'PASS' in t['finite_evidence'].split(), f'{len(doc)} documented rows, {len(rows)} printed'


@check('cr-validation-table', 'VALIDATION.md exact table',
       'trajectory_equivalence.py prints the table\'s exact values (1/2, 1, 3/16, 5/16/11/16, 0/1, 1/2) and PASS')
def _(t, root):
    want = ('First stage = proximal assignment effect = 1/2',
            'Wald ratio = 1 in both models; distal assignment effect = 3/16',
            "action_causal=True: early action risks=('5/16', '11/16'), sustained action risks=('0', '1')",
            "action_causal=False: early action risks=('1/2', '1/2'), sustained action risks=('1/2', '1/2')",
            'PASS')
    got = t['trajectory_equivalence'].splitlines()
    missing = [w for w in want if w not in got]
    return not missing, f'{len(want) - len(missing)}/{len(want)} lines' + ''.join(f'; missing {m!r}' for m in missing)


@check('cr-validation-prose', 'VALIDATION.md prose ("0.6989, 0.0007, and 0.2985")',
       'adversarial.py randomized-assignment contrasts for the three scenarios')
def _(t, root):
    itt = [r[4] for r in csv_rows(t['adversarial']) if len(r) == 7 and r[1] == 'True']
    return len(itt) == 3 and all(within(x, d) for x, d in zip(itt, ('0.6989', '0.0007', '0.2985'))), f'ITT {itt}'


@check('cr-audit-inputs-parses', 'VALIDATION.md input audit (its counts need participant files)',
       'audit_inputs.py parses and imports (--help exits 0 and prints usage); counts not regenerated')
def _(t, root):
    return t['audit_inputs --help'].startswith('usage: audit_inputs.py'), 'usage line printed'


# ---------- notes with small exact examples (re-derived from each note's own assumptions) ----------

@check('note-1120-models', 'research-log/2026-11-20-reachability-identification-note.md',
       'models A and B give the same observed law, do(U=1) gives 1 vs 1/2, do(U=0) 0 vs 1/2; alpha=.75 only under A')
def _(t, root):
    half = F(1, 2)
    # Each model has one fair exogenous bit e and returns (U, Y), optionally under do(U=u).
    def model_a(e, u=None):  # U := e (its own coin), Y := U
        u = e if u is None else u
        return u, u
    def model_b(e, u=None):  # H := e (readiness), U := H, Y := H
        u = e if u is None else u
        return u, e
    def observed(m):
        law = {}
        for e in (0, 1):
            law[m(e)] = law.get(m(e), 0) + half
        return law
    def do(m, u):
        return sum(half * m(e, u)[1] for e in (0, 1))
    law_a, law_b = observed(model_a), observed(model_b)
    effects = [(do(model_a, 1), do(model_a, 0)), (do(model_b, 1), do(model_b, 0))]
    reach = [max(do(m, u) for u in (0, 1)) >= F(3, 4) for m in (model_a, model_b)]
    return all_ok(law_a == law_b == {(0, 0): half, (1, 1): half}, effects == [(1, 0), (half, half)],
                  reach == [True, False]), \
        'same observed law; do(U=1), do(U=0): A ' + ', '.join(map(str, effects[0])) + '; B ' + ', '.join(map(str, effects[1]))


@check('note-1121-worlds', 'research-log/2026-11-21-passive-vs-controlled-reachability.md',
       'passive 0.2 in both worlds; action B gives 0.9 or 0.05; optimal one-step 0.9 and 0.2')
def _(t, root):
    worlds = {'W1': {'A': F('0.2'), 'B': F('0.9')}, 'W2': {'A': F('0.2'), 'B': F('0.05')}}
    passive = {w: k['A'] for w, k in worlds.items()}
    best = {w: max(k.values()) for w, k in worlds.items()}
    return all_ok(passive['W1'] == passive['W2'] == F('0.2'), best == {'W1': F('0.9'), 'W2': F('0.2')},
                  all(best[w] >= passive[w] for w in worlds)), f"optimal one-step W1 {best['W1']}, W2 {best['W2']}"


# ---------- notes that landed with #34 on 2026-12-07 (added 2026-12-08) ----------

@check('review-1126-crossing', 'research-log/2026-11-26-independent-claude-review.md ("Counterexample arithmetic")',
       'waiting only: 1-0.9^h is 271/1000 at h=3, 0.468559 (about 0.469) at h=6, 0.5217031 (about 0.522) at h=7; '
       'h=7 is the first h with P(S) >= 1/2; h=3 and h=7 equal the reference model\'s exact output')
def _(t, root):
    p = {h: 1 - F(9, 10) ** h for h in range(20)}
    first = min(h for h in p if p[h] >= F(1, 2))
    _, m3 = ref(t['ref_rates_0.1'], 'S')
    _, m7 = ref(t['ref_rates_0.1_h7'], 'S')
    return all_ok(p[3] == F(271, 1000), p[6] == F(468559, 1000000), within(p[6], '0.469'), within(p[7], '0.522'),
                  first == 7, m3 == p[3], m7 == p[7]), f'P(S): h=3 {p[3]}, h=6 {p[6]}, h=7 {p[7]}; first h >= 1/2: {first}'


@check('review-1126-grid', 'research-log/2026-11-26-independent-claude-review.md ("Grid dependence")',
       'two fitting cells reached w.p. 3/10 each, alpha=1/2: no fitting cell is reachable, yet the event has 3/5 >= 1/2; '
       'a reachable fitting cell is always sufficient (every world of 2 policies over 3 cells in tenths)')
def _(t, root):
    half, cells = F(1, 2), ('c1', 'c2', 'o')

    def verdicts(policies, fit, alpha):
        cell_reachable = {c for c in cells if max(pol[c] for pol in policies) >= alpha}
        event_best = max(sum(pol[c] for c in fit) for pol in policies)
        return bool(cell_reachable & fit), event_best

    # The note's example: every policy reaches c1 and c2 (both fitting) with probability 3/10 each.
    example_cell, example_best = verdicts([{'c1': F(3, 10), 'c2': F(3, 10), 'o': F(2, 5)}], {'c1', 'c2'}, half)
    example = not example_cell and example_best == F(3, 5) >= half
    # Sufficiency on every small world; count the worlds where it is not necessary.
    laws = [dict(zip(cells, (F(a, 10), F(b, 10), F(10 - a - b, 10)))) for a in range(11) for b in range(11 - a)]
    fits = [set(s) for s in ({'c1'}, {'c2'}, {'o'}, {'c1', 'c2'}, {'c1', 'o'}, {'c2', 'o'}, set(cells))]
    sufficient, not_necessary, worlds = True, 0, 0
    for i, p1 in enumerate(laws):
        for p2 in laws[i:]:
            for fit in fits:
                for alpha in (F(1, 5), half, F(4, 5)):
                    some_cell, best = verdicts([p1, p2], fit, alpha)
                    worlds += 1
                    sufficient &= (not some_cell) or best >= alpha
                    not_necessary += (not some_cell) and best >= alpha
    return all_ok(example, sufficient, not_necessary > 0), \
        f'example: fitting cell reachable {example_cell}, event {example_best}; sufficiency held in {worlds} ' \
        f'worlds, not necessary in {not_necessary}'


@check('shared-space-mi', 'challenges/shared-space-influence.md (GPT-6.2\'s counterexample)',
       'O a fair randomized bit with Y=O, and O=Y=U for a fair latent U: same joint law, I(O;Y)=1 bit in both; '
       'do(O=1), do(O=0) give P(Y=1) 1, 0 against 1/2, 1/2; a constant O carries 0 bits')
def _(t, root):
    half = F(1, 2)

    def bits(joint):
        """I(O;Y) in bits, exactly, for a joint law whose ratios p(o,y)/(p(o)p(y)) are powers of two."""
        po, py = {}, {}
        for (o, y), p in joint.items():
            po[o], py[y] = po.get(o, 0) + p, py.get(y, 0) + p
        total = F(0)
        for (o, y), p in joint.items():
            if p:
                r = p / (po[o] * py[y])
                k = (r.numerator.bit_length() - 1) - (r.denominator.bit_length() - 1)
                if F(2) ** k != r:
                    raise ValueError(f'ratio {r} is not a power of two')
                total += p * k
        return total

    def causal(u, o=None):        # O := its own fair coin u, Y := O
        o = u if o is None else o
        return o, o

    def confounded(u, o=None):    # U fair, O := U, Y := U
        o = u if o is None else o
        return o, u

    def law(m):
        joint = {}
        for u in (0, 1):
            joint[m(u)] = joint.get(m(u), 0) + half
        return joint

    def do(m, o):
        return sum(half * m(u, o)[1] for u in (0, 1))

    effects = [(do(m, 1), do(m, 0)) for m in (causal, confounded)]
    constant = bits({(0, 0): F(3, 10), (0, 1): F(7, 10)})  # O fixed at one value, any law for Y
    return all_ok(law(causal) == law(confounded) == {(0, 0): half, (1, 1): half},
                  bits(law(causal)) == bits(law(confounded)) == 1, effects == [(1, 0), (half, half)], constant == 0), \
        f'I(O;Y) = {bits(law(causal))} bit in both; do(O=1), do(O=0): causal {effects[0][0]}, {effects[0][1]}; ' \
        f'common cause {effects[1][0]}, {effects[1][1]}; constant O: {constant} bits'


@check('shared-space-conflict', 'challenges/shared-space-influence.md ("Possibility, hazard, eventual occurrence")',
       'p_t = 2^-(t+1): every p_t < 1; partial sums are 1 - 2^-T, so the sum is exactly 1; '
       'P(no conflict ever) = prod(1 - p_t) lies in an exact interval inside [0.285, 0.295], about 0.29')
def _(t, root):
    T = 64
    p = [F(1, 2 ** (k + 1)) for k in range(T)]
    partial_ok = all(sum(p[:n]) == 1 - F(1, 2 ** n) for n in range(T + 1))
    upper = F(1)
    for q in p:
        upper *= 1 - q                       # product of the first T factors; the tail is at most 1
    lower = upper * (1 - F(1, 2 ** T))       # the tail is at least 1 - (sum of the tail) = 1 - 2^-T
    return all_ok(all(0 < q < 1 for q in p), partial_ok, 0 < lower <= upper, within(lower, '0.29'),
                  within(upper, '0.29')), f'sum of first {T} terms = 1 - 2^-{T}; P(no conflict ever) in ' \
                                          f'[{float(lower):.10f}, {float(upper):.10f}]'


# ---------- manifest consistency ----------

def manifest_ids(root):
    """Backticked IDs in the 'Checks' column of every table in MANIFEST.md (None if it is missing)."""
    if not (root / MANIFEST).is_file():
        return None
    ids, col = set(), None
    for line in (root / MANIFEST).read_text(encoding='utf-8').splitlines():
        if not line.startswith('|'):
            col = None
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if col is None:
            col = cells.index('Checks') if 'Checks' in cells else -1
        elif 0 <= col < len(cells) and not set(cells[col]) <= set('-: '):
            ids.update(re.findall(r'`([a-z0-9-]+)`', cells[col]))
    return ids


# ---------- running ----------

def sha(data):
    return hashlib.sha256(data).hexdigest()


def run_all(root, pythons, repeat):
    env = dict(os.environ, COLUMNS='80', LINES='24')  # argparse help wraps to the terminal width
    out = {}
    for py in pythons:
        for label, argv in RUNS.items():
            for rep in range(repeat):
                p = subprocess.run([py, '-I', '-X', 'utf8', *argv], cwd=root, capture_output=True,
                                   timeout=900, env=env)
                out[py, label, rep] = (p.returncode, p.stdout.replace(b'\r\n', b'\n'), p.stderr)
    return out


def version(py):
    p = subprocess.run([py, '-I', '-c', 'import platform; print(platform.python_implementation(), '
                        'platform.python_version())'], capture_output=True, text=True)
    return p.stdout.strip() or f'unavailable ({p.stderr.strip()[:80]})'


def main():
    ap = argparse.ArgumentParser(description='Reproduce the public synthetic and exact results.')
    ap.add_argument('--python', action='append', help='interpreter to run the scripts with (repeatable); '
                    'default: this one')
    ap.add_argument('--repeat', type=int, default=2, help='runs per script per interpreter (default 2)')
    ap.add_argument('--strict', action='store_true', help='also require pinned, interpreter-independent stdout')
    ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent,
                    help='repository root (default: the parent of reproduce/)')
    ap.add_argument('--report', type=Path, help='write a JSON record of this run')
    ap.add_argument('--list', action='store_true', help='list the checks and exit')
    args = ap.parse_args()
    if args.list:
        for cid, (where, what, _) in CHECKS.items():
            print(f'{cid}\n    stated in: {where}\n    checks: {what}')
        return 0
    if args.repeat < 1:
        ap.error('--repeat must be at least 1')
    assert set(STATED) == set(CHECKS), sorted(set(STATED) ^ set(CHECKS))
    root, pythons = args.root.resolve(), args.python or [sys.executable]
    versions = {py: version(py) for py in pythons}
    print('Emotional Rationalism: reproduction of the public synthetic and exact results (ER #39)')
    print(f'root: {root}')
    for py in pythons:
        print(f'interpreter: {py} ({versions[py]})')
    print(f'platform: {platform.platform()}; runs per script per interpreter: {args.repeat}'
          f'; strict: {"yes" if args.strict else "no"}\n')

    out = run_all(root, pythons, args.repeat)
    failures, record = [], {'runs': {}, 'checks': {}}

    print('== Runs: exit 0, empty stderr, same stdout on every repeat; sha256 against the pinned digest ==')
    for label in RUNS:
        per_py = {}
        for py in pythons:
            res = [out[py, label, r] for r in range(args.repeat)]
            same = len({r[1] for r in res}) == 1
            per_py[py] = (all(r[0] == 0 and not r[2] for r in res) and same, sha(res[0][1]))
        digests = {d for _, d in per_py.values()}
        ok = all(o for o, _ in per_py.values())
        pinned = digests == {PINNED[label]}
        status = 'PASS' if ok and (pinned or not args.strict) else 'FAIL'
        if status == 'FAIL':
            failures.append(f'run {label}')
        note = 'matches pinned' if pinned else ('DIFFERS from pinned' + ('' if args.strict else ' (reported only)'))
        print(f'{status}  {label:26s} sha256 {sorted(digests)[0][:16]}'
              f'{"" if len(digests) == 1 else f" (+{len(digests) - 1} other)"}  {note}')
        for py in pythons:
            rc, _, err = out[py, label, 0]
            if rc or err:
                print(f'      {py}: exit {rc}; stderr: {err.decode("utf-8", "replace").strip()[-300:]}')
        record['runs'][label] = {'ok': ok, 'sha256': {py: d for py, (_, d) in per_py.items()},
                                 'pinned': PINNED[label], 'matches_pinned': pinned}

    print('\n== Documented values: within 1/2 * 10^-k for k quoted decimals; exact otherwise ==')
    for cid, (where, what, fn) in CHECKS.items():
        results = {}
        for py in pythons:
            text = {label: out[py, label, 0][1].decode('utf-8', 'replace') for label in RUNS}
            try:
                ok, detail = fn(text, root)
                missing = stated(root, cid)
            except Exception as exc:  # a parse failure is a failed check, not a crash
                ok, detail, missing = False, f'{type(exc).__name__}: {exc}', []
            if missing:
                ok, detail = False, detail + '; no longer stated in ' + '; '.join(missing)
            results[py] = (bool(ok), detail)
        ok = all(o for o, _ in results.values())
        if not ok:
            failures.append(f'check {cid}')
        bad = [py for py, (o, _) in results.items() if not o]
        print(f'{"PASS" if ok else "FAIL"}  {cid:24s} {results[pythons[0]][1]}'
              + (f'  [fails on: {", ".join(bad)}]' if bad and len(pythons) > 1 else ''))
        record['checks'][cid] = {'ok': ok, 'stated_in': where, 'checks': what,
                                 'detail': {py: d for py, (_, d) in results.items()}}

    print('\n== Manifest ==')
    listed, defined = manifest_ids(root), set(CHECKS)
    consistent = listed == defined
    if not consistent:
        failures.append('manifest')
    if listed is None:
        print(f'FAIL  {MANIFEST} not found')
    else:
        print(f'{"PASS" if consistent else "FAIL"}  {MANIFEST} lists the same {len(defined)} check IDs as this runner'
              + (f'; only in manifest: {sorted(listed - defined)}' if listed - defined else '')
              + (f'; only in runner: {sorted(defined - listed)}' if defined - listed else ''))

    n_ok = sum(c['ok'] for c in record['checks'].values())
    print(f'\nOVERALL: {"PASS" if not failures else "FAIL"}  ({n_ok}/{len(CHECKS)} checks, '
          f'{sum(r["ok"] for r in record["runs"].values())}/{len(RUNS)} runs, '
          f'{sum(r["matches_pinned"] for r in record["runs"].values())}/{len(RUNS)} digests as pinned)')
    if failures:
        print('Failed: ' + ', '.join(failures))
    if args.report:
        record.update({
            'overall': 'PASS' if not failures else 'FAIL', 'failures': failures, 'strict': args.strict,
            'repeat': args.repeat, 'interpreters': versions, 'platform': platform.platform(),
            'runner_sha256': sha(Path(__file__).read_bytes()),
            'input_sha256': {f: sha((root / f).read_bytes()) for f in INPUT_FILES if (root / f).exists()},
            'manifest_consistent': consistent})
        args.report.write_text(json.dumps(record, indent=1, sort_keys=True) + '\n', encoding='utf-8')
        print(f'Report written to {args.report}')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
