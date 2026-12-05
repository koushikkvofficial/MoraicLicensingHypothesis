"""
The rule cascade from "Moraic Licensing in Telugu Verb Stems: Anaptyxis and Copy
Harmony as Strictly Local Functions" (Table 15 of the paper).

Every rule is written as a window map, so you can see how much context it needs:

    ISL-k   (input strictly local) the output at a position depends only on a
            window of k input symbols.                rules 1a, 1b, 2, 3, 5, 6, 8; 1c
    ROSL-k  (right output strictly local) the rule runs right to left, and the
            output at a position depends on the input symbol and the k-1 output
            symbols already written to its right.     rules 4 (k = 3) and 7 (k = 4)

Optional rules (1c before a consonant, the sonorant coda in rule 4) return every
option. Nothing filters the outputs afterwards.

Features follow Hayes (2009). Rules pick out and change segments by their features
(has, change, take_place, copy_quality) rather than by simply listing symbols.

Alphabet: one ASCII character per segment such that each window is easy to read.
ipa() converts a string to IPA.

    consonants   p b t d k g m n l r(ɾ) w j s
                 T ʈ   D ɖ   H ɳ   G ŋ   c t͡ʃ   J d͡ʒ
                 K kː  Q dː  P pː          geminates: one symbol and two timing slots
                 N n̠   R ɾ̠   L l̠           place linked to the next consonant
                 x t̚   reducible first half of /wɐt̚t͡ʃ/, /it̚t͡ʃ/, /tet̚t͡ʃ/
                 q t̚   non-reducible (/ɡit̚t͡ʃ/ ...)
                 Z     the nasal of the mediative /-in-t͡ʃ/ (rule 2 can delete it),
                 z     the same nasal once linked
    vowels       i u e o a(ɐ)    A äː  E eː  W uː  I iː  O oː
                 @     uₐ is the unspecified anaptyctic vowel of one mora weight

Run `python cascade.py kudrtAn` to see a derivation.
"""
import itertools
import sys

# --------------------------------------------------------------------------
# Features
# '+' and '-' are values; a feature missing from a bundle is unspecified.
# Length is not a feature: it's the number of moras (vowels) or timing slots
# (geminates), kept in MORAS and SLOTS.
# --------------------------------------------------------------------------

_STOP = dict(syllabic='-', consonantal='+', sonorant='-', continuant='-', delayed_release='-',
             approximant='-', nasal='-', lateral='-', tap='-')
_NAS = dict(syllabic='-', consonantal='+', sonorant='+', continuant='-', approximant='-',
            nasal='+', lateral='-', tap='-', voice='+')
_LIQ = dict(syllabic='-', consonantal='+', sonorant='+', continuant='+', approximant='+',
            nasal='-', voice='+')
_VOW = dict(syllabic='+', consonantal='-', sonorant='+', continuant='+', approximant='+',
            nasal='-', voice='+', DORSAL='+')

LAB = dict(LABIAL='+', CORONAL='-', DORSAL='-')
LAM = dict(LABIAL='-', CORONAL='+', DORSAL='-', anterior='+', distributed='+')   # laminal t d n s ɾ l
API = dict(LABIAL='-', CORONAL='+', DORSAL='-', anterior='-', distributed='-')   # apical ʈ ɖ ɳ
PAL = dict(LABIAL='-', CORONAL='+', DORSAL='-', anterior='-', distributed='+')   # t͡ʃ d͡ʒ
VEL = dict(LABIAL='-', CORONAL='-', DORSAL='+', high='+', back='+')


def _b(*bundles, **extra):
    out = {}
    for d in bundles:
        out.update(d)
    out.update(extra)
    return out


