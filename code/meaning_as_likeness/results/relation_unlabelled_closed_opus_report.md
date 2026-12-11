# Q3, test 1: an open rater on far pairs (claude-opus-5.5 (closed list, 3 asks, majority))

800 known pairs (control) and 100 far in both pairs, 100 near in both pairs, 100 random, no relation pairs, 100 random, any pairs, mixed blind. Intervals: 95% bootstrap over the pairs.

## Control

| relation | canonical name | recall | any relation | none |
|---|---|---|---|---|
| inflection | inflection | 95.0% [90.0, 99.0] | 98.0% [95.0, 100.0] | 2.0% [0.0, 5.0] |
| derivation | derivation | 90.0% [84.0, 96.0] | 99.0% [97.0, 100.0] | 1.0% [0.0, 3.0] |
| synonym | synonym | 84.0% [77.0, 91.0] | 91.0% [85.0, 96.0] | 9.0% [4.0, 15.0] |
| antonym | antonym | 88.0% [81.0, 94.0] | 95.0% [90.0, 99.0] | 5.0% [1.0, 10.0] |
| hypernym | hypernym | 35.0% [26.0, 45.0] | 65.0% [57.0, 74.0] | 35.0% [26.0, 43.0] |
| meronym | meronym | 63.0% [54.0, 72.0] | 88.0% [81.0, 94.0] | 12.0% [6.0, 19.0] |
| co-hyponym | co-hyponym | 39.0% [30.0, 48.0] | 48.0% [38.0, 57.0] | 52.0% [43.0, 62.0] |
| encyclopedic | encyclopedic | 83.0% [75.0, 90.0] | 95.0% [90.0, 99.0] | 5.0% [1.0, 10.0] |

None among all known pairs: 15.1% [12.6, 17.5].

| canonical name | relations | precision among known pairs |
|---|---|---|
| inflection | inflection | 100.0% [100.0, 100.0] |
| derivation | derivation | 78.3% [70.5, 85.1] |
| synonym | synonym | 81.4% [73.9, 88.1] |
| antonym | antonym | 97.9% [94.7, 100.0] |
| hypernym | hypernym | 81.2% [69.6, 91.7] |
| meronym | meronym | 86.1% [78.7, 93.7] |
| co-hyponym | co-hyponym | 79.0% [68.6, 88.9] |
| encyclopedic | encyclopedic | 71.6% [63.1, 79.4] |

Confusion (pairs of each drawn relation given each canonical name; a pair can be given several):

| drawn | pairs | inflection | derivation | synonym | antonym | hypernym | meronym | co-hyponym | encyclopedic | other names only | none |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inflection | 100 | 95 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| derivation | 100 | 11 | 90 | 0 | 2 | 0 | 0 | 0 | 3 | 0 | 1 |
| synonym | 100 | 1 | 2 | 84 | 0 | 3 | 2 | 0 | 1 | 0 | 9 |
| antonym | 100 | 0 | 21 | 1 | 88 | 0 | 0 | 11 | 1 | 0 | 5 |
| hypernym | 100 | 0 | 1 | 20 | 0 | 35 | 4 | 1 | 5 | 0 | 35 |
| meronym | 100 | 0 | 4 | 6 | 1 | 3 | 63 | 2 | 21 | 1 | 12 |
| co-hyponym | 100 | 0 | 0 | 2 | 0 | 4 | 1 | 39 | 2 | 0 | 52 |
| encyclopedic | 100 | 0 | 0 | 0 | 3 | 3 | 9 | 9 | 83 | 2 | 5 |

## Open subsets

| subset | pairs | with a relation | none | relations per pair | held in a dictionary |
|---|---|---|---|---|---|
| far in both | 100 | 0.0% [0.0, 0.0] | 100.0% [100.0, 100.0] | 0.000 | 0.0% [0.0, 0.0] |
| near in both | 100 | 23.0% [15.0, 32.0] | 77.0% [68.0, 85.0] | 0.230 | 0.0% [0.0, 0.0] |
| random, no relation | 100 | 1.0% [0.0, 3.0] | 99.0% [97.0, 100.0] | 0.010 | 0.0% [0.0, 0.0] |
| random, any | 100 | 1.0% [0.0, 3.0] | 99.0% [97.0, 100.0] | 0.010 | 0.0% [0.0, 0.0] |

