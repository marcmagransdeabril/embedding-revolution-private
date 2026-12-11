# Q3, test 1: an open rater on far pairs (qwen3.6:35b-a3b (closed list, 3 asks, majority))

800 known pairs (control) and 100 far in both pairs, 100 near in both pairs, 100 random, no relation pairs, 100 random, any pairs, mixed blind. Intervals: 95% bootstrap over the pairs.

## Control

| relation | canonical name | recall | any relation | none |
|---|---|---|---|---|
| inflection | inflection | 83.0% [75.0, 90.0] | 99.0% [97.0, 100.0] | 1.0% [0.0, 3.0] |
| derivation | derivation | 82.0% [74.0, 89.0] | 100.0% [100.0, 100.0] | 0.0% [0.0, 0.0] |
| synonym | synonym | 59.0% [50.0, 69.0] | 83.0% [76.0, 90.0] | 17.0% [10.0, 24.0] |
| antonym | antonym | 93.0% [88.0, 98.0] | 98.0% [95.0, 100.0] | 2.0% [0.0, 5.0] |
| hypernym | hypernym | 6.0% [2.0, 11.0] | 59.0% [50.0, 68.0] | 41.0% [32.0, 50.0] |
| meronym | meronym | 17.0% [10.0, 25.0] | 87.0% [81.0, 93.0] | 13.0% [7.0, 19.0] |
| co-hyponym | co-hyponym | 22.0% [14.0, 30.0] | 42.0% [32.0, 52.0] | 58.0% [48.0, 68.0] |
| encyclopedic | encyclopedic | 83.0% [75.0, 90.0] | 95.0% [90.0, 99.0] | 5.0% [1.0, 10.0] |

None among all known pairs: 17.1% [14.2, 19.6].

| canonical name | relations | precision among known pairs |
|---|---|---|
| inflection | inflection | 97.8% [94.6, 100.0] |
| derivation | derivation | 77.1% [69.2, 84.5] |
| synonym | synonym | 71.4% [61.7, 80.5] |
| antonym | antonym | 92.3% [87.0, 97.1] |
| hypernym | hypernym | 50.0% [23.5, 75.0] |
| meronym | meronym | 66.7% [48.0, 84.2] |
| co-hyponym | co-hyponym | 50.0% [36.9, 62.3] |
| encyclopedic | encyclopedic | 48.8% [41.1, 56.9] |

Confusion (pairs of each drawn relation given each canonical name; a pair can be given several):

| drawn | pairs | inflection | derivation | synonym | antonym | hypernym | meronym | co-hyponym | encyclopedic | other names only | none |
|---|---|---|---|---|---|---|---|---|---|---|---|
| inflection | 100 | 83 | 13 | 0 | 0 | 0 | 1 | 0 | 0 | 2 | 1 |
| derivation | 100 | 8 | 82 | 1 | 2 | 0 | 0 | 0 | 7 | 1 | 0 |
| synonym | 100 | 0 | 7 | 59 | 1 | 2 | 2 | 8 | 7 | 0 | 17 |
| antonym | 100 | 0 | 0 | 1 | 93 | 0 | 0 | 3 | 2 | 0 | 2 |
| hypernym | 100 | 0 | 1 | 21 | 1 | 6 | 5 | 12 | 14 | 0 | 41 |
| meronym | 100 | 0 | 5 | 5 | 2 | 4 | 17 | 8 | 48 | 0 | 13 |
| co-hyponym | 100 | 0 | 0 | 3 | 4 | 1 | 2 | 22 | 9 | 1 | 58 |
| encyclopedic | 100 | 0 | 1 | 1 | 1 | 3 | 0 | 5 | 83 | 1 | 5 |

## Open subsets

| subset | pairs | with a relation | none | relations per pair | held in a dictionary |
|---|---|---|---|---|---|
| far in both | 100 | 8.0% [3.0, 14.0] | 92.0% [86.0, 97.0] | 0.080 | 0.0% [0.0, 0.0] |
| near in both | 100 | 47.0% [37.0, 56.0] | 53.0% [44.0, 63.0] | 0.480 | 0.0% [0.0, 0.0] |
| random, no relation | 100 | 17.0% [10.0, 24.0] | 83.0% [76.0, 90.0] | 0.170 | 0.0% [0.0, 0.0] |
| random, any | 100 | 8.0% [3.0, 14.0] | 92.0% [86.0, 97.0] | 0.080 | 0.0% [0.0, 0.0] |