FEAT = {
    'p': _b(_STOP, LAB, voice='-'), 'b': _b(_STOP, LAB, voice='+'),
    't': _b(_STOP, LAM, voice='-', strident='-'), 'd': _b(_STOP, LAM, voice='+', strident='-'),
    'T': _b(_STOP, API, voice='-', strident='-'), 'D': _b(_STOP, API, voice='+', strident='-'),
    'k': _b(_STOP, VEL, voice='-'), 'g': _b(_STOP, VEL, voice='+'),
    'c': _b(_STOP, PAL, voice='-', strident='+', delayed_release='+'),
    'J': _b(_STOP, PAL, voice='+', strident='+', delayed_release='+'),
    's': _b(_STOP, LAM, voice='-', strident='+', delayed_release='+', continuant='+'),
    'm': _b(_NAS, LAB), 'n': _b(_NAS, LAM), 'N': _b(_NAS, PAL), 'H': _b(_NAS, API), 'G': _b(_NAS, VEL),
    'l': _b(_LIQ, LAM, lateral='+', tap='-'), 'L': _b(_LIQ, PAL, lateral='+', tap='-'),
    'r': _b(_LIQ, LAM, lateral='-', tap='+'), 'R': _b(_LIQ, PAL, lateral='-', tap='+'),
    'w': dict(syllabic='-', consonantal='-', sonorant='+', continuant='+', approximant='+', nasal='-',
              voice='+', LABIAL='+', round='+', CORONAL='-', DORSAL='+', high='+', back='+'),
    'j': dict(syllabic='-', consonantal='-', sonorant='+', continuant='+', approximant='+', nasal='-',
              voice='+', LABIAL='-', CORONAL='-', DORSAL='+', high='+', front='+', back='-'),
    'i': _b(_VOW, high='+', low='-', front='+', back='-', round='-'),
    'u': _b(_VOW, high='+', low='-', front='-', back='+', round='+'),
    'e': _b(_VOW, high='-', low='-', front='+', back='-', round='-'),
    'o': _b(_VOW, high='-', low='-', front='-', back='+', round='+'),
    'a': _b(_VOW, high='-', low='+', front='-', back='-', round='-'),   # ɐ
    '@': dict(syllabic='+', consonantal='-', sonorant='+'),            # uₐ, no vowel features
}
# Long vowels and geminates share the bundle of their short counterpart.
for long_, short in zip('AEWIO', 'aeuio'):
    FEAT[long_] = FEAT[short]
for gem, single in zip('KQP', 'kdp'):
    FEAT[gem] = FEAT[single]
FEAT['x'] = FEAT['q'] = _b(_STOP, PAL, voice='-', strident='-')   # t̚, already sharing t͡ʃ's place
FEAT['Z'] = FEAT['n']
FEAT['z'] = FEAT['N']

MORAS = {v: (2 if v in 'AEWIO' else 1) for v in FEAT if FEAT[v].get('syllabic') == '+'}
SLOTS = {c: (2 if c in 'KQP' else 1) for c in FEAT if FEAT[c].get('syllabic') == '-'}
CANON = 'pbtdTDkgcJsmnNHGlLrRwjiueoa'   # what a feature-changing rule is allowed to output

PLACE = ('LABIAL', 'CORONAL', 'DORSAL', 'anterior', 'distributed', 'high', 'back')
QUALITY = ('high', 'low', 'front', 'back', 'round')   # what copy harmony copies


def has(x, **spec):
    """True if x has all the given feature values (always False for the edge '#')."""
    f = FEAT.get(x)
    return f is not None and all(f.get(k) == v for k, v in spec.items())


def cls(**spec):
    return {x for x in FEAT if has(x, **spec)}


def place(x):
    return tuple(FEAT[x].get(k) for k in PLACE)


def seg(bundle):
    """The one plain symbol whose bundle is exactly this one."""
    hits = [x for x in CANON if FEAT[x] == bundle]
    if len(hits) != 1:
        raise ValueError(f'no unique segment for {bundle}')
    return hits[0]


def change(x, **spec):
    return seg(_b(FEAT[x], **spec))


def take_place(x, y, **spec):
    """x linked to y's place specification (plus any other values in spec)."""
    b = {k: v for k, v in FEAT[x].items() if k not in PLACE}
    b.update({k: v for k, v in FEAT[y].items() if k in PLACE})
    b.update(spec)
    return seg(b)


def is_trigger(v):
    """Copy harmony triggers are short [−round] vowels, i.e. /i/ and /ɐ/ after the root vowel."""
    return has(v, syllabic='+', round='-') and MORAS.get(v) == 1


def copy_quality(v):
    return seg(_b(_VOW, **{k: FEAT[v][k] for k in QUALITY}))