Difference of the share with a relation (percentage points, 95% interval): far in both minus random, no relation -1.0 [-3.0, +0.0]; near in both minus random, no relation +22.0 [+14.0, +31.0]; near in both minus far in both +23.0 [+15.0, +32.0]; random, no relation minus random, any +0.0 [-3.0, +3.0]; far in both minus random, any -1.0 [-3.0, +0.0].

## far in both

| relation | pairs | share |
|---|---|---|
| none | 100 | 100.0% [100.0, 100.0] |

### far in both: none (100), first 40

- branch / quotation (PPMI-SVD -0.156, SGNS -0.129)
- disjunction / subterranean (PPMI-SVD -0.133, SGNS -0.135)
- inflationary / tortured (PPMI-SVD -0.113, SGNS -0.157)
- opera / conditional (PPMI-SVD -0.101, SGNS -0.148)
- australasia / kubrick (PPMI-SVD -0.151, SGNS -0.202)
- offshoot / spacecraft (PPMI-SVD -0.159, SGNS -0.116)
- related / ade (PPMI-SVD -0.097, SGNS -0.141)
- gregory / allowable (PPMI-SVD -0.12, SGNS -0.155)
- robotics / spots (PPMI-SVD -0.163, SGNS -0.122)
- er / centering (PPMI-SVD -0.104, SGNS -0.144)
- round / gifted (PPMI-SVD -0.115, SGNS -0.119)
- skunk / successive (PPMI-SVD -0.163, SGNS -0.14)
- briefly / guideline (PPMI-SVD -0.149, SGNS -0.144)
- noel / cords (PPMI-SVD -0.122, SGNS -0.11)
- zimmer / display (PPMI-SVD -0.123, SGNS -0.151)
- hostility / laboratory (PPMI-SVD -0.139, SGNS -0.136)
- semen / residential (PPMI-SVD -0.109, SGNS -0.112)
- android / consult (PPMI-SVD -0.096, SGNS -0.182)
- surprised / coaxial (PPMI-SVD -0.135, SGNS -0.13)
- club / utilised (PPMI-SVD -0.124, SGNS -0.114)
- boone / unwanted (PPMI-SVD -0.101, SGNS -0.13)
- edgar / aloes (PPMI-SVD -0.135, SGNS -0.103)
- determination / spa (PPMI-SVD -0.101, SGNS -0.127)
- olympiad / hide (PPMI-SVD -0.158, SGNS -0.162)
- theft / tun (PPMI-SVD -0.119, SGNS -0.124)
- cm / dishonest (PPMI-SVD -0.101, SGNS -0.15)
- neutral / sorcerer (PPMI-SVD -0.104, SGNS -0.133)
- sire / yugoslavian (PPMI-SVD -0.106, SGNS -0.174)
- deaf / elasticity (PPMI-SVD -0.119, SGNS -0.113)
- encroachment / fr (PPMI-SVD -0.102, SGNS -0.106)
- yes / yorktown (PPMI-SVD -0.119, SGNS -0.148)
- nineteenth / farad (PPMI-SVD -0.141, SGNS -0.149)
- lisbon / whip (PPMI-SVD -0.119, SGNS -0.124)
- latin / gale (PPMI-SVD -0.126, SGNS -0.115)
- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183)
- privately / midpoint (PPMI-SVD -0.096, SGNS -0.139)
- contemporaries / redirect (PPMI-SVD -0.1, SGNS -0.131)
- space / faux (PPMI-SVD -0.121, SGNS -0.108)
- nb / retaliation (PPMI-SVD -0.169, SGNS -0.177)
- territorial / copycat (PPMI-SVD -0.114, SGNS -0.142)

## near in both

| relation | pairs | share |
|---|---|---|
| none | 77 | 77.0% [68.0, 85.0] |
| co-hyponym | 8 | 8.0% [3.0, 13.0] |
| encyclopedic | 8 | 8.0% [3.0, 14.0] |
| hypernym | 3 | 3.0% [0.0, 6.0] |
| antonym | 1 | 1.0% [0.0, 3.0] |
| derivation | 1 | 1.0% [0.0, 3.0] |
| meronym | 1 | 1.0% [0.0, 3.0] |
| synonym | 1 | 1.0% [0.0, 3.0] |

### near in both: none (77), first 40