Difference of the share with a relation (percentage points, 95% interval): far in both minus random, no relation -9.0 [-17.0, +0.0]; near in both minus random, no relation +30.0 [+18.0, +42.0]; near in both minus far in both +39.0 [+29.0, +50.0]; random, no relation minus random, any +9.0 [-1.0, +18.0]; far in both minus random, any +0.0 [-7.0, +8.0].

## far in both

| relation | pairs | share |
|---|---|---|
| none | 92 | 92.0% [86.0, 97.0] |
| encyclopedic | 7 | 7.0% [2.0, 12.0] |
| antonym | 1 | 1.0% [0.0, 3.0] |

### far in both: none (92), first 40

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
- lisbon / whip (PPMI-SVD -0.119, SGNS -0.124)
- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183)
- privately / midpoint (PPMI-SVD -0.096, SGNS -0.139)
- contemporaries / redirect (PPMI-SVD -0.1, SGNS -0.131)
- space / faux (PPMI-SVD -0.121, SGNS -0.108)
- territorial / copycat (PPMI-SVD -0.114, SGNS -0.142)
- soviets / tarot (PPMI-SVD -0.113, SGNS -0.122)
- clue / overseas (PPMI-SVD -0.1, SGNS -0.104)
- code / sweating (PPMI-SVD -0.157, SGNS -0.108)

### far in both: encyclopedic (7)

- nineteenth / farad (PPMI-SVD -0.141, SGNS -0.149): encyclopedic
- latin / gale (PPMI-SVD -0.126, SGNS -0.115): encyclopedic
- edwin / conurbation (PPMI-SVD -0.15, SGNS -0.112): encyclopedic
- bm / drinking (PPMI-SVD -0.122, SGNS -0.131): encyclopedic
- beijing / supposition (PPMI-SVD -0.105, SGNS -0.117): encyclopedic
- b / peleus (PPMI-SVD -0.126, SGNS -0.115): encyclopedic
- incite / linnaeus (PPMI-SVD -0.119, SGNS -0.108): encyclopedic

### far in both: antonym (1)

- nb / retaliation (PPMI-SVD -0.169, SGNS -0.177): antonym

## near in both

| relation | pairs | share |
|---|---|---|
| none | 53 | 53.0% [44.0, 63.0] |
| encyclopedic | 26 | 26.0% [18.0, 35.0] |
| co-hyponym | 11 | 11.0% [5.0, 18.0] |
| antonym | 4 | 4.0% [1.0, 8.0] |
| hypernym | 3 | 3.0% [0.0, 7.0] |
| derivation | 2 | 2.0% [0.0, 5.0] |
| meronym | 1 | 1.0% [0.0, 3.0] |
| synonym | 1 | 1.0% [0.0, 3.0] |

### near in both: none (53), first 40

- certainty / understand (PPMI-SVD 0.464, SGNS 0.41)
- gamut / cyan (PPMI-SVD 0.482, SGNS 0.453)
- reckless / mischievous (PPMI-SVD 0.577, SGNS 0.396)
- sayers / murphy (PPMI-SVD 0.518, SGNS 0.441)
- introduce / adopt (PPMI-SVD 0.674, SGNS 0.573)
- aquarium / bird (PPMI-SVD 0.521, SGNS 0.503)
- organizational / enhance (PPMI-SVD 0.502, SGNS 0.409)
- untreated / coronary (PPMI-SVD 0.743, SGNS 0.448)
- nanny / protagonist (PPMI-SVD 0.555, SGNS 0.45)
- clement / dominic (PPMI-SVD 0.586, SGNS 0.41)
- hear / sure (PPMI-SVD 0.651, SGNS 0.417)
- selenium / phosphate (PPMI-SVD 0.59, SGNS 0.435)
- empiricism / rhetoric (PPMI-SVD 0.436, SGNS 0.433)
- cause / prolonged (PPMI-SVD 0.6, SGNS 0.559)
- federally / state (PPMI-SVD 0.467, SGNS 0.445)
- epidemiology / hyperthyroidism (PPMI-SVD 0.544, SGNS 0.504)
- nullification / condemnation (PPMI-SVD 0.474, SGNS 0.457)
- threaded / byte (PPMI-SVD 0.452, SGNS 0.515)
- arid / extremity (PPMI-SVD 0.47, SGNS 0.43)
- bats / basal (PPMI-SVD 0.52, SGNS 0.423)
- habitable / horizon (PPMI-SVD 0.511, SGNS 0.427)
- perfection / knowledge (PPMI-SVD 0.521, SGNS 0.497)
- fetal / puberty (PPMI-SVD 0.583, SGNS 0.578)
- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5)
- enforced / governmental (PPMI-SVD 0.497, SGNS 0.412)
- cardinality / measurable (PPMI-SVD 0.847, SGNS 0.574)
- sentence / pleading (PPMI-SVD 0.531, SGNS 0.455)
- methodology / algorithmic (PPMI-SVD 0.546, SGNS 0.518)
- superposition / arbitrary (PPMI-SVD 0.471, SGNS 0.443)
- insecticide / viral (PPMI-SVD 0.512, SGNS 0.409)
- implemented / package (PPMI-SVD 0.501, SGNS 0.476)
- phenylalanine / lactic (PPMI-SVD 0.739, SGNS 0.65)
- payload / lm (PPMI-SVD 0.631, SGNS 0.499)
- summation / calculating (PPMI-SVD 0.583, SGNS 0.426)
- fresco / paleolithic (PPMI-SVD 0.448, SGNS 0.464)
- vertical / crest (PPMI-SVD 0.441, SGNS 0.448)
- handball / champion (PPMI-SVD 0.599, SGNS 0.462)
- faith / sacrament (PPMI-SVD 0.666, SGNS 0.535)
- hiding / wounded (PPMI-SVD 0.549, SGNS 0.435)
- retaliation / brutally (PPMI-SVD 0.446, SGNS 0.429)