DEFAULT = seg(_b(_VOW, high='+', low='-', front='-', back='+', round='+'))   # u
TEE = dict(sonorant='-', continuant='-', strident='-', voice='-', CORONAL='+', anterior='+')  # /t/
APICAL = cls(anterior='-', distributed='-', sonorant='-')   # ʈ ɖ, which block copy harmony

VOW = cls(syllabic='+')                    # includes @
LONG = {v for v in VOW if MORAS[v] == 2}
CONS = cls(syllabic='-')                   # consonants and glides
GEM = {c for c in CONS if SLOTS[c] == 2}

# Linking is structure (one place specification on two consonants), not a feature value,
# so the linked consonants get their own symbols. This set only matters for rule 3.
LINKED_LEFT = set('NzRLxq')

# Clusters whose two halves share one place specification (Table 10). They have to be
# listed: [dt] has the same place values as [nd] but two specifications, not one.
VALID = {('n', 't'), ('n', 'd'), ('m', 'p'), ('m', 'b'), ('G', 'k'), ('G', 'g'), ('N', 'c'),
         ('N', 'J'), ('z', 'c'), ('H', 'T'), ('H', 'D'), ('s', 't'), ('R', 'c'), ('L', 'c'),
         ('x', 'c'), ('q', 'c')}
assert all(place(a) == place(b) for a, b in VALID)

# Sonorants with a place of their own, which may optionally be a coda (rule 4c).
# [ŋ] is always linked, and rule 1a always links the mediative nasal first.
SON_OPT = cls(consonantal='+', sonorant='+') - LINKED_LEFT - {'G', 'Z'}
assert SON_OPT == set('mnHlr')


def isl(s, k, f):
    """Apply f at each position of s, giving it the input window s[i-k+1 .. i+k-1]
    (padded with '#'). f returns what to write for position i."""
    pad = '#' * k
    t = pad + s + pad
    return ''.join(f(t[i - k + 1:i + k]) for i in range(k, k + len(s)))


# --------------------------------------------------------------------------
# Rule 1a  Nasal place linking                                   ISL, k = 2
# A laminal nasal takes the place of a following stop or affricate:
# n -> m / _ p b,  n -> ŋ / _ k g,  n -> n̠ / _ t͡ʃ d͡ʒ.  Before t d it already
# has the same place values, so it just stays n.
#   /ten-p-t-äː-n/ -> [temputäːnu]      without it: *[tenuputäːnu]
# --------------------------------------------------------------------------
def r1a(s):
    def f(w):
        x, nx = w[1], w[2]
        if has(x, nasal='+', anterior='+', distributed='+') and has(nx, sonorant='-', continuant='-'):
            y = take_place(x, nx)
            if x == 'Z':                        # keep track of the mediative nasal
                y = {'n': 'Z', 'N': 'z'}.get(y, y)
            return y
        return x
    return isl(s, 2, f)


# --------------------------------------------------------------------------
# Rule 1b  Coronal spreading                                     ISL, k = 2
# /t/ after apical /ɳ/ becomes apical:  t -> ʈ / ɳ _
#   /tiɳ-t-äː-n/ -> [tiɳʈäːnu]         without it: *[tinutäːnu]
# --------------------------------------------------------------------------
def r1b(s):
    return isl(s, 2, lambda w: take_place(w[1], w[0])
               if has(w[1], **TEE) and has(w[0], nasal='+', anterior='-', distributed='-')
               else w[1])