- certainty / understand (PPMI-SVD 0.464, SGNS 0.41)
- gamut / cyan (PPMI-SVD 0.482, SGNS 0.453)
- reckless / mischievous (PPMI-SVD 0.577, SGNS 0.396)
- episcopalian / jehovah (PPMI-SVD 0.526, SGNS 0.406)
- sayers / murphy (PPMI-SVD 0.518, SGNS 0.441)
- introduce / adopt (PPMI-SVD 0.674, SGNS 0.573)
- aquarium / bird (PPMI-SVD 0.521, SGNS 0.503)
- essay / spenser (PPMI-SVD 0.463, SGNS 0.466)
- organizational / enhance (PPMI-SVD 0.502, SGNS 0.409)
- hardened / thin (PPMI-SVD 0.469, SGNS 0.424)
- untreated / coronary (PPMI-SVD 0.743, SGNS 0.448)
- nanny / protagonist (PPMI-SVD 0.555, SGNS 0.45)
- hear / sure (PPMI-SVD 0.651, SGNS 0.417)
- selenium / phosphate (PPMI-SVD 0.59, SGNS 0.435)
- empiricism / rhetoric (PPMI-SVD 0.436, SGNS 0.433)
- cause / prolonged (PPMI-SVD 0.6, SGNS 0.559)
- glycine / cytochrome (PPMI-SVD 0.661, SGNS 0.565)
- monotheistic / tenet (PPMI-SVD 0.693, SGNS 0.493)
- epidemiology / hyperthyroidism (PPMI-SVD 0.544, SGNS 0.504)
- nullification / condemnation (PPMI-SVD 0.474, SGNS 0.457)
- threaded / byte (PPMI-SVD 0.452, SGNS 0.515)
- arid / extremity (PPMI-SVD 0.47, SGNS 0.43)
- hexagonal / octahedron (PPMI-SVD 0.859, SGNS 0.661)
- bats / basal (PPMI-SVD 0.52, SGNS 0.423)
- habitable / horizon (PPMI-SVD 0.511, SGNS 0.427)
- perfection / knowledge (PPMI-SVD 0.521, SGNS 0.497)
- fetal / puberty (PPMI-SVD 0.583, SGNS 0.578)
- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488)
- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5)
- penitent / martyrdom (PPMI-SVD 0.526, SGNS 0.501)
- chop / lettuce (PPMI-SVD 0.558, SGNS 0.417)
- enforced / governmental (PPMI-SVD 0.497, SGNS 0.412)
- mycenaean / inscription (PPMI-SVD 0.575, SGNS 0.452)
- cardinality / measurable (PPMI-SVD 0.847, SGNS 0.574)
- methodology / algorithmic (PPMI-SVD 0.546, SGNS 0.518)
- superposition / arbitrary (PPMI-SVD 0.471, SGNS 0.443)
- feed / nursery (PPMI-SVD 0.444, SGNS 0.451)
- discomfort / heart (PPMI-SVD 0.512, SGNS 0.446)
- jung / ernst (PPMI-SVD 0.599, SGNS 0.415)
- taped / tv (PPMI-SVD 0.44, SGNS 0.449)

### near in both: co-hyponym (8)

- utrecht / bavaria (PPMI-SVD 0.503, SGNS 0.408): co-hyponym
- clement / dominic (PPMI-SVD 0.586, SGNS 0.41): co-hyponym
- federally / state (PPMI-SVD 0.467, SGNS 0.445): co-hyponym
- sentence / pleading (PPMI-SVD 0.531, SGNS 0.455): co-hyponym
- hermitage / guggenheim (PPMI-SVD 0.516, SGNS 0.443): co-hyponym
- netscape / acrobat (PPMI-SVD 0.682, SGNS 0.524): co-hyponym
- herodotus / pliny (PPMI-SVD 0.807, SGNS 0.575): co-hyponym
- pentecostal / lutheranism (PPMI-SVD 0.875, SGNS 0.535): co-hyponym

### near in both: encyclopedic (8)

- sinatra / loren (PPMI-SVD 0.46, SGNS 0.428): encyclopedic
- ecuador / columbian (PPMI-SVD 0.512, SGNS 0.443): encyclopedic
- sperm / mating (PPMI-SVD 0.665, SGNS 0.537): encyclopedic
- enactment / laws (PPMI-SVD 0.628, SGNS 0.539): encyclopedic
- physics / inertial (PPMI-SVD 0.495, SGNS 0.404): encyclopedic
- cheerful / smile (PPMI-SVD 0.457, SGNS 0.424): encyclopedic
- faith / sacrament (PPMI-SVD 0.666, SGNS 0.535): encyclopedic
- parliamentary / convene (PPMI-SVD 0.589, SGNS 0.427): encyclopedic