### near in both: encyclopedic (26)

- utrecht / bavaria (PPMI-SVD 0.503, SGNS 0.408): encyclopedic
- essay / spenser (PPMI-SVD 0.463, SGNS 0.466): encyclopedic
- glycine / cytochrome (PPMI-SVD 0.661, SGNS 0.565): encyclopedic
- monotheistic / tenet (PPMI-SVD 0.693, SGNS 0.493): encyclopedic
- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): encyclopedic
- penitent / martyrdom (PPMI-SVD 0.526, SGNS 0.501): encyclopedic
- chop / lettuce (PPMI-SVD 0.558, SGNS 0.417): encyclopedic
- ecuador / columbian (PPMI-SVD 0.512, SGNS 0.443): encyclopedic
- mycenaean / inscription (PPMI-SVD 0.575, SGNS 0.452): encyclopedic
- detachment / military (PPMI-SVD 0.496, SGNS 0.425): encyclopedic
- feed / nursery (PPMI-SVD 0.444, SGNS 0.451): encyclopedic
- discomfort / heart (PPMI-SVD 0.512, SGNS 0.446): encyclopedic
- jung / ernst (PPMI-SVD 0.599, SGNS 0.415): encyclopedic
- taped / tv (PPMI-SVD 0.44, SGNS 0.449): encyclopedic
- ethnically / sardinian (PPMI-SVD 0.532, SGNS 0.411): encyclopedic
- sperm / mating (PPMI-SVD 0.665, SGNS 0.537): encyclopedic
- cheerful / smile (PPMI-SVD 0.457, SGNS 0.424): encyclopedic
- chorale / goethe (PPMI-SVD 0.46, SGNS 0.428): encyclopedic
- baldwin / empress (PPMI-SVD 0.683, SGNS 0.436): encyclopedic
- buying / buyer (PPMI-SVD 0.617, SGNS 0.484): encyclopedic
- scholarship / biblical (PPMI-SVD 0.55, SGNS 0.504): encyclopedic
- acadian / alberta (PPMI-SVD 0.455, SGNS 0.517): encyclopedic
- walloon / holland (PPMI-SVD 0.459, SGNS 0.487): encyclopedic
- anderson / american (PPMI-SVD 0.513, SGNS 0.505): encyclopedic
- manifesto / stalinism (PPMI-SVD 0.55, SGNS 0.477): encyclopedic
- parliamentary / convene (PPMI-SVD 0.589, SGNS 0.427): encyclopedic

### near in both: co-hyponym (11)

- episcopalian / jehovah (PPMI-SVD 0.526, SGNS 0.406): co-hyponym
- sinatra / loren (PPMI-SVD 0.46, SGNS 0.428): co-hyponym
- hexagonal / octahedron (PPMI-SVD 0.859, SGNS 0.661): co-hyponym
- overly / equally (PPMI-SVD 0.495, SGNS 0.469): co-hyponym
- trail / glen (PPMI-SVD 0.46, SGNS 0.411): co-hyponym
- hermitage / guggenheim (PPMI-SVD 0.516, SGNS 0.443): co-hyponym
- sensory / consciousness (PPMI-SVD 0.655, SGNS 0.644): co-hyponym
- speak / think (PPMI-SVD 0.46, SGNS 0.433): co-hyponym
- herodotus / pliny (PPMI-SVD 0.807, SGNS 0.575): co-hyponym
- pentecostal / lutheranism (PPMI-SVD 0.875, SGNS 0.535): co-hyponym
- sorry / silly (PPMI-SVD 0.48, SGNS 0.454): co-hyponym