# --------------------------------------------------------------------------
# Rule 1c  Liquid–strident linking                    ISL, k = 4 (a relation)
# ɾ, l -> ɾ̠, l̠ before t͡ʃ d͡ʒ, but not after a short vowel. Obligatory
# before a vowel, optional before a consonant, so both options come back.
#   /kudɾ-t͡ʃ-i-äː-n/ -> [kudiɾ̠t͡ʃinäːnu]
#   /kudɾ-t͡ʃ-t-äː-n/ -> [kuduɾ̠t͡ʃutäːnu] ~ [kuduɾustäːnu]
#   /teɾ-t͡ʃ-i-äː-n/  -> [teɾit͡ʃinäːnu]  (short vowel, no linking)
# The window is the symbol before the liquid, the liquid, the strident and
# the symbol after it.
# --------------------------------------------------------------------------
def r1c(s):
    sites, optional = [], []
    for i in range(len(s) - 1):
        if (has(s[i], consonantal='+', sonorant='+', nasal='-') and s[i] not in LINKED_LEFT
                and has(s[i + 1], strident='+', continuant='-')):
            left = s[i - 1] if i > 0 else '#'
            if left in VOW and MORAS[left] == 1:
                continue
            sites.append(i)
            after = s[i + 2] if i + 2 < len(s) else '#'
            optional.append(after not in VOW)
    outs = set()
    for choice in itertools.product(*[[0, 1] if o else [1] for o in optional]):
        t = list(s)
        for i, c in zip(sites, choice):
            if c:
                t[i] = take_place(s[i], s[i + 1])
        outs.add(''.join(t))
    return outs


# --------------------------------------------------------------------------
# Rule 2  Cluster reduction                                      ISL, k = 3
# The first half of a linked cluster goes before another consonant, but only
# in four morphemes: the mediative /-in-t͡ʃ/ and /wɐt̚t͡ʃ/, /it̚t͡ʃ/, /tet̚t͡ʃ/.
# Since it's restricted to those morphemes, it's stated on their symbols.
#   /ten-p-in-t͡ʃ-t-äː-n/ -> tempictAn -> (rule 3) [tempistäːnu]
# --------------------------------------------------------------------------
def r2(s):
    return isl(s, 3, lambda w: '' if w[2] in 'zx' and w[3] == 'c' and w[4] in CONS else w[2])


# --------------------------------------------------------------------------
# Rule 3  Lenition                                               ISL, k = 3
# An unlinked t͡ʃ
#   (a) -> s before /t/ (and shares its place)
#   (b) -> s between a long vowel and a front vowel
#   (c) -> j between a long vowel and a back vowel, w after a consonant
#       and before a back vowel
# A t͡ʃ whose place is linked to the consonant on its left never lenites.
# Roots end in a consonant, so t͡ʃ is never right after a short vowel.
#   /teɾ-t͡ʃ-t-äː-n/ -> [teɾustäːnu]     /teɾ-t͡ʃ-ɐ-n/ -> [teɾɐwɐnu]
#   /däː-t͡ʃ-i-äː-n/ -> [däːsinäːnu]     /däː-t͡ʃ-ɐ-n/ -> [däːjɐnu]
# --------------------------------------------------------------------------
def r3(s):
    def f(w):
        l, x, r = w
        if not (has(x, strident='+', continuant='-', voice='-') and l not in LINKED_LEFT):
            return x
        if has(r, **TEE):
            return take_place(x, r, continuant='+')                  # (a)
        if r in VOW and l in LONG:
            return 's' if has(r, front='+') else 'j'                  # (b), (c)
        if r in VOW and l in CONS and not has(r, front='+'):
            return 'w'                                                # (c)
        return x
    return isl(s, 3, lambda w: f((w[1], w[2], w[3])))


# --------------------------------------------------------------------------
# Rule 4  Syllabification and anaptyxis                 ROSL, k = 3 (a relation)
# Right to left:
#   (a) each vowel heads a syllable, with one mora if short, two if long
#   (b) a consonant before a vowel is its onset
#   (c) a consonant before an onset is a coda with a mora: always if it shares
#       the onset's place (VALID), optionally if it's a sonorant with its own
#       place and the onset is [+consonantal, −strident]
#   (d) any consonant left over gets an inserted vowel @ after it; a word-final
#       consonant always does
# It has to look at its own output: once [m] is a coda in /tɐɾm-t/, [ɾ] isn't
# before an onset any more, so *[tɐɾmtäːnu] never comes out. No filter needed.
#   /kudɾ-t-äː-n/ -> kud@r@tAn@ -> (rule 7) [kuduɾutäːnu]
#   /doɾk-t-äː-n/ -> dor@k@tAn@ ~ dork@tAn@
# transducers.py has the same rule as an explicit transducer.
# --------------------------------------------------------------------------
K_SYL = 3


