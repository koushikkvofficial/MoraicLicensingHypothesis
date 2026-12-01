"""
Rules 4 and 7 written out as finite-state transducers (Figures 2 and 3 in the paper),
plus a check that they agree with the window maps in cascade.py.

A transducer here is just (start_state, step). step(state, x) gives the arcs
[(output, next_state), ...] for input symbol x. Both are read right to left and each
output is put in front of what has been written so far. Rule 4 is nondeterministic,
since the sonorant coda is optional.
"""
import random

from cascade import (CONS, VALID, SON_OPT, APICAL, DEFAULT, _son_onset, copy_quality,
                     is_trigger, r1a, r1b, r1c, r2, r3, r4, r5, r6, r7_rosl)


def run_rtl(fst, s):
    start, step = fst
    outs = set()

    def go(i, state, o):
        if i < 0:
            outs.add(o)
            return
        for out, nxt in step(state, s[i]):
            go(i - 1, nxt, out + o)

    go(len(s) - 1, start, '')
    return outs


# Rule 4. States: '#' (right edge, nothing written yet), 'V' (last thing written was a
# vowel), ('O', c) (last thing written was the onset c), 'K' (last thing was a coda).
def _rule4_step(state, x):
    if x not in CONS:
        return [(x, 'V')]
    if state == '#':
        return [(x + '@', ('O', x))]          # word-final: stray
    if state == 'V':
        return [(x, ('O', x))]                # onset
    if state == 'K':
        return [(x + '@', ('O', x))]          # can't have two codas
    c = state[1]
    if (x, c) in VALID:
        return [(x, 'K')]                     # shares the onset's place
    arcs = [(x + '@', ('O', x))]
    if x in SON_OPT and _son_onset(c):
        arcs.append((x, 'K'))                 # optional sonorant coda
    return arcs


RULE4_FST = ('#', _rule4_step)


# Rule 7. States: 'N' (no trigger in reach) or (v, n), a trigger v that is n = 0, 1 or 2
# consonants to the right. For Telugu v is /i/ or /ɐ/, so these are I0-I2 and A0-A2 in
# the figure.
def _rule7_step(state, x):
    if x in APICAL:
        return [(x, 'N')]                     # an apical stop blocks copying
    if x in CONS:
        if state == 'N':
            return [(x, 'N')]
        v, n = state
        return [(x, (v, n + 1) if n < 2 else 'N')]
    if x == '@':
        if state == 'N':
            return [(DEFAULT, 'N')]
        y = copy_quality(state[0])
        return [(y, (y, 0))]                  # the copy can trigger the next @ (chains)
    if is_trigger(x):
        return [(x, (x, 0))]
    return [(x, 'N')]                         # any other stored vowel ends the chain


RULE7_FST = ('N', _rule7_step)


def check(urs, n_random=3000, seed=1):
    """Compare the transducers with the window maps on every intermediate form the given
    URs produce, and on random strings. Returns the number of mismatches."""
    rng = random.Random(seed)
    bad = 0
    before4 = set()
    for ur in urs:
        for a in r1c(r1b(r1a(ur))):
            before4.add(r3(r2(a)))
    for s in before4:
        if run_rtl(RULE4_FST, s) != r4(s):
            bad += 1
        for b in r4(s):
            t = r6(r5(b))
            if run_rtl(RULE7_FST, t) != {r7_rosl(t)}:
                bad += 1
    alphabet = 'kdrtpmnliaeAE@cs'
    for _ in range(n_random):
        t = ''.join(rng.choice(alphabet) for _ in range(rng.randint(1, 10)))
        if run_rtl(RULE7_FST, t) != {r7_rosl(t)}:
            bad += 1
        plain = t.replace('@', '')
        if run_rtl(RULE4_FST, plain) != r4(plain):
            bad += 1
    return bad
