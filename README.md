# Moraic Licensing in Telugu Verb Stems

Code for my paper *Moraic Licensing in Telugu Verb Stems: Anaptyxis and Copy Harmony as Strictly Local Functions* (Koushik K. V.).

It implements the ordered rules of the paper's Table 15, runs them on 110 underlying forms from one speaker's idiolect, and checks the claims of §8: each rule is strictly local, and the two right-to-left rules can be written as small finite-state transducers.

---

## The pattern

Telugu verb stems alternate in their medial vowels:

| Form | Gloss |
|---|---|
| [kud**u**ɾ**u**täːnu] | ‘I settle’ |
| [kud**i**ɾ**i**näːnu] | ‘I settled’ |
| [kud**ɐ**ɾ**ɐ**nu] | ‘I do not settle’ |

Following Wilkinson (1974b) and Pulipaty (in prep.), the paper treats these vowels as inserted rather than stored. The lexicon keeps only the consonants and the root-initial vowel, √kudɾ. Each inserted vowel takes all the vowel features of the next short vowel unless an apical stop intervenes, and is [u] otherwise. Stored vowels never change.

## The generalizations

| | |
|---|---|
| **G1** | The medial consonants of a stem are adjacent underlyingly. |
| **G2** | A medial vowel occurs between two consonants or after a final consonant, never between a consonant and a vowel. |
| **G3** | Its quality is that of the next vowel to the right if that vowel is short [i] or [ɐ] and no apical stop intervenes, and [u] otherwise. |
| **G4** | A medial vowel appears exactly where the adjacent consonants don't form a linked cluster. After a sonorant before an onset it is unstable. |
| **G5** | Only short [i] and [ɐ] trigger copy harmony, and only inserted vowels are targets. |

## The rules (Table 15)

The rules apply in this order. *k* is the size of the window each one needs (§8.1).

| # | Rule | What it does | Class | Example |
|---|---|---|---|---|
| 1a | Nasal place linking | A laminal nasal shares the place of a following stop or affricate | ISL, *k* = 2 | ten-p → temp |
| 1b | Coronal spreading | /t/ after apical /ɳ/ becomes apical | ISL, *k* = 2 | tiɳ-t → tiɳʈ |
| 1c | Liquid–strident linking | /ɾ, l/ share the place of a following /t͡ʃ/ unless a short vowel precedes them. Optional before a consonant | ISL, *k* = 4 (relation) | kudɾ-t͡ʃ → kudɾ̠t͡ʃ |
| 2 | Cluster reduction | The first half of [n̠t͡ʃ] or [t̚t͡ʃ] drops before a consonant, in four morphemes only | ISL, *k* = 3 | tempin̠t͡ʃt → tempit͡ʃt |
| 3 | Lenition | An unlinked /t͡ʃ/ becomes [s] before /t/ and after a long vowel before a front vowel. Before a back vowel it becomes a glide, [j] after a long vowel and [w] after a consonant | ISL, *k* = 3 | däːt͡ʃɐn → däːjɐn, teɾt͡ʃɐn → teɾwɐn |
| 4 | Syllabification and anaptyxis | Right to left: onsets first, then codas (obligatory if linked, optional for a sonorant). Every consonant left over gets an inserted vowel uₐ | ROSL, *k* = 3 (relation) | kudɾtäːn → kuduₐɾuₐtäːnuₐ |
| 5 | Consonant epenthesis | [n] between a short unrounded suffix vowel and another vowel | ISL, *k* = 2 | kuduɾiäː → kuduɾinäː |
| 6 | Laminalization | /ɳ/ → [n], except before [ʈ, ɖ] | ISL, *k* = 2 | tiɳupis → tinupis |
| 7 | Copy harmony | Right to left, uₐ copies a following short /i/ or /ɐ/ unless an apical stop intervenes, and is [u] otherwise | ROSL, *k* = 4 | kuduɾinäː → kudiɾinäː |
| 8 | Coalescence | A short vowel drops before a long vowel with the same [front] | ISL, *k* = 2 | kudiɾieː → kudiɾeː |

Optional rules (1c before a consonant, and the sonorant coda in rule 4) return every option. Nothing filters the outputs afterwards.

## Running it

You need Python 3.8 or newer. There's nothing to install.

```
python test_cascade.py
```

To see one form go through the rules:

```
$ python cascade.py tercan
/teɾt͡ʃɐn/
   UR  teɾt͡ʃɐn
   1a  teɾt͡ʃɐn
   1b  teɾt͡ʃɐn
   1c  teɾt͡ʃɐn
    2  teɾt͡ʃɐn
    3  teɾwɐn
    4  teɾuₐwɐnuₐ
    5  teɾuₐwɐnuₐ
    6  teɾuₐwɐnuₐ
    7  teɾɐwɐnu
    8  teɾɐwɐnu
  all outputs: [teɾɐwɐnu]
```

`python -m pytest` runs the same checks as tests, if you have pytest.

## What the tests show (§8.2)

```
110 underlying forms, 46 ill-formed or degraded forms
failures: 0
rule 7 as ISL with k = 4: differs from ROSL k = 4 on 2 forms
rule 7 as ISL with k = 5: differs from ROSL k = 4 on 0 forms
inputs whose variants differ in mora count: 0
outputs nobody has judged yet: 8
transducers vs window maps, mismatches: 0
```

- The cascade generates every accepted form and none of the 46 ill-formed or degraded ones. The test set includes the nonce root √pidɾ, the gerund and the adnominals.
- Copy harmony needs an output window. ROSL with *k* = 4 works. ISL with the same window misses the chains (˟[kuduɾipistäːnu]), and only ISL with *k* = 5 gets them by listing each one.
- The variants of each form have the same number of moras (mora invariance, §4.2).
- The eight unjudged outputs all come from the optional sonorant coda, and they're the kind Table 19 predicts.
- The transducers for rules 4 and 7 (Figures 2 and 3) agree with the window maps on every intermediate form and on 3,000 random strings.

## Files

| File | Contents |
|---|---|
| `cascade.py` | Features (Hayes 2009), rules 1a–8, `derive()` and `derivation()` |
| `transducers.py` | Rules 4 and 7 as explicit transducers, and the check against the window maps |
| `test_cascade.py` | The 110 test forms, grouped roughly as in the paper |

## Writing underlying forms

Each segment is one ASCII character, which keeps the windows easy to read. `ipa()` turns a string back into IPA.

| Symbol | IPA | | Symbol | IPA |
|---|---|---|---|---|
| `r` | ɾ | | `A E I O W` | äː eː iː oː uː |
| `a` | ɐ | | `K Q P` | kː dː pː |
| `T D H G` | ʈ ɖ ɳ ŋ | | `N R L` | n̠ ɾ̠ l̠ (linked) |
| `c J` | t͡ʃ d͡ʒ | | `x` / `q` | t̚ (reducible / not) |
| `@` | uₐ, the inserted vowel | | `Z` / `z` | mediative nasal (unlinked / linked) |

So /kudɾ-i-äː-n/ is written `kudriAn`, and the mediocausative /tiɳ-p-in-t͡ʃ-t-äː-n/ is `tiHpiZctAn`.

## What it cannot not model

- **The drutam:** it has no timing slot, so its sandhi happens before the cascade. The test forms are written with the result already in place.
- **The listed verbs:** the three verbs whose negatives the paper lists (‘see’, ‘get up’, ‘come’; Table 18).
- **Coastal coalescence:** the Coastal variety's [kudiɾæːnu].
- **Preferences between variants:** optional rules aren't ranked, so every variant they allow is generated.

## References

- Chandlee, Jane. 2014. *Strictly Local Phonological Processes*. PhD dissertation, University of Delaware.
- Chandlee, Jane, Rémi Eyraud and Jeffrey Heinz. 2014. Learning strictly local subsequential functions. *Transactions of the Association for Computational Linguistics* 2: 491–503.
- Chandlee, Jane, Rémi Eyraud and Jeffrey Heinz. 2015. Output strictly local functions. In *Proceedings of the 14th Meeting on the Mathematics of Language*, 112–125.
- Hayes, Bruce. 1986. Inalterability in CV phonology. *Language* 62(2): 321–351.
- Hayes, Bruce. 2009. *Introductory Phonology*. Malden, MA: Wiley-Blackwell.

The full bibliography is in the paper.

## Citation

Koushik K. V. *Moraic Licensing in Telugu Verb Stems: Anaptyxis and Copy Harmony as Strictly Local Functions.* Manuscript.