def _son_onset(c):
    """An onset that lets a sonorant be a coda without sharing its place:
    not a strident (a liquid links to it or stays stray) and not a glide."""
    return has(c, consonantal='+') and not has(c, strident='+')


def r4(s):
    outs = set()

    def go(i, o):                        # i: input position; o: output already built to the right
        if i < 0:
            outs.add(o)
            return
        x = s[i]
        win = (o + '#' * K_SYL)[:K_SYL - 1]
        if x not in CONS or win[0] in VOW:            # vowel, or onset
            go(i - 1, x + o)
            return
        if win[0] == '#':                             # word-final consonant
            go(i - 1, x + '@' + o)
            return
        next_is_onset = win[1] in VOW
        if next_is_onset and (x, win[0]) in VALID:    # shared place: must be a coda
            go(i - 1, x + o)
            return
        if next_is_onset and x in SON_OPT and _son_onset(win[0]):
            go(i - 1, x + o)                          # optional sonorant coda
        go(i - 1, x + '@' + o)                        # anaptyxis

    go(len(s) - 1, '')
    return outs


# --------------------------------------------------------------------------
# Rule 5  Consonant epenthesis                                   ISL, k = 2
# n is inserted after a short unrounded vowel before another vowel. Only
# suffix vowels end up in that position. It doesn't apply where rule 8 is
# going to merge the two vowels (i + eː).
#   kud@ri + Ān -> [kudiɾinäːnu]     kud@ra + i -> [kudɐɾɐni]
# The drutam of the compounding stem /-ɐⁿ/ isn't handled here: it has no
# timing slot, so its sandhi is done before the cascade and the URs are
# written with the result.
# --------------------------------------------------------------------------
def _merges(x, y):
    """Rule 8's context: short vowel + long vowel, same [front]."""
    return (has(x, syllabic='+') and has(y, syllabic='+') and MORAS.get(x) == 1
            and MORAS.get(y) == 2 and FEAT[x].get('front') == FEAT[y].get('front'))


def r5(s):
    n = seg(_b(_NAS, LAM))
    return isl(s, 2, lambda w: (n + w[1])
               if has(w[1], syllabic='+')
               and has(w[0], syllabic='+', round='-') and MORAS.get(w[0]) == 1
               and not _merges(w[0], w[1]) else w[1])


# --------------------------------------------------------------------------
# Rule 6  Laminalization                                         ISL, k = 2
# Apical ɳ -> n, except before ʈ ɖ. It comes after 1a, so the new n doesn't
# assimilate: [tinpistäːnu], not *[timpistäːnu].
# --------------------------------------------------------------------------
def r6(s):
    return isl(s, 2, lambda w: change(w[1], anterior='+', distributed='+')
               if has(w[1], sonorant='+', anterior='-', distributed='-')
               and not has(w[2], anterior='-', distributed='-') else w[1])


# --------------------------------------------------------------------------
# Rule 7  Copy harmony                                           ROSL, k = 4
# An inserted @ copies the vowel features of the next vowel to its right if
# that vowel is short /i/ or /ɐ/ and no apical stop is in between. Otherwise
# it's [u]. It runs right to left, so chains work: the first @ sees the
# second one after it has already been filled in.
#   kud@r@pis... -> kud@ripis... -> kudiripis... = [kudiɾipistäːnu]
#   /kudɾ-ʈɐ/ -> [kuduɾuʈɐ] (blocked by ʈ), not *[kudɐɾɐʈɐ]
# The window is @ plus the three output symbols after it (@ C V or @ C C V).
# Stated over the input instead, the rule needs k = 5 (r7_isl below).
# --------------------------------------------------------------------------
K_ROSL = 4


def r7_rosl(s):
    out = [''] * len(s)
    for i in range(len(s) - 1, -1, -1):
        x = s[i]
        if x != '@':
            out[i] = x
            continue
        win = (''.join(out[i + 1:]) + '#' * K_ROSL)[:K_ROSL - 1]
        k = next((j for j, y in enumerate(win) if y in VOW or y == '#'), len(win))
        v = win[k] if k < len(win) else '#'
        blocked = any(y in APICAL for y in win[:k])
        out[i] = copy_quality(v) if is_trigger(v) and not blocked else DEFAULT
    return ''.join(out)