### near in both: antonym (4)

- literal / metaphor (PPMI-SVD 0.507, SGNS 0.475): antonym
- hardened / thin (PPMI-SVD 0.469, SGNS 0.424): antonym
- concentric / anisotropic (PPMI-SVD 0.44, SGNS 0.434): antonym
- confident / dismay (PPMI-SVD 0.56, SGNS 0.467): antonym

### near in both: hypernym (3)

- monsoon / storm (PPMI-SVD 0.504, SGNS 0.429): hypernym
- enactment / laws (PPMI-SVD 0.628, SGNS 0.539): hypernym
- quartz / gemstone (PPMI-SVD 0.632, SGNS 0.493): hypernym

### near in both: derivation (2)

- physics / inertial (PPMI-SVD 0.495, SGNS 0.404): derivation
- addiction / obsessive (PPMI-SVD 0.713, SGNS 0.489): derivation

### near in both: meronym (1)

- monsoon / storm (PPMI-SVD 0.504, SGNS 0.429): meronym

### near in both: synonym (1)

- dismal / miserable (PPMI-SVD 0.496, SGNS 0.398): synonym

## random, no relation

| relation | pairs | share |
|---|---|---|
| none | 83 | 83.0% [76.0, 90.0] |
| encyclopedic | 13 | 13.0% [7.0, 19.0] |
| antonym | 1 | 1.0% [0.0, 3.0] |
| derivation | 1 | 1.0% [0.0, 3.0] |
| meronym | 1 | 1.0% [0.0, 3.0] |
| synonym | 1 | 1.0% [0.0, 3.0] |

### random, no relation: none (83), first 40

- cultured / armistice (PPMI-SVD 0.117, SGNS 0.059)
- overt / excuse (PPMI-SVD 0.304, SGNS 0.343)
- nicotine / darkened (PPMI-SVD 0.176, SGNS 0.07)
- haifa / scarcely (PPMI-SVD 0.233, SGNS 0.269)
- chaplin / luxury (PPMI-SVD 0.021, SGNS 0.203)
- emu / ariadne (PPMI-SVD 0.081, SGNS 0.023)
- disaster / hostage (PPMI-SVD 0.276, SGNS 0.362)
- reaching / cajun (PPMI-SVD 0.051, SGNS 0.02)
- bad / accordingly (PPMI-SVD 0.29, SGNS 0.205)
- duo / secularism (PPMI-SVD -0.005, SGNS 0.046)
- avian / midrash (PPMI-SVD 0.046, SGNS 0.065)
- sometime / faroese (PPMI-SVD 0.169, SGNS 0.069)
- privilege / engels (PPMI-SVD 0.276, SGNS 0.202)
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
- fitzgerald / subjectivity (PPMI-SVD 0.04, SGNS 0.134)
- overt / here (PPMI-SVD -0.012, SGNS 0.055)
- combo / marvel (PPMI-SVD 0.025, SGNS 0.21)
- ladder / webster (PPMI-SVD 0.081, SGNS 0.182)
- eritrean / obsession (PPMI-SVD -0.032, SGNS 0.065)
- aroused / burr (PPMI-SVD 0.137, SGNS 0.161)
- derived / fatty (PPMI-SVD 0.326, SGNS 0.166)
- outer / guarantee (PPMI-SVD 0.035, SGNS 0.183)
- proverbs / london (PPMI-SVD -0.039, SGNS 0.054)
- mirror / smaller (PPMI-SVD 0.149, SGNS 0.091)
- binary / pretend (PPMI-SVD -0.056, SGNS 0.084)
- realization / keyboardist (PPMI-SVD 0.07, SGNS 0.053)
- buffer / montezuma (PPMI-SVD 0.029, SGNS 0.022)
- resist / ultimate (PPMI-SVD 0.308, SGNS 0.227)
- world / varying (PPMI-SVD 0.035, SGNS 0.045)
- dynamics / vietnam (PPMI-SVD -0.028, SGNS 0.074)
- plaque / sidewalk (PPMI-SVD 0.188, SGNS 0.217)

### random, no relation: encyclopedic (13)