### near in both: hypernym (3)

- monsoon / storm (PPMI-SVD 0.504, SGNS 0.429): hypernym
- summation / calculating (PPMI-SVD 0.583, SGNS 0.426): hypernym
- quartz / gemstone (PPMI-SVD 0.632, SGNS 0.493): hypernym

### near in both: antonym (1)

- literal / metaphor (PPMI-SVD 0.507, SGNS 0.475): antonym

### near in both: derivation (1)

- buying / buyer (PPMI-SVD 0.617, SGNS 0.484): derivation

### near in both: meronym (1)

- detachment / military (PPMI-SVD 0.496, SGNS 0.425): meronym

### near in both: synonym (1)

- dismal / miserable (PPMI-SVD 0.496, SGNS 0.398): synonym

## random, no relation

| relation | pairs | share |
|---|---|---|
| none | 99 | 99.0% [97.0, 100.0] |
| encyclopedic | 1 | 1.0% [0.0, 3.0] |

### random, no relation: none (99), first 40

- cultured / armistice (PPMI-SVD 0.117, SGNS 0.059)
- overt / excuse (PPMI-SVD 0.304, SGNS 0.343)
- nicotine / darkened (PPMI-SVD 0.176, SGNS 0.07)
- haifa / scarcely (PPMI-SVD 0.233, SGNS 0.269)
- chaplin / luxury (PPMI-SVD 0.021, SGNS 0.203)
- beheading / walking (PPMI-SVD 0.128, SGNS 0.265)
- emu / ariadne (PPMI-SVD 0.081, SGNS 0.023)
- disaster / hostage (PPMI-SVD 0.276, SGNS 0.362)
- reaching / cajun (PPMI-SVD 0.051, SGNS 0.02)
- bad / accordingly (PPMI-SVD 0.29, SGNS 0.205)
- duo / secularism (PPMI-SVD -0.005, SGNS 0.046)
- avian / midrash (PPMI-SVD 0.046, SGNS 0.065)
- sometime / faroese (PPMI-SVD 0.169, SGNS 0.069)
- privilege / engels (PPMI-SVD 0.276, SGNS 0.202)
- mauritius / journalistic (PPMI-SVD 0.034, SGNS 0.106)
- disney / kantian (PPMI-SVD -0.015, SGNS 0.02)
- fully / focus (PPMI-SVD 0.224, SGNS 0.145)
- fatality / crest (PPMI-SVD 0.07, SGNS 0.001)
- pressure / ideology (PPMI-SVD 0.115, SGNS 0.198)
- draco / promptly (PPMI-SVD 0.217, SGNS 0.271)
- extraordinary / cruel (PPMI-SVD 0.362, SGNS 0.328)
- realist / heterogeneous (PPMI-SVD 0.226, SGNS 0.094)
- consolidated / kidnapping (PPMI-SVD 0.117, SGNS 0.184)
- registered / batch (PPMI-SVD 0.152, SGNS 0.143)
- fate / visionary (PPMI-SVD 0.198, SGNS 0.162)
- benin / transformed (PPMI-SVD 0.06, SGNS 0.062)
- fitzgerald / subjectivity (PPMI-SVD 0.04, SGNS 0.134)
- overt / here (PPMI-SVD -0.012, SGNS 0.055)
- combo / marvel (PPMI-SVD 0.025, SGNS 0.21)
- ladder / webster (PPMI-SVD 0.081, SGNS 0.182)
- eritrean / obsession (PPMI-SVD -0.032, SGNS 0.065)
- aroused / burr (PPMI-SVD 0.137, SGNS 0.161)
- derived / fatty (PPMI-SVD 0.326, SGNS 0.166)
- outer / guarantee (PPMI-SVD 0.035, SGNS 0.183)
- proverbs / london (PPMI-SVD -0.039, SGNS 0.054)
- radically / pennsylvania (PPMI-SVD 0.05, SGNS 0.039)
- mirror / smaller (PPMI-SVD 0.149, SGNS 0.091)
- legislation / einstein (PPMI-SVD 0.112, SGNS 0.138)
- binary / pretend (PPMI-SVD -0.056, SGNS 0.084)
- realization / keyboardist (PPMI-SVD 0.07, SGNS 0.053)

