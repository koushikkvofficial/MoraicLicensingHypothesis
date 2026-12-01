"""
Test forms for the cascade (§8.2 of the paper).

Each case is (underlying form, accepted surface forms, ill-formed or degraded forms).
The cascade has to produce every accepted form and none of the bad ones.

    python test_cascade.py        full report
    python -m pytest              same checks as tests
"""
from cascade import derive, ipa, moras, r7_isl
from transducers import check as check_transducers

# Inflections written in the ASCII alphabet (see cascade.py)
T = 'tAn'      # nonpast 1sg  -t-äː-n
I = 'iAn'      # past 1sg     -i-äː-n
NEG = 'an'     # negative 1sg -ɐ-n


def mc(root, infl):
    """Mediocausative -p-in-t͡ʃ ('make Y do X')."""
    return root + 'piZc' + infl


CASES = [
    # --- linked clusters are never broken --------------------------------------
    ('panc' + T, ['pɐn̠t͡ʃutäːnu'], []), ('panc' + I, ['pɐn̠t͡ʃinäːnu'], []),
    ('panc' + NEG, ['pɐn̠t͡ʃɐnu'], []),
    ('piHD' + T, ['piɳɖutäːnu'], []), ('pond' + T, ['pondutäːnu'], []),
    ('poGg' + I, ['poŋɡinäːnu'], []),
    ('taP' + T, ['tɐpːutäːnu'], []), ('noK' + T, ['nokːutäːnu'], []),
    ('noK' + I, ['nokːinäːnu'], []), ('noK' + NEG, ['nokːɐnu'], []),
    ('kuHT' + T, ['kuɳʈutäːnu'], []), ('giqc' + T, ['ɡit̚t͡ʃutäːnu'], []),
    ('guQ' + T, ['ɡudːutäːnu'], []),
    ('wang' + T, ['wɐŋɡutäːnu'], []), ('wanc' + T, ['wɐn̠t͡ʃutäːnu'], ['wɐstäːnu']),
    ('wanp' + T, ['wɐmputäːnu'], []),
    ('tenp' + T, ['temputäːnu'], ['tenuputäːnu']), ('tenc' + T, ['ten̠t͡ʃutäːnu'], []),

    # --- apical ɳ: spreading before t, laminal n elsewhere -------------------------
    ('tiH' + T, ['tiɳʈäːnu'], ['tinutäːnu']), ('wiH' + T, ['wiɳʈäːnu'], []),
    ('tiH' + NEG, ['tinɐnu'], []),
    (mc('tiH', T), ['tinipistäːnu', 'tinpistäːnu'], ['timpistäːnu']),
    ('tiH' + 'dAm', ['tindäːmu'], []),
    ('goHg' + T, ['ɡonuɡutäːnu', 'ɡonɡutäːnu'], ['ɡoŋɡutäːnu']),

    # --- anaptyxis and copy harmony --------------------------------------------
    ('kudr' + T, ['kuduɾutäːnu'], []),
    ('kudr' + I, ['kudiɾinäːnu'], ['kuduɾinäːnu']),
    ('kudr' + NEG, ['kudɐɾɐnu'], []),
    (mc('kudr', T), ['kudiɾipistäːnu', 'kudiɾpistäːnu'],
     ['kuduɾipistäːnu', 'kuduɾpistäːnu', 'kidiɾipistäːnu']),
    (mc('kudr', I), ['kudiɾipin̠t͡ʃinäːnu'], []),
    ('palk' + T, ['pɐlukutäːnu', 'pɐlkutäːnu'], []), ('palk' + I, ['pɐlikinäːnu'], []),
    ('palk' + NEG, ['pɐlɐkɐnu'], []),
    ('ragl' + T, ['ɾɐɡulutäːnu'], []), ('ragl' + I, ['ɾɐɡilinäːnu'], []),
    ('telp' + T, ['teluputäːnu', 'telputäːnu'], []),
    (mc('noK', T), ['nokːipistäːnu'], []), (mc('noK', I), ['nokːipin̠t͡ʃinäːnu'], []),
    (mc('pond', I), ['pondipin̠t͡ʃinäːnu'], []),
    ('dork' + T, ['doɾukutäːnu', 'doɾkutäːnu'], []),
    ('wetk' + T, ['wetukutäːnu'], ['wetkutäːnu']),
    ('tarm' + T, ['tɐɾumutäːnu', 'tɐɾmutäːnu', 'tɐɾumtäːnu'], ['tɐɾmtäːnu']),
    ('wadl' + T, ['wɐdulutäːnu', 'wɐdultäːnu'], []),
    ('kudr' + 'tE', ['kuduɾuteː'], []), ('kudr' + 'itE', ['kudiɾiteː'], []),
    ('pidr' + I, ['pidiɾinäːnu'], []),                        # nonce root

    # --- gerund and adnominals -------------------------------------------------
    ('kudrTa', ['kuduɾuʈɐ'], ['kudɐɾɐʈɐ']),                   # ʈ blocks copying
    ('kudr' + 'ia', ['kudiɾinɐ'], ['kuduɾinɐ', 'kudiɾiɐ']),    # past adnominal
    ('kudr' + 'ai', ['kudɐɾɐni'], ['kuduɾɐni', 'kudiɾɐni', 'kudɐɾɐi']),   # negative adnominal
    # nonpast adnominal -i-eː: copy the /i/ first, then merge i + eː
    ('kudr' + 'iE', ['kudiɾeː'], ['kuduɾeː', 'kudiɾineː']),
    ('pidr' + 'iE', ['pidiɾeː'], ['piduɾeː']),
    ('cedr' + 'iE', ['t͡ʃediɾeː'], []), ('bedr' + 'iE', ['bediɾeː'], []),
    ('medl' + 'iE', ['medileː'], []), ('aDg' + 'iE', ['ɐɖiɡeː'], ['ɐɖuɡeː']),

    # --- the strident t͡ʃ: linking and lenition --------------------------------
    # liquid after a consonant: linked (optionally before t)
    ('kudrc' + T, ['kuduɾustäːnu', 'kuduɾ̠t͡ʃutäːnu'], ['kuduɾut͡ʃutäːnu']),
    ('kudrc' + I, ['kudiɾ̠t͡ʃinäːnu'], ['kuduɾ̠t͡ʃinäːnu', 'kuduɾut͡ʃinäːnu', 'kudiɾit͡ʃinäːnu']),
    ('kudrc' + NEG, ['kudɐɾ̠t͡ʃɐnu'], ['kuduɾut͡ʃɐnu', 'kudɐɾɐt͡ʃɐnu', 'kudɐɾɐwɐnu']),
    # liquid (or ɖ) after a short vowel: never linked; t͡ʃ stays before i, s before t, w before ɐ
    ('parc' + T, ['pɐɾustäːnu'], ['pɐɾ̠t͡ʃutäːnu', 'pɐɾut͡ʃutäːnu']),
    ('parc' + I, ['pɐɾit͡ʃinäːnu'], ['pɐɾ̠t͡ʃinäːnu', 'pɐɾisinäːnu']),
    ('parc' + NEG, ['pɐɾɐwɐnu'], ['pɐɾɐt͡ʃɐnu', 'pɐɾ̠t͡ʃɐnu']),
    ('terc' + T, ['teɾustäːnu'], ['teɾstäːnu', 'teɾ̠t͡ʃutäːnu']),
    ('terc' + I, ['teɾit͡ʃinäːnu'], ['teɾ̠t͡ʃinäːnu']),
    ('terc' + NEG, ['teɾɐwɐnu'], ['teɾɐt͡ʃɐnu']),
    ('karc' + T, ['kɐɾustäːnu'], []), ('karc' + I, ['kɐɾit͡ʃinäːnu'], []),
    ('karc' + NEG, ['kɐɾɐwɐnu'], ['kɐɾwɐnu']),
    ('pilc' + T, ['pilustäːnu'], []), ('pilc' + I, ['pilit͡ʃinäːnu'], ['pil̠t͡ʃinäːnu']),
    ('pilc' + NEG, ['pilɐwɐnu'], []),
    ('kolc' + T, ['kolustäːnu'], []), ('kolc' + I, ['kolit͡ʃinäːnu'], []),
    ('kolc' + NEG, ['kolɐwɐnu'], []),
    ('tuDc' + T, ['tuɖustäːnu'], []), ('tuDc' + I, ['tuɖit͡ʃinäːnu'], []),
    ('tuDc' + NEG, ['tuɖɐwɐnu'], []),
    ('EDc' + T, ['eːɖustäːnu'], []), ('EDc' + I, ['eːɖit͡ʃinäːnu'], []),
    ('EDc' + NEG, ['eːɖɐwɐnu'], []),
    # liquid after a long vowel: linked, optionally before t
    ('mArc' + T, ['mäːɾ̠t͡ʃutäːnu', 'mäːɾustäːnu'], []),
    ('kAlc' + T, ['käːl̠t͡ʃutäːnu', 'käːlustäːnu'], []),
    ('mArc' + NEG, ['mäːɾ̠t͡ʃɐnu'], ['mäːɾɐwɐnu']),
    # right after a long vowel: s before t and front vowels, j before back vowels
    ('dAc' + T, ['däːstäːnu'], []), ('dAc' + I, ['däːsinäːnu'], ['däːt͡ʃinäːnu']),
    ('dAc' + NEG, ['däːjɐnu'], ['däːt͡ʃɐnu', 'däːnu']),
    ('cEc' + T, ['t͡ʃeːstäːnu'], []), ('cEc' + I, ['t͡ʃeːsinäːnu'], ['t͡ʃeːt͡ʃinäːnu']),
    ('cEc' + NEG, ['t͡ʃeːjɐnu'], []),
    ('gIc' + T, ['ɡiːstäːnu'], []), ('gIc' + I, ['ɡiːsinäːnu'], []), ('gIc' + NEG, ['ɡiːjɐnu'], []),
    ('mWc' + NEG, ['muːjɐnu'], []), ('kOc' + I, ['koːsinäːnu'], []), ('kOc' + NEG, ['koːjɐnu'], []),
    ('cWc' + T, ['t͡ʃuːstäːnu'], []), ('cWc' + I, ['t͡ʃuːsinäːnu'], []),

    # --- augments and cluster reduction ----------------------------------------
    ('dAg' + T, ['däːɡutäːnu'], []), ('dAp' + T, ['däːputäːnu'], []),
    (mc('dA', T), ['däːpistäːnu'], []), (mc('dA', I), ['däːpin̠t͡ʃinäːnu'], []),
    (mc('wan', T), ['wɐmpistäːnu'], []), (mc('wan', I), ['wɐmpin̠t͡ʃinäːnu'], []),
    (mc('ten', T), ['tempistäːnu'], ['tempit͡ʃutäːnu']), (mc('ten', I), ['tempin̠t͡ʃinäːnu'], []),
    ('kadl' + 'iZc' + T, ['kɐdilistäːnu'], []), ('kadl' + 'iZc' + I, ['kɐdilin̠t͡ʃinäːnu'], []),
    ('waxc' + T, ['wɐstäːnu'], []), ('waxc' + I, ['wɐt̚t͡ʃinäːnu'], []),
    ('ixc' + T, ['istäːnu'], []),
    ('texc' + T, ['testäːnu'], []), ('texc' + I, ['tet̚t͡ʃinäːnu'], []),
]