- beheading / walking (PPMI-SVD 0.128, SGNS 0.265): encyclopedic
- mauritius / journalistic (PPMI-SVD 0.034, SGNS 0.106): encyclopedic
- benin / transformed (PPMI-SVD 0.06, SGNS 0.062): encyclopedic
- radically / pennsylvania (PPMI-SVD 0.05, SGNS 0.039): encyclopedic
- legislation / einstein (PPMI-SVD 0.112, SGNS 0.138): encyclopedic
- riding / listed (PPMI-SVD 0.1, SGNS 0.125): encyclopedic
- med / lutheran (PPMI-SVD 0.018, SGNS 0.092): encyclopedic
- english / caretaker (PPMI-SVD 0.012, SGNS 0.023): encyclopedic
- soldier / fortress (PPMI-SVD 0.402, SGNS 0.386): encyclopedic
- gps / manchu (PPMI-SVD -0.069, SGNS -0.104): encyclopedic
- kg / berne (PPMI-SVD 0.046, SGNS 0.055): encyclopedic
- dome / bs (PPMI-SVD 0.06, SGNS -0.06): encyclopedic
- tate / sadness (PPMI-SVD 0.001, SGNS -0.033): encyclopedic

### random, no relation: antonym (1)

- fast / simultaneous (PPMI-SVD 0.41, SGNS 0.323): antonym

### random, no relation: derivation (1)

- successive / derived (PPMI-SVD 0.044, SGNS 0.137): derivation

### random, no relation: meronym (1)

- lady / veil (PPMI-SVD 0.251, SGNS 0.27): meronym

### random, no relation: synonym (1)

- supporting / excellent (PPMI-SVD 0.179, SGNS 0.226): synonym

## random, any

| relation | pairs | share |
|---|---|---|
| none | 92 | 92.0% [86.0, 97.0] |
| encyclopedic | 5 | 5.0% [1.0, 10.0] |
| antonym | 2 | 2.0% [0.0, 5.0] |
| derivation | 1 | 1.0% [0.0, 3.0] |

### random, any: none (92), first 40

- collective / convenience (PPMI-SVD 0.201, SGNS 0.258)
- roth / bringing (PPMI-SVD 0.11, SGNS 0.144)
- rally / cable (PPMI-SVD -0.001, SGNS 0.188)
- basil / shanghai (PPMI-SVD 0.14, SGNS 0.158)
- absolute / filmmaker (PPMI-SVD 0.054, SGNS 0.021)
- primacy / eight (PPMI-SVD 0.001, SGNS 0.051)
- mayoral / convert (PPMI-SVD -0.076, SGNS -0.096)
- westernmost / reconstruct (PPMI-SVD 0.072, SGNS 0.22)
- thyroid / mag (PPMI-SVD 0.071, SGNS 0.221)
- collagen / ives (PPMI-SVD 0.014, SGNS 0.046)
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
- passion / aspirin (PPMI-SVD 0.055, SGNS 0.051)
- scale / factorization (PPMI-SVD 0.078, SGNS 0.287)
- himmler / neuron (PPMI-SVD 0.015, SGNS 0.022)
- hook / huygens (PPMI-SVD 0.102, SGNS 0.077)
- seeker / fijian (PPMI-SVD 0.05, SGNS 0.056)
- appellation / faulty (PPMI-SVD 0.215, SGNS 0.104)
- stylistic / benchmark (PPMI-SVD 0.286, SGNS 0.255)
- toll / predominant (PPMI-SVD -0.008, SGNS 0.101)
- arcade / reputation (PPMI-SVD -0.024, SGNS 0.068)

### random, any: encyclopedic (5)

- planck / thyroid (PPMI-SVD -0.032, SGNS 0.13): encyclopedic
- el / madagascar (PPMI-SVD 0.032, SGNS 0.245): encyclopedic
- lebanon / royalty (PPMI-SVD -0.08, SGNS 0.141): encyclopedic
- bauhaus / leary (PPMI-SVD 0.188, SGNS 0.11): encyclopedic
- comedian / lev (PPMI-SVD 0.187, SGNS 0.391): encyclopedic

### random, any: antonym (2)

- allied / unfavourable (PPMI-SVD 0.193, SGNS 0.205): antonym
- implicated / annihilated (PPMI-SVD 0.078, SGNS 0.196): antonym

### random, any: derivation (1)

- transsexual / ism (PPMI-SVD 0.168, SGNS 0.09): derivation

## Named against other

| subset | a named relation | only an other relation |
|---|---|---|
| far in both | 8.0% [3.0, 14.0] | 0.0% [0.0, 0.0] |
| near in both | 47.0% [37.0, 56.0] | 0.0% [0.0, 0.0] |
| random, no relation | 17.0% [10.0, 24.0] | 0.0% [0.0, 0.0] |
| random, any | 8.0% [3.0, 14.0] | 0.0% [0.0, 0.0] |