### random, no relation: encyclopedic (1)

- soldier / fortress (PPMI-SVD 0.402, SGNS 0.386): encyclopedic

## random, any

| relation | pairs | share |
|---|---|---|
| none | 99 | 99.0% [97.0, 100.0] |
| co-hyponym | 1 | 1.0% [0.0, 3.0] |

### random, any: none (99), first 40

- collective / convenience (PPMI-SVD 0.201, SGNS 0.258)
- roth / bringing (PPMI-SVD 0.11, SGNS 0.144)
- rally / cable (PPMI-SVD -0.001, SGNS 0.188)
- basil / shanghai (PPMI-SVD 0.14, SGNS 0.158)
- absolute / filmmaker (PPMI-SVD 0.054, SGNS 0.021)
- primacy / eight (PPMI-SVD 0.001, SGNS 0.051)
- mayoral / convert (PPMI-SVD -0.076, SGNS -0.096)
- allied / unfavourable (PPMI-SVD 0.193, SGNS 0.205)
- westernmost / reconstruct (PPMI-SVD 0.072, SGNS 0.22)
- thyroid / mag (PPMI-SVD 0.071, SGNS 0.221)
- collagen / ives (PPMI-SVD 0.014, SGNS 0.046)
- planck / thyroid (PPMI-SVD -0.032, SGNS 0.13)
- oriole / each (PPMI-SVD 0.064, SGNS 0.179)
- rehabilitation / visit (PPMI-SVD 0.197, SGNS 0.235)
- staunchly / dos (PPMI-SVD -0.074, SGNS -0.047)
- switch / noted (PPMI-SVD 0.058, SGNS 0.101)
- intangible / harpoon (PPMI-SVD 0.048, SGNS -0.042)
- monomer / strategy (PPMI-SVD -0.097, SGNS 0.094)
- skeleton / statement (PPMI-SVD 0.033, SGNS 0.156)
- swaziland / superintendent (PPMI-SVD 0.103, SGNS 0.048)
- tentative / manichaeism (PPMI-SVD 0.151, SGNS 0.147)
- subsurface / distinctively (PPMI-SVD 0.124, SGNS 0.027)
- colorful / cartoonist (PPMI-SVD 0.114, SGNS 0.215)
- amusing / adult (PPMI-SVD 0.159, SGNS 0.066)
- father / aa (PPMI-SVD -0.006, SGNS -0.022)
- translate / interrupt (PPMI-SVD 0.209, SGNS 0.226)
- scripted / geographical (PPMI-SVD 0.048, SGNS 0.041)
- aegis / android (PPMI-SVD 0.137, SGNS 0.13)
- precaution / misogyny (PPMI-SVD 0.32, SGNS 0.105)
- marrakesh / symbolic (PPMI-SVD 0.011, SGNS 0.135)
- billiards / herbaceous (PPMI-SVD 0.091, SGNS 0.08)
- geology / indivisible (PPMI-SVD -0.039, SGNS 0.161)
- astrobiology / saxe (PPMI-SVD 0.027, SGNS -0.013)
- el / madagascar (PPMI-SVD 0.032, SGNS 0.245)
- passion / aspirin (PPMI-SVD 0.055, SGNS 0.051)
- scale / factorization (PPMI-SVD 0.078, SGNS 0.287)
- himmler / neuron (PPMI-SVD 0.015, SGNS 0.022)
- implicated / annihilated (PPMI-SVD 0.078, SGNS 0.196)
- seeker / fijian (PPMI-SVD 0.05, SGNS 0.056)
- appellation / faulty (PPMI-SVD 0.215, SGNS 0.104)

### random, any: co-hyponym (1)

- hook / huygens (PPMI-SVD 0.102, SGNS 0.077): co-hyponym

## Named against other

| subset | a named relation | only an other relation |
|---|---|---|
| far in both | 0.0% [0.0, 0.0] | 0.0% [0.0, 0.0] |
| near in both | 23.0% [15.0, 32.0] | 0.0% [0.0, 0.0] |
| random, no relation | 1.0% [0.0, 3.0] | 0.0% [0.0, 0.0] |
| random, any | 1.0% [0.0, 3.0] | 0.0% [0.0, 0.0] |