def outputs(ur, **kw):
    return {ipa(o) for o in derive(ur, **kw)}


def problems():
    """Every missing or overgenerated form, as readable strings."""
    out = []
    for ur, good, bad in CASES:
        got = outputs(ur)
        out += [f'missing   /{ipa(ur)}/ -> [{g}]   got {sorted(got)}' for g in good if g not in got]
        out += [f'too many  /{ipa(ur)}/ -> [{b}]' for b in bad if b in got]
    return out


# pytest picks these up

def test_accepted_and_ill_formed():
    assert problems() == []


def test_isl5_agrees_with_rosl4():
    assert all(outputs(ur) == outputs(ur, harmony=r7_isl(5)) for ur, _, _ in CASES)


def test_mora_invariance():
    assert all(len({moras(o) for o in derive(ur)}) == 1 for ur, _, _ in CASES)


def test_transducers_match_window_maps():
    assert check_transducers([ur for ur, _, _ in CASES]) == 0


if __name__ == '__main__':
    n_bad = len({(ur, b) for ur, _, bs in CASES for b in bs})
    errors = problems()
    print(f'{len(CASES)} underlying forms, {n_bad} ill-formed or degraded forms')
    print(f'failures: {len(errors)}')
    for e in errors:
        print('  ', e)

    for k in (4, 5):
        diff = [ur for ur, _, _ in CASES if outputs(ur) != outputs(ur, harmony=r7_isl(k))]
        print(f'rule 7 as ISL with k = {k}: differs from ROSL k = 4 on {len(diff)} forms')

    not_iso = [ipa(ur) for ur, _, _ in CASES if len({moras(o) for o in derive(ur)}) > 1]
    print(f'inputs whose variants differ in mora count: {len(not_iso)}')

    extra = [(ipa(ur), o) for ur, good, _ in CASES for o in sorted(outputs(ur) - set(good))]
    print(f'outputs nobody has judged yet: {len(extra)}')
    for u, o in extra:
        print(f'   /{u}/ -> [{o}]')

    print('transducers vs window maps, mismatches:',
          check_transducers([ur for ur, _, _ in CASES]))