def r7_isl(k):
    """Rule 7 as an ISL-k function instead: @ and the k-1 input symbols after it,
    looking through any other @ in the window. Works on these stems from k = 5."""
    def g(s):
        def f(i):
            if s[i] != '@':
                return s[i]
            win = (s[i + 1:] + '#' * k)[:k - 1]
            m = next((j for j, y in enumerate(win) if (y in VOW and y != '@') or y == '#'), len(win))
            v = win[m] if m < len(win) else '#'
            blocked = any(y in APICAL for y in win[:m])
            return copy_quality(v) if is_trigger(v) and not blocked else DEFAULT
        return ''.join(f(i) for i in range(len(s)))
    return g


# --------------------------------------------------------------------------
# Rule 8  Coalescence                                            ISL, k = 2
# A short vowel disappears before a long vowel with the same [front]:
# i + eː -> eː. Ordered after rule 7, which has already copied the /i/:
#   /kudɾ-i-eː/ -> [kudiɾeː], not *[kuduɾeː]
# (The Coastal variety also merges i + äː into [æː]; that isn't modelled.)
# --------------------------------------------------------------------------
def r8(s):
    out = []
    for k, x in enumerate(s):
        if k + 1 < len(s) and _merges(x, s[k + 1]):
            continue
        out.append(x)
    return ''.join(out)


# --------------------------------------------------------------------------
# Putting it together
# --------------------------------------------------------------------------
def derive(ur, harmony=r7_rosl, syllabify=r4):
    """All the outputs of the cascade for an underlying form."""
    outs = set()
    for a in r1c(r1b(r1a(ur))):
        for b in syllabify(r3(r2(a))):
            outs.add(r8(harmony(r6(r5(b)))).replace('@', 'u'))
    return outs


def derivation(ur):
    """One derivation step by step, with no optional rule applied."""
    steps = [('UR', ur)]
    s = r1a(ur); steps.append(('1a', s))
    s = r1b(s); steps.append(('1b', s))
    s = min(r1c(s), key=lambda t: sum(ch in 'RL' for ch in t)); steps.append(('1c', s))
    s = r2(s); steps.append(('2', s))
    s = r3(s); steps.append(('3', s))
    s = max(r4(s), key=lambda t: t.count('@')); steps.append(('4', s))
    s = r5(s); steps.append(('5', s))
    s = r6(s); steps.append(('6', s))
    s = r7_rosl(s); steps.append(('7', s))
    s = r8(s); steps.append(('8', s))
    return steps


def moras(s):
    """Count moras: short vowel 1, long vowel 2, a coda 1 (Weight-by-Position),
    a geminate 1 for its first half."""
    m = 0
    for i, ch in enumerate(s):
        nx = s[i + 1] if i + 1 < len(s) else '#'
        if ch in LONG:
            m += 2
        elif ch in VOW:
            m += 1
        elif ch in GEM or (ch in CONS and nx in CONS):
            m += 1
    return m


IPA = {'c': 't͡ʃ', 'J': 'd͡ʒ', 'T': 'ʈ', 'D': 'ɖ', 'H': 'ɳ', 'G': 'ŋ', 'N': 'n̠', 'z': 'n̠', 'Z': 'n',
       'R': 'ɾ̠', 'L': 'l̠', 'K': 'kː', 'Q': 'dː', 'P': 'pː', 'x': 't̚', 'q': 't̚', 'r': 'ɾ', 'g': 'ɡ',
       'a': 'ɐ', 'A': 'äː', 'E': 'eː', 'W': 'uː', 'I': 'iː', 'O': 'oː', '@': 'uₐ'}


def ipa(s):
    return ''.join(IPA.get(ch, ch) for ch in s)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('usage: python cascade.py UR [UR ...]    e.g.  python cascade.py kudrtAn kudrciAn')
        sys.exit(1)
    for ur in sys.argv[1:]:
        print(f'/{ipa(ur)}/')
        for name, form in derivation(ur):
            print(f'  {name:>3}  {ipa(form)}')
        print('  all outputs:', ', '.join(f'[{ipa(o)}]' for o in sorted(derive(ur))))
        print()
