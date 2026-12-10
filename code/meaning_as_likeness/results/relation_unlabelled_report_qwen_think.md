# Q3, test 1: an open rater on far pairs (qwen3.6:35b-a3b (think))

1148 known pairs (control) and 143 far in both pairs, 143 near in both pairs, 143 random, no relation pairs, 143 random, any pairs, mixed blind. Intervals: 95% bootstrap over the pairs.

## Control

| relation | canonical name | recall | any relation | none |
|---|---|---|---|---|
| inflection | morphological_relation | 42.0% [34.3, 49.0] | 100.0% [100.0, 100.0] | 0.0% [0.0, 0.0] |
| derivation | morphological_relation | 54.9% [47.2, 62.5] | 99.3% [97.9, 100.0] | 0.7% [0.0, 2.1] |
| synonym | semantic_similarity | 63.6% [55.9, 71.3] | 98.6% [96.5, 100.0] | 1.4% [0.0, 3.5] |
| antonym | semantic_opposition | 91.7% [86.8, 95.8] | 99.3% [97.9, 100.0] | 0.7% [0.0, 2.1] |
| hypernym | hyponymy | 23.1% [16.1, 29.4] | 88.1% [82.5, 93.7] | 11.9% [6.3, 17.5] |
| meronym | meronymy | 2.1% [0.0, 4.9] | 94.4% [90.2, 97.9] | 5.6% [2.1, 9.8] |
| co-hyponym | hyponymy | 5.6% [2.1, 9.7] | 76.4% [69.4, 83.3] | 23.6% [16.7, 30.6] |
| encyclopedic | encyclopedic_fact | 0.0% [0.0, 0.0] | 96.5% [93.1, 99.3] | 3.5% [0.7, 6.9] |

None among all known pairs: 5.9% [4.5, 7.2].

| canonical name | relations | precision among known pairs |
|---|---|---|
| morphological_relation | derivation, inflection | 93.4% [89.0, 96.9] |
| semantic_similarity | synonym | 60.4% [52.9, 67.8] |
| semantic_opposition | antonym | 88.9% [83.8, 93.8] |
| hyponymy | co-hyponym, hypernym | 68.8% [58.0, 79.4] |
| meronymy | meronym | 100.0% [100.0, 100.0] |
| encyclopedic_fact | encyclopedic | n/a |

Relations merged into one canonical name (their recall and precision are not separate): morphological_relation: derivation, inflection; hyponymy: co-hyponym, hypernym.

Confusion (pairs of each drawn relation given each canonical name; a pair can be given several):

| drawn | pairs | morphological_relation | semantic_similarity | semantic_opposition | hyponymy | meronymy | encyclopedic_fact | other names only | none |
|---|---|---|---|---|---|---|---|---|---|
| inflection | 143 | 60 | 2 | 0 | 0 | 0 | 0 | 81 | 0 |
| derivation | 144 | 79 | 3 | 3 | 0 | 0 | 0 | 60 | 1 |
| synonym | 143 | 3 | 91 | 3 | 10 | 0 | 0 | 45 | 2 |
| antonym | 144 | 4 | 7 | 132 | 1 | 0 | 0 | 8 | 1 |
| hypernym | 143 | 1 | 41 | 1 | 33 | 0 | 0 | 60 | 17 |
| meronym | 143 | 3 | 5 | 2 | 9 | 3 | 0 | 115 | 8 |
| co-hyponym | 144 | 0 | 13 | 8 | 8 | 0 | 0 | 81 | 34 |
| encyclopedic | 144 | 1 | 2 | 4 | 16 | 0 | 0 | 116 | 5 |

## Open subsets

| subset | pairs | with a relation | none | relations per pair | held in a dictionary |
|---|---|---|---|---|---|
| far in both | 143 | 24.5% [17.5, 32.2] | 75.5% [67.8, 82.5] | 0.594 | 0.0% [0.0, 0.0] |
| near in both | 143 | 88.8% [83.9, 93.7] | 11.2% [6.3, 16.1] | 2.315 | 0.0% [0.0, 0.0] |
| random, no relation | 143 | 37.1% [29.4, 44.8] | 62.9% [55.2, 70.6] | 0.895 | 0.0% [0.0, 0.0] |
| random, any | 143 | 36.4% [28.0, 44.1] | 63.6% [55.9, 72.0] | 0.860 | 0.0% [0.0, 0.0] |

Difference of the share with a relation (percentage points, 95% interval): far in both minus random, no relation -12.6 [-23.1, -2.1]; near in both minus random, no relation +51.7 [+42.0, +60.8]; near in both minus far in both +64.3 [+55.2, +72.7]; random, no relation minus random, any +0.7 [-10.5, +11.9]; far in both minus random, any -11.9 [-22.4, -0.7].

## far in both

| relation | pairs | share |
|---|---|---|
| none | 108 | 75.5% [67.8, 82.5] |
| associative_relation | 7 | 4.9% [1.4, 9.1] |
| abbreviation_relation | 3 | 2.1% [0.0, 4.9] |
| comparative_relation | 3 | 2.1% [0.0, 4.9] |
| no_relation | 3 | 2.1% [0.0, 4.9] |
| classification_relation | 2 | 1.4% [0.0, 3.5] |
| contextual_domain | 2 | 1.4% [0.0, 3.5] |
| etymological_derivation | 2 | 1.4% [0.0, 3.5] |
| grammatical_category | 2 | 1.4% [0.0, 3.5] |
| morphological_derivation | 2 | 1.4% [0.0, 3.5] |
| morphological_parallel | 2 | 1.4% [0.0, 3.5] |
| naming_origin | 2 | 1.4% [0.0, 3.5] |
| orthographic_similarity | 2 | 1.4% [0.0, 3.5] |
| property_relation | 2 | 1.4% [0.0, 3.5] |
| semantic_opposition | 2 | 1.4% [0.0, 3.5] |
| terminology_type | 2 | 1.4% [0.0, 3.5] |
| biological_attribute | 1 | 0.7% [0.0, 2.1] |
| biological_process | 1 | 0.7% [0.0, 2.1] |
| biological_property | 1 | 0.7% [0.0, 2.1] |
| causal_relation | 1 | 0.7% [0.0, 2.1] |
| characteristic_relation | 1 | 0.7% [0.0, 2.1] |
| collocation_relation | 1 | 0.7% [0.0, 2.1] |
| component | 1 | 0.7% [0.0, 2.1] |
| contextual_relation | 1 | 0.7% [0.0, 2.1] |
| economic_relation | 1 | 0.7% [0.0, 2.1] |
| educational_stage | 1 | 0.7% [0.0, 2.1] |
| emotional_indicator | 1 | 0.7% [0.0, 2.1] |
| etymological_similarity | 1 | 0.7% [0.0, 2.1] |
| genetic_property | 1 | 0.7% [0.0, 2.1] |
| geographic_entity | 1 | 0.7% [0.0, 2.1] |
| instructional_relation | 1 | 0.7% [0.0, 2.1] |
| instrumental_relation | 1 | 0.7% [0.0, 2.1] |
| lexical_equivalence | 1 | 0.7% [0.0, 2.1] |
| linguistic_device | 1 | 0.7% [0.0, 2.1] |
| linguistic_property | 1 | 0.7% [0.0, 2.1] |
| literary_concept | 1 | 0.7% [0.0, 2.1] |
| mathematical_process | 1 | 0.7% [0.0, 2.1] |
| morphological_component | 1 | 0.7% [0.0, 2.1] |
| morphological_element | 1 | 0.7% [0.0, 2.1] |
| morphological_relation | 1 | 0.7% [0.0, 2.1] |
| morphological_suffix | 1 | 0.7% [0.0, 2.1] |
| naming_convention | 1 | 0.7% [0.0, 2.8] |
| narrative_role | 1 | 0.7% [0.0, 2.1] |
| pairing_relation | 1 | 0.7% [0.0, 2.1] |
| partial_word | 1 | 0.7% [0.0, 2.1] |
| person_work | 1 | 0.7% [0.0, 2.1] |
| physiological_response | 1 | 0.7% [0.0, 2.1] |
| pragmatic_equivalent | 1 | 0.7% [0.0, 2.1] |
| process_relation | 1 | 0.7% [0.0, 2.1] |
| programming_language | 1 | 0.7% [0.0, 2.1] |
| psychological_concept | 1 | 0.7% [0.0, 2.1] |
| religious_figure | 1 | 0.7% [0.0, 2.1] |
| role-relation | 1 | 0.7% [0.0, 2.1] |
| semantic_function | 1 | 0.7% [0.0, 2.1] |
| semantic_relatedness | 1 | 0.7% [0.0, 2.1] |
| semantic_unrelated | 1 | 0.7% [0.0, 2.1] |
| social_concept | 1 | 0.7% [0.0, 2.1] |
| temporal_relation | 1 | 0.7% [0.0, 2.1] |
| textual_reference | 1 | 0.7% [0.0, 2.1] |
| thematic_relation | 1 | 0.7% [0.0, 2.1] |
| theoretical_concept | 1 | 0.7% [0.0, 2.1] |
| topic_relation | 1 | 0.7% [0.0, 2.1] |
| usage_context | 1 | 0.7% [0.0, 2.1] |

### far in both: none (108), first 40

- branch / quotation (PPMI-SVD -0.156, SGNS -0.129)
- disjunction / subterranean (PPMI-SVD -0.133, SGNS -0.135)
- inflationary / tortured (PPMI-SVD -0.113, SGNS -0.157)
- opera / conditional (PPMI-SVD -0.101, SGNS -0.148)
- australasia / kubrick (PPMI-SVD -0.151, SGNS -0.202)
- offshoot / spacecraft (PPMI-SVD -0.159, SGNS -0.116)
- gregory / allowable (PPMI-SVD -0.12, SGNS -0.155)
- skunk / successive (PPMI-SVD -0.163, SGNS -0.14)
- noel / cords (PPMI-SVD -0.122, SGNS -0.11)
- hostility / laboratory (PPMI-SVD -0.139, SGNS -0.136)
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
- deaf / elasticity (PPMI-SVD -0.119, SGNS -0.113)
- yes / yorktown (PPMI-SVD -0.119, SGNS -0.148)
- nineteenth / farad (PPMI-SVD -0.141, SGNS -0.149)
- lisbon / whip (PPMI-SVD -0.119, SGNS -0.124)
- privately / midpoint (PPMI-SVD -0.096, SGNS -0.139)
- contemporaries / redirect (PPMI-SVD -0.1, SGNS -0.131)
- space / faux (PPMI-SVD -0.121, SGNS -0.108)
- nb / retaliation (PPMI-SVD -0.169, SGNS -0.177)
- soviets / tarot (PPMI-SVD -0.113, SGNS -0.122)
- clue / overseas (PPMI-SVD -0.1, SGNS -0.104)
- edwin / conurbation (PPMI-SVD -0.15, SGNS -0.112)
- shaved / harmonic (PPMI-SVD -0.111, SGNS -0.133)
- luxemburg / visual (PPMI-SVD -0.104, SGNS -0.105)
- bm / drinking (PPMI-SVD -0.122, SGNS -0.131)
- cytochrome / sweeping (PPMI-SVD -0.137, SGNS -0.196)
- marcel / supplant (PPMI-SVD -0.097, SGNS -0.128)
- teacher / clade (PPMI-SVD -0.098, SGNS -0.126)
- trainee / novelette (PPMI-SVD -0.141, SGNS -0.135)
- trent / rupee (PPMI-SVD -0.12, SGNS -0.124)
- btu / eyes (PPMI-SVD -0.192, SGNS -0.12)

### far in both: associative_relation (7)

- zimmer / display (PPMI-SVD -0.123, SGNS -0.151): related_to
- code / sweating (PPMI-SVD -0.157, SGNS -0.108): contextual_association
- cryptographic / aurora (PPMI-SVD -0.098, SGNS -0.112): related_to
- server / allegorical (PPMI-SVD -0.097, SGNS -0.142): contextual_association
- tracker / feminine (PPMI-SVD -0.112, SGNS -0.138): gender_association
- class / drilled (PPMI-SVD -0.11, SGNS -0.118): contextual_association
- cheating / ministry (PPMI-SVD -0.11, SGNS -0.125): contextual_association

### far in both: abbreviation_relation (3)

- er / centering (PPMI-SVD -0.104, SGNS -0.144): abbreviation_for
- peerage / ut (PPMI-SVD -0.105, SGNS -0.104): abbreviation
- cf / timetable (PPMI-SVD -0.096, SGNS -0.107): citation_abbreviation

### far in both: comparative_relation (3)

- terminology / burned (PPMI-SVD -0.102, SGNS -0.12): domain_mismatch
- comp / richness (PPMI-SVD -0.167, SGNS -0.122): ecological trade-off
- boxers / semitic (PPMI-SVD -0.142, SGNS -0.137): domain_mismatch

### far in both: no_relation (3)

- briefly / guideline (PPMI-SVD -0.149, SGNS -0.144): no-relation
- semen / residential (PPMI-SVD -0.109, SGNS -0.112): no semantic relation
- methamphetamine / hugo (PPMI-SVD -0.11, SGNS -0.135): no-direct-relation, unrelated-entities

### far in both: classification_relation (2)

- sire / yugoslavian (PPMI-SVD -0.106, SGNS -0.174): different-categories
- boxers / semitic (PPMI-SVD -0.142, SGNS -0.137): categorical_difference

### far in both: contextual_domain (2)

- peerage / ut (PPMI-SVD -0.105, SGNS -0.104): institutional_context
- colombia / stunned (PPMI-SVD -0.136, SGNS -0.152): different_domains

### far in both: etymological_derivation (2)

- encroachment / fr (PPMI-SVD -0.102, SGNS -0.106): language_origin
- latin / gale (PPMI-SVD -0.126, SGNS -0.115): loanword source

### far in both: grammatical_category (2)

- round / gifted (PPMI-SVD -0.115, SGNS -0.119): adjective-class
- hedge / expressed (PPMI-SVD -0.101, SGNS -0.127): expression_type

### far in both: morphological_derivation (2)

- latin / gale (PPMI-SVD -0.126, SGNS -0.115): linguistic derivation
- sparring / queens (PPMI-SVD -0.103, SGNS -0.124): verb_form_noun

### far in both: morphological_parallel (2)

- related / ade (PPMI-SVD -0.097, SGNS -0.141): suffix_match
- searching / segregation (PPMI-SVD -0.15, SGNS -0.112): morphological_parallel

### far in both: naming_origin (2)

- encroachment / fr (PPMI-SVD -0.102, SGNS -0.106): etymology
- latin / gale (PPMI-SVD -0.126, SGNS -0.115): etymological origin

### far in both: orthographic_similarity (2)

- peasantry / ny (PPMI-SVD -0.112, SGNS -0.137): orthographic_similarity
- searching / segregation (PPMI-SVD -0.15, SGNS -0.112): orthographic_similarity

### far in both: property_relation (2)

- comp / richness (PPMI-SVD -0.167, SGNS -0.122): attribute
- tracker / feminine (PPMI-SVD -0.112, SGNS -0.138): attribute

### far in both: semantic_opposition (2)

- territorial / copycat (PPMI-SVD -0.114, SGNS -0.142): contrast
- sparring / queens (PPMI-SVD -0.103, SGNS -0.124): combat_vs_authority

### far in both: terminology_type (2)

- cryptographic / aurora (PPMI-SVD -0.098, SGNS -0.112): domain_term
- joint / promiscuous (PPMI-SVD -0.101, SGNS -0.136): biological term

### far in both: biological_attribute (1)

- round / gifted (PPMI-SVD -0.115, SGNS -0.119): descriptive-attribute

### far in both: biological_process (1)

- joint / promiscuous (PPMI-SVD -0.101, SGNS -0.136): mating system, reproductive behavior

### far in both: biological_property (1)

- second / albinism (PPMI-SVD -0.148, SGNS -0.144): genetic_condition

### far in both: causal_relation (1)

- comp / richness (PPMI-SVD -0.167, SGNS -0.122): competition-diversity relationship

### far in both: characteristic_relation (1)

- territorial / copycat (PPMI-SVD -0.114, SGNS -0.142): behavioral_trait

### far in both: collocation_relation (1)

- daring / senate (PPMI-SVD -0.108, SGNS -0.145): adjective_noun_pair

### far in both: component (1)

- workshop / gib (PPMI-SVD -0.11, SGNS -0.106): machinery_component

### far in both: contextual_relation (1)

- robotics / spots (PPMI-SVD -0.163, SGNS -0.122): contextual

### far in both: economic_relation (1)

- workshop / gib (PPMI-SVD -0.11, SGNS -0.106): industrial_relation

### far in both: educational_stage (1)

- class / drilled (PPMI-SVD -0.11, SGNS -0.118): training_context

### far in both: emotional_indicator (1)

- code / sweating (PPMI-SVD -0.157, SGNS -0.108): effort_indicator

### far in both: etymological_similarity (1)

- related / ade (PPMI-SVD -0.097, SGNS -0.141): etymological_link

### far in both: genetic_property (1)

- second / albinism (PPMI-SVD -0.148, SGNS -0.144): recessive_inheritance

### far in both: geographic_entity (1)

- sire / yugoslavian (PPMI-SVD -0.106, SGNS -0.174): title-demonym

### far in both: instructional_relation (1)

- er / centering (PPMI-SVD -0.104, SGNS -0.144): formatting_command

### far in both: instrumental_relation (1)

- workshop / gib (PPMI-SVD -0.11, SGNS -0.106): workspace_tool

### far in both: lexical_equivalence (1)

- literacy / flaming (PPMI-SVD -0.105, SGNS -0.161): homophone_potential

### far in both: linguistic_device (1)

- literacy / flaming (PPMI-SVD -0.105, SGNS -0.161): wordplay

### far in both: linguistic_property (1)

- literacy / flaming (PPMI-SVD -0.105, SGNS -0.161): semantic_ambiguity

### far in both: literary_concept (1)

- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183): historical_criticism

### far in both: mathematical_process (1)

- frequent / quantized (PPMI-SVD -0.105, SGNS -0.113): discretization-related

### far in both: morphological_component (1)

- related / ade (PPMI-SVD -0.097, SGNS -0.141): morphological_component

### far in both: morphological_element (1)

- related / ade (PPMI-SVD -0.097, SGNS -0.141): linguistic_element

### far in both: morphological_relation (1)

- peasantry / ny (PPMI-SVD -0.112, SGNS -0.137): suffix_relation

### far in both: morphological_suffix (1)

- peasantry / ny (PPMI-SVD -0.112, SGNS -0.137): word_ending

### far in both: naming_convention (1)

- cryptographic / aurora (PPMI-SVD -0.098, SGNS -0.112): algorithm_name

### far in both: narrative_role (1)

- server / allegorical (PPMI-SVD -0.097, SGNS -0.142): symbolic_role

### far in both: pairing_relation (1)

- comp / richness (PPMI-SVD -0.167, SGNS -0.122): concept pair

### far in both: partial_word (1)

- related / ade (PPMI-SVD -0.097, SGNS -0.141): partial_word

### far in both: person_work (1)

- zimmer / display (PPMI-SVD -0.123, SGNS -0.151): person_work

### far in both: physiological_response (1)

- code / sweating (PPMI-SVD -0.157, SGNS -0.108): stress_response

### far in both: pragmatic_equivalent (1)

- hedge / expressed (PPMI-SVD -0.101, SGNS -0.127): semantic_hedging

### far in both: process_relation (1)

- frequent / quantized (PPMI-SVD -0.105, SGNS -0.113): data-processing-step

### far in both: programming_language (1)

- er / centering (PPMI-SVD -0.104, SGNS -0.144): markup_language

### far in both: psychological_concept (1)

- territorial / copycat (PPMI-SVD -0.114, SGNS -0.142): psychological_concept

### far in both: religious_figure (1)

- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183): religious_figure

### far in both: role-relation (1)

- sparring / queens (PPMI-SVD -0.103, SGNS -0.124): activity_vs_role

### far in both: semantic_function (1)

- hedge / expressed (PPMI-SVD -0.101, SGNS -0.127): linguistic_function

### far in both: semantic_relatedness (1)

- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183): semantic_weakly_related

### far in both: semantic_unrelated (1)

- round / gifted (PPMI-SVD -0.115, SGNS -0.119): semantic-unrelated

### far in both: social_concept (1)

- tracker / feminine (PPMI-SVD -0.112, SGNS -0.138): stereotype

### far in both: temporal_relation (1)

- cf / timetable (PPMI-SVD -0.096, SGNS -0.107): schedule_reference

### far in both: textual_reference (1)

- daring / senate (PPMI-SVD -0.108, SGNS -0.145): historical_reference

### far in both: thematic_relation (1)

- cheating / ministry (PPMI-SVD -0.11, SGNS -0.125): thematic_link

### far in both: theoretical_concept (1)

- joint / promiscuous (PPMI-SVD -0.101, SGNS -0.136): scientific concept

### far in both: topic_relation (1)

- discredited / krishna (PPMI-SVD -0.152, SGNS -0.183): controversial_subject

### far in both: usage_context (1)

- robotics / spots (PPMI-SVD -0.163, SGNS -0.122): application

## near in both

| relation | pairs | share |
|---|---|---|
| associative_relation | 20 | 14.0% [8.4, 19.6] |
| none | 16 | 11.2% [6.3, 16.1] |
| contextual_domain | 11 | 7.7% [3.5, 11.9] |
| semantic_opposition | 10 | 7.0% [3.5, 11.2] |
| semantic_similarity | 9 | 6.3% [2.8, 10.5] |
| causal_relation | 8 | 5.6% [2.1, 9.8] |
| collocation_relation | 7 | 4.9% [1.4, 8.4] |
| theoretical_concept | 7 | 4.9% [2.1, 8.4] |
| contextual_relation | 5 | 3.5% [0.7, 7.0] |
| disciplinary_domain | 5 | 3.5% [0.7, 7.0] |
| historical_figure | 5 | 3.5% [0.7, 7.0] |
| modifier_relation | 5 | 3.5% [0.7, 7.0] |
| related_concept | 5 | 3.5% [0.7, 7.0] |
| class_membership | 4 | 2.8% [0.7, 5.6] |
| geopolitical_entity | 4 | 2.8% [0.7, 5.6] |
| hyponymy | 4 | 2.8% [0.7, 5.6] |
| physical_property | 4 | 2.8% [0.7, 5.6] |
| semantic_field | 4 | 2.8% [0.7, 5.6] |
| temporal_relation | 4 | 2.8% [0.7, 5.6] |
| biological_attribute | 3 | 2.1% [0.0, 4.9] |
| biological_process | 3 | 2.1% [0.0, 4.9] |
| descriptive_relation | 3 | 2.1% [0.0, 4.9] |
| event_type | 3 | 2.1% [0.0, 4.9] |
| organizational_entity | 3 | 2.1% [0.0, 4.9] |
| process_relation | 3 | 2.1% [0.0, 4.2] |
| textual_reference | 3 | 2.1% [0.0, 4.9] |
| thematic_relation | 3 | 2.1% [0.0, 4.9] |
| theoretical_framework | 3 | 2.1% [0.0, 4.2] |
| affiliation_relation | 2 | 1.4% [0.0, 3.5] |
| anatomical_feature | 2 | 1.4% [0.0, 3.5] |
| chemical_entity | 2 | 1.4% [0.0, 3.5] |
| classification_relation | 2 | 1.4% [0.0, 3.5] |
| collection_relation | 2 | 1.4% [0.0, 3.5] |
| comparative_relation | 2 | 1.4% [0.0, 3.5] |
| component_relation | 2 | 1.4% [0.0, 3.5] |
| conceptual_category | 2 | 1.4% [0.0, 3.5] |
| creative_product | 2 | 1.4% [0.0, 3.5] |
| cultural_association | 2 | 1.4% [0.0, 3.5] |
| expression_of | 2 | 1.4% [0.0, 3.5] |
| geographic_entity | 2 | 1.4% [0.0, 3.5] |
| grammatical_relation | 2 | 1.4% [0.0, 3.5] |
| historical_association | 2 | 1.4% [0.0, 3.5] |
| historical_context | 2 | 1.4% [0.0, 3.5] |
| legal_status | 2 | 1.4% [0.0, 3.5] |
| lexical_equivalence | 2 | 1.4% [0.0, 3.5] |
| location_relation | 2 | 1.4% [0.0, 3.5] |
| methodological_relation | 2 | 1.4% [0.0, 3.5] |
| morphological_derivation | 2 | 1.4% [0.0, 3.5] |
| naming_convention | 2 | 1.4% [0.0, 3.5] |
| naming_origin | 2 | 1.4% [0.0, 3.5] |
| noun_verb_pair | 2 | 1.4% [0.0, 3.5] |
| pairing_relation | 2 | 1.4% [0.0, 3.5] |
| process_result | 2 | 1.4% [0.0, 3.5] |
| proper_nouns | 2 | 1.4% [0.0, 3.5] |
| property_relation | 2 | 1.4% [0.0, 3.5] |
| religious_concept | 2 | 1.4% [0.0, 3.5] |
| religious_figure | 2 | 1.4% [0.0, 3.5] |
| religious_role | 2 | 1.4% [0.0, 3.5] |
| result-relation | 2 | 1.4% [0.0, 3.5] |
| semantic_relatedness | 2 | 1.4% [0.0, 3.5] |
| spatial_relation | 2 | 1.4% [0.0, 3.5] |
| state-relation | 2 | 1.4% [0.0, 3.5] |
| target_relation | 2 | 1.4% [0.0, 3.5] |
| technological_entity | 2 | 1.4% [0.0, 3.5] |
| temporal_stage | 2 | 1.4% [0.0, 3.5] |
| terminology_type | 2 | 1.4% [0.0, 3.5] |
| verb-object_relation | 2 | 1.4% [0.0, 3.5] |
| agent-action_relation | 1 | 0.7% [0.0, 2.1] |
| behavioral_trait | 1 | 0.7% [0.0, 2.1] |
| chemical_classification | 1 | 0.7% [0.0, 2.1] |
| chemical_pairing | 1 | 0.7% [0.0, 2.1] |
| chemical_property | 1 | 0.7% [0.0, 2.1] |
| chemical_relation | 1 | 0.7% [0.0, 2.1] |
| cognitive_relation | 1 | 0.7% [0.0, 2.1] |
| component | 1 | 0.7% [0.0, 2.1] |
| confusable_terms | 1 | 0.7% [0.0, 2.1] |
| connection_relation | 1 | 0.7% [0.0, 2.1] |
| creative_association | 1 | 0.7% [0.0, 2.1] |
| creative_product_relation | 1 | 0.7% [0.0, 2.1] |
| developmental_process | 1 | 0.7% [0.0, 2.1] |
| disciplinary_application | 1 | 0.7% [0.0, 2.1] |
| disciplinary_pairing | 1 | 0.7% [0.0, 2.8] |
| ecological_relation | 1 | 0.7% [0.0, 2.1] |
| educational_stage | 1 | 0.7% [0.0, 2.1] |
| etymological_derivation | 1 | 0.7% [0.0, 2.1] |
| etymological_similarity | 1 | 0.7% [0.0, 2.1] |
| event_pairing | 1 | 0.7% [0.0, 2.1] |
| food_component | 1 | 0.7% [0.0, 2.1] |
| geographic_association | 1 | 0.7% [0.0, 2.1] |
| geographic_hierarchy | 1 | 0.7% [0.0, 2.1] |
| geographical_region | 1 | 0.7% [0.0, 2.1] |
| geopolitical_association | 1 | 0.7% [0.0, 2.1] |
| grammatical_case | 1 | 0.7% [0.0, 2.1] |
| grammatical_category | 1 | 0.7% [0.0, 2.8] |
| grammatical_gender | 1 | 0.7% [0.0, 2.1] |
| honor_relation | 1 | 0.7% [0.0, 2.1] |
| indicator_relation | 1 | 0.7% [0.0, 2.1] |
| legal_process | 1 | 0.7% [0.0, 2.1] |
| linguistic_classification | 1 | 0.7% [0.0, 2.1] |
| linguistic_relation | 1 | 0.7% [0.0, 2.1] |
| mathematical_operation | 1 | 0.7% [0.0, 2.1] |
| media_type | 1 | 0.7% [0.0, 2.1] |
| medical_consequence | 1 | 0.7% [0.0, 2.1] |
| military_concept | 1 | 0.7% [0.0, 2.1] |
| morphological_element | 1 | 0.7% [0.0, 2.1] |
| morphological_form | 1 | 0.7% [0.0, 2.1] |
| morphological_relation | 1 | 0.7% [0.0, 2.1] |
| museum | 1 | 0.7% [0.0, 2.1] |
| musical_instrument | 1 | 0.7% [0.0, 2.1] |
| narrative_function | 1 | 0.7% [0.0, 2.1] |
| narrative_role | 1 | 0.7% [0.0, 2.1] |
| nationality_association | 1 | 0.7% [0.0, 2.1] |
| natural_cycle | 1 | 0.7% [0.0, 2.1] |
| normative_domain | 1 | 0.7% [0.0, 2.1] |
| oath_violation | 1 | 0.7% [0.0, 2.1] |
| object_type | 1 | 0.7% [0.0, 2.1] |
| occupation | 1 | 0.7% [0.0, 2.8] |
| occupational_identity | 1 | 0.7% [0.0, 2.1] |
| occupational_role | 1 | 0.7% [0.0, 2.1] |
| opposite_emotion | 1 | 0.7% [0.0, 2.1] |
| optimization_target | 1 | 0.7% [0.0, 2.1] |
| organizational | 1 | 0.7% [0.0, 2.1] |
| organizational_hierarchy | 1 | 0.7% [0.0, 2.8] |
| part_of_sequence | 1 | 0.7% [0.0, 2.1] |
| part_of_speech_match | 1 | 0.7% [0.0, 2.1] |
| participation_relation | 1 | 0.7% [0.0, 2.1] |
| patristic_writer | 1 | 0.7% [0.0, 2.1] |
| perception_cognition | 1 | 0.7% [0.0, 2.1] |
| person_person | 1 | 0.7% [0.0, 2.1] |
| person_to_title | 1 | 0.7% [0.0, 2.1] |
| philosophical_contrast | 1 | 0.7% [0.0, 2.8] |
| philosophical_domain | 1 | 0.7% [0.0, 2.1] |
| phonetic_similarity | 1 | 0.7% [0.0, 2.1] |
| phonetic_structure | 1 | 0.7% [0.0, 2.1] |
| phonological_feature | 1 | 0.7% [0.0, 2.1] |
| physical_comparison | 1 | 0.7% [0.0, 2.1] |
| physical_process | 1 | 0.7% [0.0, 2.1] |
| physics_concept | 1 | 0.7% [0.0, 2.1] |
| physics_term | 1 | 0.7% [0.0, 2.1] |
| physiological_response | 1 | 0.7% [0.0, 2.1] |
| policy_impact | 1 | 0.7% [0.0, 2.1] |
| political | 1 | 0.7% [0.0, 2.1] |
| political_concept | 1 | 0.7% [0.0, 2.1] |
| political_context | 1 | 0.7% [0.0, 2.1] |
| political_contrast | 1 | 0.7% [0.0, 2.1] |
| political_descriptor | 1 | 0.7% [0.0, 2.1] |
| political_event | 1 | 0.7% [0.0, 2.8] |
| polyhedron_relation | 1 | 0.7% [0.0, 2.1] |
| positive_attribute | 1 | 0.7% [0.0, 2.1] |
| pragmatic_equivalent | 1 | 0.7% [0.0, 2.8] |
| prerequisite | 1 | 0.7% [0.0, 2.8] |
| process_product | 1 | 0.7% [0.0, 2.8] |
| process_type | 1 | 0.7% [0.0, 2.1] |
| professional_baseball | 1 | 0.7% [0.0, 2.1] |
| proper_noun | 1 | 0.7% [0.0, 2.1] |
| property_action | 1 | 0.7% [0.0, 2.1] |
| property_contrast | 1 | 0.7% [0.0, 2.1] |
| psychological_relation | 1 | 0.7% [0.0, 2.1] |
| quantitative_relation | 1 | 0.7% [0.0, 2.1] |
| quantity_relation | 1 | 0.7% [0.0, 2.1] |
| religious_affiliation | 1 | 0.7% [0.0, 2.1] |
| religious_context | 1 | 0.7% [0.0, 2.1] |
| role-relation | 1 | 0.7% [0.0, 2.1] |
| role_classification | 1 | 0.7% [0.0, 2.8] |
| scientific_relation | 1 | 0.7% [0.0, 2.1] |
| semantic_unrelated | 1 | 0.7% [0.0, 2.1] |
| symbolic_representation | 1 | 0.7% [0.0, 2.1] |
| technological_domain | 1 | 0.7% [0.0, 2.1] |
| topic_relation | 1 | 0.7% [0.0, 2.1] |
| unit_of_measure | 1 | 0.7% [0.0, 2.1] |
| usage_context | 1 | 0.7% [0.0, 2.1] |
| weapon_type | 1 | 0.7% [0.0, 2.1] |

### near in both: associative_relation (20)

- certainty / understand (PPMI-SVD 0.464, SGNS 0.41): epistemic_association
- episcopalian / jehovah (PPMI-SVD 0.526, SGNS 0.406): denomination-deity
- monotheistic / tenet (PPMI-SVD 0.693, SGNS 0.493): related-to
- perfection / knowledge (PPMI-SVD 0.521, SGNS 0.497): association
- enforced / governmental (PPMI-SVD 0.497, SGNS 0.412): domain_association
- feed / nursery (PPMI-SVD 0.444, SGNS 0.451): associated_with
- discomfort / heart (PPMI-SVD 0.512, SGNS 0.446): emotional_association
- ethnically / sardinian (PPMI-SVD 0.532, SGNS 0.411): demographic_association
- sperm / mating (PPMI-SVD 0.665, SGNS 0.537): associated_with
- payload / lm (PPMI-SVD 0.631, SGNS 0.499): technical_association
- retaliation / brutally (PPMI-SVD 0.446, SGNS 0.429): semantic_association
- insane / suffering (PPMI-SVD 0.441, SGNS 0.546): association
- notorious / bloody (PPMI-SVD 0.444, SGNS 0.442): contextual_association
- runner / kick (PPMI-SVD 0.61, SGNS 0.408): associated_action
- mate / kangaroo (PPMI-SVD 0.527, SGNS 0.444): cultural_association
- proscribed / oligarchy (PPMI-SVD 0.503, SGNS 0.405): associated-with
- comprehensive / foundation (PPMI-SVD 0.479, SGNS 0.481): contextual_association
- percussion / harpsichord (PPMI-SVD 0.685, SGNS 0.554): category_association
- adjustment / gradual (PPMI-SVD 0.504, SGNS 0.41): degree_association
- pastor / anabaptist (PPMI-SVD 0.644, SGNS 0.482): associated_with

### near in both: none (16)

- sayers / murphy (PPMI-SVD 0.518, SGNS 0.441)
- hear / sure (PPMI-SVD 0.651, SGNS 0.417)
- cause / prolonged (PPMI-SVD 0.6, SGNS 0.559)
- habitable / horizon (PPMI-SVD 0.511, SGNS 0.427)
- penitent / martyrdom (PPMI-SVD 0.526, SGNS 0.501)
- jung / ernst (PPMI-SVD 0.599, SGNS 0.415)
- fresco / paleolithic (PPMI-SVD 0.448, SGNS 0.464)
- hiding / wounded (PPMI-SVD 0.549, SGNS 0.435)
- curd / minestrone (PPMI-SVD 0.533, SGNS 0.44)
- stardom / duo (PPMI-SVD 0.442, SGNS 0.444)
- moniker / dynamite (PPMI-SVD 0.621, SGNS 0.414)
- identifier / browser (PPMI-SVD 0.471, SGNS 0.583)
- vacuum / inductor (PPMI-SVD 0.713, SGNS 0.545)
- unprecedented / liberalization (PPMI-SVD 0.478, SGNS 0.417)
- sikhism / madras (PPMI-SVD 0.482, SGNS 0.424)
- nigger / angry (PPMI-SVD 0.548, SGNS 0.496)

### near in both: contextual_domain (11)

- organizational / enhance (PPMI-SVD 0.502, SGNS 0.409): business-context
- epidemiology / hyperthyroidism (PPMI-SVD 0.544, SGNS 0.504): field_studies_condition
- threaded / byte (PPMI-SVD 0.452, SGNS 0.515): computing-context
- mycenaean / inscription (PPMI-SVD 0.575, SGNS 0.452): archaeological_context
- sentence / pleading (PPMI-SVD 0.531, SGNS 0.455): legal_context
- methodology / algorithmic (PPMI-SVD 0.546, SGNS 0.518): computational_context
- feed / nursery (PPMI-SVD 0.444, SGNS 0.451): care_context
- phenylalanine / lactic (PPMI-SVD 0.739, SGNS 0.65): biochemical_context
- crossed / invasion (PPMI-SVD 0.449, SGNS 0.439): military_context
- inconsistent / prove (PPMI-SVD 0.548, SGNS 0.41): mathematical_context
- maoist / malayan (PPMI-SVD 0.437, SGNS 0.472): historical

### near in both: semantic_opposition (10)

- reckless / mischievous (PPMI-SVD 0.577, SGNS 0.396): distinct_meaning
- literal / metaphor (PPMI-SVD 0.507, SGNS 0.475): antonym, semantic_contrast
- hardened / thin (PPMI-SVD 0.469, SGNS 0.424): antonym, contrast
- federally / state (PPMI-SVD 0.467, SGNS 0.445): antonym
- concentric / anisotropic (PPMI-SVD 0.44, SGNS 0.434): contrasting_property
- confident / dismay (PPMI-SVD 0.56, SGNS 0.467): antonym, contrast
- netscape / acrobat (PPMI-SVD 0.682, SGNS 0.524): competitor
- dignity / absolutism (PPMI-SVD 0.585, SGNS 0.437): conceptual_contrast
- subway / decker (PPMI-SVD 0.701, SGNS 0.398): competitor
- moral / legal (PPMI-SVD 0.445, SGNS 0.502): conceptual_contrast

### near in both: semantic_similarity (9)

- reckless / mischievous (PPMI-SVD 0.577, SGNS 0.396): connotation_overlap, semantic_similarity
- introduce / adopt (PPMI-SVD 0.674, SGNS 0.573): synonym
- utrecht / bavaria (PPMI-SVD 0.503, SGNS 0.408): coordinate_term
- nullification / condemnation (PPMI-SVD 0.474, SGNS 0.457): synonym
- dismal / miserable (PPMI-SVD 0.496, SGNS 0.398): semantic similarity, synonym
- yes / go (PPMI-SVD 0.516, SGNS 0.417): synonym
- witty / memorable (PPMI-SVD 0.553, SGNS 0.473): semantic_similarity
- pentecostal / lutheranism (PPMI-SVD 0.875, SGNS 0.535): co_hyponym
- notorious / bloody (PPMI-SVD 0.444, SGNS 0.442): attribute_similarity

### near in both: causal_relation (8)

- certainty / understand (PPMI-SVD 0.464, SGNS 0.41): consequence
- cheerful / smile (PPMI-SVD 0.457, SGNS 0.424): cause_effect
- addiction / obsessive (PPMI-SVD 0.713, SGNS 0.489): cause_effect
- depend / compensate (PPMI-SVD 0.453, SGNS 0.444): dependency_compensation
- insane / suffering (PPMI-SVD 0.441, SGNS 0.546): cause_effect
- stiff / molded (PPMI-SVD 0.543, SGNS 0.413): causal
- convince / willingness (PPMI-SVD 0.438, SGNS 0.402): causation
- melt / soaked (PPMI-SVD 0.469, SGNS 0.463): cause_effect

### near in both: collocation_relation (7)

- organizational / enhance (PPMI-SVD 0.502, SGNS 0.409): adjective-verb-pair, collocation
- untreated / coronary (PPMI-SVD 0.743, SGNS 0.448): collocates_with
- enforced / governmental (PPMI-SVD 0.497, SGNS 0.412): contextual_collocation
- sensory / consciousness (PPMI-SVD 0.655, SGNS 0.644): adjective_noun
- research / developmental (PPMI-SVD 0.511, SGNS 0.46): collocation
- witty / memorable (PPMI-SVD 0.553, SGNS 0.473): co_occurrence
- notorious / bloody (PPMI-SVD 0.444, SGNS 0.442): collocation

### near in both: theoretical_concept (7)

- perfection / knowledge (PPMI-SVD 0.521, SGNS 0.497): ideal-state
- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5): mathematical_concept
- cardinality / measurable (PPMI-SVD 0.847, SGNS 0.574): mathematical-concept
- superposition / arbitrary (PPMI-SVD 0.471, SGNS 0.443): mathematical_concept
- conception / kabbalah (PPMI-SVD 0.512, SGNS 0.429): esoteric_concept
- gdp / privatization (PPMI-SVD 0.548, SGNS 0.457): economic_concept
- cognate / altaic (PPMI-SVD 0.529, SGNS 0.421): linguistic concept

### near in both: contextual_relation (5)

- detachment / military (PPMI-SVD 0.496, SGNS 0.425): contextual
- methodology / algorithmic (PPMI-SVD 0.546, SGNS 0.518): domain_relation
- handball / champion (PPMI-SVD 0.599, SGNS 0.462): contextual
- graphically / blackboard (PPMI-SVD 0.514, SGNS 0.434): contextual
- vocational / undergraduate (PPMI-SVD 0.836, SGNS 0.501): education_related

### near in both: disciplinary_domain (5)

- threaded / byte (PPMI-SVD 0.452, SGNS 0.515): technical-domain
- cardinality / measurable (PPMI-SVD 0.847, SGNS 0.574): related-domain
- physics / inertial (PPMI-SVD 0.495, SGNS 0.404): domain
- scholarship / biblical (PPMI-SVD 0.55, SGNS 0.504): academic_field, domain
- joule / entropy (PPMI-SVD 0.589, SGNS 0.51): thermodynamics

### near in both: historical_figure (5)

- essay / spenser (PPMI-SVD 0.463, SGNS 0.466): historical_figure
- baldwin / empress (PPMI-SVD 0.683, SGNS 0.436): historical-figure
- herodotus / pliny (PPMI-SVD 0.807, SGNS 0.575): ancient_author, historical_figure
- dionysius / ignatius (PPMI-SVD 0.565, SGNS 0.466): early christian saint, historical figure
- pilate / witness (PPMI-SVD 0.445, SGNS 0.404): historical figure

### near in both: modifier_relation (5)

- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5): adverb_adjective_pair
- ethnically / sardinian (PPMI-SVD 0.532, SGNS 0.411): adverb_adjective
- overly / equally (PPMI-SVD 0.495, SGNS 0.469): degree_modifier
- retaliation / brutally (PPMI-SVD 0.446, SGNS 0.429): adverbial_modifier
- research / developmental (PPMI-SVD 0.511, SGNS 0.46): modifier

### near in both: related_concept (5)

- nullification / condemnation (PPMI-SVD 0.474, SGNS 0.457): related_concept
- trail / glen (PPMI-SVD 0.46, SGNS 0.411): related_concept
- addiction / obsessive (PPMI-SVD 0.713, SGNS 0.489): related_concept
- sensory / consciousness (PPMI-SVD 0.655, SGNS 0.644): related_concepts
- blasphemy / perjury (PPMI-SVD 0.712, SGNS 0.499): related_concept

### near in both: class_membership (4)

- gamut / cyan (PPMI-SVD 0.482, SGNS 0.453): color-example
- detachment / military (PPMI-SVD 0.496, SGNS 0.425): type_of
- quartz / gemstone (PPMI-SVD 0.632, SGNS 0.493): category-member, type-of
- research / developmental (PPMI-SVD 0.511, SGNS 0.46): type_of

### near in both: geopolitical_entity (4)

- utrecht / bavaria (PPMI-SVD 0.503, SGNS 0.408): administrative_division
- federally / state (PPMI-SVD 0.467, SGNS 0.445): government_level
- acadian / alberta (PPMI-SVD 0.455, SGNS 0.517): canadian_region
- subway / decker (PPMI-SVD 0.701, SGNS 0.398): fast-food-chain

### near in both: hyponymy (4)

- monsoon / storm (PPMI-SVD 0.504, SGNS 0.429): hypernymy, hyponymy
- summation / calculating (PPMI-SVD 0.583, SGNS 0.426): hyponym
- quartz / gemstone (PPMI-SVD 0.632, SGNS 0.493): hyponym-hypernym
- speak / think (PPMI-SVD 0.46, SGNS 0.433): co-hyponym

### near in both: physical_property (4)

- hexagonal / octahedron (PPMI-SVD 0.859, SGNS 0.661): geometric_shape
- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5): measurement_property
- characteristically / timbre (PPMI-SVD 0.463, SGNS 0.415): acoustic-property
- stiff / molded (PPMI-SVD 0.543, SGNS 0.413): physical-property

### near in both: semantic_field (4)

- sensory / consciousness (PPMI-SVD 0.655, SGNS 0.644): semantic_field
- depend / compensate (PPMI-SVD 0.453, SGNS 0.444): semantic_field
- biographical / textual (PPMI-SVD 0.499, SGNS 0.398): semantic_field
- moral / legal (PPMI-SVD 0.445, SGNS 0.502): semantic_field

### near in both: temporal_relation (4)

- sinatra / loren (PPMI-SVD 0.46, SGNS 0.428): contemporary
- fetal / puberty (PPMI-SVD 0.583, SGNS 0.578): chronological_sequence
- crossed / invasion (PPMI-SVD 0.449, SGNS 0.439): action_sequence
- cretaceous / glaciation (PPMI-SVD 0.737, SGNS 0.617): temporal_relation

### near in both: biological_attribute (3)

- arid / extremity (PPMI-SVD 0.47, SGNS 0.43): desert_characteristic
- addiction / obsessive (PPMI-SVD 0.713, SGNS 0.489): symptom_trait
- heartbeat / nipple (PPMI-SVD 0.449, SGNS 0.399): anatomical_feature

### near in both: biological_process (3)

- sperm / mating (PPMI-SVD 0.665, SGNS 0.537): biological_process
- phenylalanine / lactic (PPMI-SVD 0.739, SGNS 0.65): metabolism_related
- speak / think (PPMI-SVD 0.46, SGNS 0.433): cognitive process

### near in both: descriptive_relation (3)

- research / developmental (PPMI-SVD 0.511, SGNS 0.46): describes
- sorry / silly (PPMI-SVD 0.48, SGNS 0.454): emotional descriptor
- wicked / jesus (PPMI-SVD 0.505, SGNS 0.407): attribute_description, moral_descriptor

### near in both: event_type (3)

- arid / extremity (PPMI-SVD 0.47, SGNS 0.43): climate_extreme
- handball / champion (PPMI-SVD 0.599, SGNS 0.462): competition, sport-title
- cretaceous / glaciation (PPMI-SVD 0.737, SGNS 0.617): climate_event

### near in both: organizational_entity (3)

- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): sports team
- detachment / military (PPMI-SVD 0.496, SGNS 0.425): military_unit
- hermitage / guggenheim (PPMI-SVD 0.516, SGNS 0.443): institution_type

### near in both: process_relation (3)

- introduce / adopt (PPMI-SVD 0.674, SGNS 0.573): legislative_step
- chop / lettuce (PPMI-SVD 0.558, SGNS 0.417): culinary-preparation
- executable / dump (PPMI-SVD 0.552, SGNS 0.435): debugging-process

### near in both: textual_reference (3)

- essay / spenser (PPMI-SVD 0.463, SGNS 0.466): literary_reference
- pilate / witness (PPMI-SVD 0.445, SGNS 0.404): biblical reference
- wicked / jesus (PPMI-SVD 0.505, SGNS 0.407): biblical_reference

### near in both: thematic_relation (3)

- scholarship / biblical (PPMI-SVD 0.55, SGNS 0.504): topic
- conception / kabbalah (PPMI-SVD 0.512, SGNS 0.429): thematic_association
- crossed / invasion (PPMI-SVD 0.449, SGNS 0.439): thematic_association

### near in both: theoretical_framework (3)

- empiricism / rhetoric (PPMI-SVD 0.436, SGNS 0.433): knowledge-theory
- superposition / arbitrary (PPMI-SVD 0.471, SGNS 0.443): related_theory
- regression / likelihood (PPMI-SVD 0.609, SGNS 0.529): mathematical-framework

### near in both: affiliation_relation (2)

- sinatra / loren (PPMI-SVD 0.46, SGNS 0.428): fellow_entertainer
- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): team affiliation

### near in both: anatomical_feature (2)

- discomfort / heart (PPMI-SVD 0.512, SGNS 0.446): symptom_location
- heartbeat / nipple (PPMI-SVD 0.449, SGNS 0.399): body_part

### near in both: chemical_entity (2)

- selenium / phosphate (PPMI-SVD 0.59, SGNS 0.435): mineral_compounds
- bicarbonate / sulfuric (PPMI-SVD 0.858, SGNS 0.673): chemical compounds

### near in both: classification_relation (2)

- gamut / cyan (PPMI-SVD 0.482, SGNS 0.453): spectrum-member
- aquarium / bird (PPMI-SVD 0.521, SGNS 0.503): category-contrast

### near in both: collection_relation (2)

- hermitage / guggenheim (PPMI-SVD 0.516, SGNS 0.443): art_collection
- walloon / holland (PPMI-SVD 0.459, SGNS 0.487): cultural_group

### near in both: comparative_relation (2)

- concentric / anisotropic (PPMI-SVD 0.44, SGNS 0.434): geometric_vs_physical_descriptor
- percussion / harpsichord (PPMI-SVD 0.685, SGNS 0.554): instrument_family_contrast

### near in both: component_relation (2)

- selenium / phosphate (PPMI-SVD 0.59, SGNS 0.435): fertilizer_components
- glycine / cytochrome (PPMI-SVD 0.661, SGNS 0.565): heme_component

### near in both: conceptual_category (2)

- egalitarian / radical (PPMI-SVD 0.539, SGNS 0.402): ideological_overlap
- inconsistent / prove (PPMI-SVD 0.548, SGNS 0.41): logical_relation

### near in both: creative_product (2)

- manifesto / stalinism (PPMI-SVD 0.55, SGNS 0.477): ideological_document
- graphically / blackboard (PPMI-SVD 0.514, SGNS 0.434): illustration, medium

### near in both: cultural_association (2)

- chorale / goethe (PPMI-SVD 0.46, SGNS 0.428): german_culture
- walloon / holland (PPMI-SVD 0.459, SGNS 0.487): regional_identity

### near in both: expression_of (2)

- cheerful / smile (PPMI-SVD 0.457, SGNS 0.424): emotional_expression
- faith / sacrament (PPMI-SVD 0.666, SGNS 0.535): expressed_through

### near in both: geographic_entity (2)

- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): location
- trail / glen (PPMI-SVD 0.46, SGNS 0.411): landscape_feature

### near in both: grammatical_relation (2)

- implemented / package (PPMI-SVD 0.501, SGNS 0.476): dependency
- adjustment / gradual (PPMI-SVD 0.504, SGNS 0.41): modifier_head

### near in both: historical_association (2)

- mycenaean / inscription (PPMI-SVD 0.575, SGNS 0.452): historical_association
- manifesto / stalinism (PPMI-SVD 0.55, SGNS 0.477): historical_association

### near in both: historical_context (2)

- dignity / absolutism (PPMI-SVD 0.585, SGNS 0.437): historical_context
- cretaceous / glaciation (PPMI-SVD 0.737, SGNS 0.617): earth_history

### near in both: legal_status (2)

- sentence / pleading (PPMI-SVD 0.531, SGNS 0.455): court_procedure, judicial_outcome
- blasphemy / perjury (PPMI-SVD 0.712, SGNS 0.499): legal_religious_offense

### near in both: lexical_equivalence (2)

- bats / basal (PPMI-SVD 0.52, SGNS 0.423): homophone
- enactment / laws (PPMI-SVD 0.628, SGNS 0.539): legal_synonym

### near in both: location_relation (2)

- feed / nursery (PPMI-SVD 0.444, SGNS 0.451): feeding_location
- vertical / crest (PPMI-SVD 0.441, SGNS 0.448): feature_location

### near in both: methodological_relation (2)

- regression / likelihood (PPMI-SVD 0.609, SGNS 0.529): estimation-technique, statistical-method
- biographical / textual (PPMI-SVD 0.499, SGNS 0.398): related_analytical_approaches

### near in both: morphological_derivation (2)

- ethnically / sardinian (PPMI-SVD 0.532, SGNS 0.411): word_formation
- overly / equally (PPMI-SVD 0.495, SGNS 0.469): morphological_derivation

### near in both: naming_convention (2)

- clement / dominic (PPMI-SVD 0.586, SGNS 0.41): given_names
- caspar / mathematician (PPMI-SVD 0.592, SGNS 0.477): given_name

### near in both: naming_origin (2)

- robin / glen (PPMI-SVD 0.704, SGNS 0.504): anthroponym_toponym
- hugo / prize (PPMI-SVD 0.67, SGNS 0.459): named_after

### near in both: noun_verb_pair (2)

- buying / buyer (PPMI-SVD 0.617, SGNS 0.484): verb_noun_pair
- mate / kangaroo (PPMI-SVD 0.527, SGNS 0.444): verb_noun_association

### near in both: pairing_relation (2)

- payload / lm (PPMI-SVD 0.631, SGNS 0.499): contextual_pair
- bicarbonate / sulfuric (PPMI-SVD 0.858, SGNS 0.673): reaction pair

### near in both: process_result (2)

- stiff / molded (PPMI-SVD 0.543, SGNS 0.413): process-result
- melt / soaked (PPMI-SVD 0.469, SGNS 0.463): state_change

### near in both: proper_nouns (2)

- clement / dominic (PPMI-SVD 0.586, SGNS 0.41): proper_nouns
- robin / glen (PPMI-SVD 0.704, SGNS 0.504): proper_nouns

### near in both: property_relation (2)

- enforced / governmental (PPMI-SVD 0.497, SGNS 0.412): attribute_of
- characteristically / timbre (PPMI-SVD 0.463, SGNS 0.415): defines-attribute, describes-quality

### near in both: religious_concept (2)

- faith / sacrament (PPMI-SVD 0.666, SGNS 0.535): religious_concept, theological_link
- pentecostal / lutheranism (PPMI-SVD 0.875, SGNS 0.535): religious_tradition

### near in both: religious_figure (2)

- clement / dominic (PPMI-SVD 0.586, SGNS 0.41): saints
- dionysius / ignatius (PPMI-SVD 0.565, SGNS 0.466): religious leader, theologian

### near in both: religious_role (2)

- episcopalian / jehovah (PPMI-SVD 0.526, SGNS 0.406): worshipper-worshipped
- pastor / anabaptist (PPMI-SVD 0.644, SGNS 0.482): religious_role

### near in both: result-relation (2)

- executable / dump (PPMI-SVD 0.552, SGNS 0.435): computational-output
- convince / willingness (PPMI-SVD 0.438, SGNS 0.402): effect

### near in both: semantic_relatedness (2)

- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5): semantic_related
- vertical / crest (PPMI-SVD 0.441, SGNS 0.448): semantic_related

### near in both: spatial_relation (2)

- vertical / crest (PPMI-SVD 0.441, SGNS 0.448): spatial_top
- walloon / holland (PPMI-SVD 0.459, SGNS 0.487): geographical_neighbor

### near in both: state-relation (2)

- certainty / understand (PPMI-SVD 0.464, SGNS 0.41): cognitive_state
- arid / extremity (PPMI-SVD 0.47, SGNS 0.43): environmental_condition

### near in both: target_relation (2)

- insecticide / viral (PPMI-SVD 0.512, SGNS 0.409): different_target
- inconsistent / prove (PPMI-SVD 0.548, SGNS 0.41): verification_target

### near in both: technological_entity (2)

- taped / tv (PPMI-SVD 0.44, SGNS 0.449): historical_technology
- netscape / acrobat (PPMI-SVD 0.682, SGNS 0.524): software_product, web_technology

### near in both: temporal_stage (2)

- fetal / puberty (PPMI-SVD 0.583, SGNS 0.578): developmental_stage, life_cycle_phase
- cretaceous / glaciation (PPMI-SVD 0.737, SGNS 0.617): geological_period

### near in both: terminology_type (2)

- physics / inertial (PPMI-SVD 0.495, SGNS 0.404): field_term
- runner / kick (PPMI-SVD 0.61, SGNS 0.408): sports_term

### near in both: verb-object_relation (2)

- chop / lettuce (PPMI-SVD 0.558, SGNS 0.417): action-object
- implemented / package (PPMI-SVD 0.501, SGNS 0.476): action_object

### near in both: agent-action_relation (1)

- buying / buyer (PPMI-SVD 0.617, SGNS 0.484): action_agent

### near in both: behavioral_trait (1)

- mate / kangaroo (PPMI-SVD 0.527, SGNS 0.444): breeding_behavior

### near in both: chemical_classification (1)

- quartz / gemstone (PPMI-SVD 0.632, SGNS 0.493): mineral classification

### near in both: chemical_pairing (1)

- selenium / phosphate (PPMI-SVD 0.59, SGNS 0.435): both_nutrients

### near in both: chemical_property (1)

- melt / soaked (PPMI-SVD 0.469, SGNS 0.463): liquid_related

### near in both: chemical_relation (1)

- bicarbonate / sulfuric (PPMI-SVD 0.858, SGNS 0.673): acid-base

### near in both: cognitive_relation (1)

- monotheistic / tenet (PPMI-SVD 0.693, SGNS 0.493): belief-concept

### near in both: component (1)

- payload / lm (PPMI-SVD 0.631, SGNS 0.499): data_component

### near in both: confusable_terms (1)

- ecuador / columbian (PPMI-SVD 0.512, SGNS 0.443): common_confusion

### near in both: connection_relation (1)

- methodology / algorithmic (PPMI-SVD 0.546, SGNS 0.518): conceptual_link

### near in both: creative_association (1)

- chorale / goethe (PPMI-SVD 0.46, SGNS 0.428): literature_music_association

### near in both: creative_product_relation (1)

- essay / spenser (PPMI-SVD 0.463, SGNS 0.466): author_work

### near in both: developmental_process (1)

- fetal / puberty (PPMI-SVD 0.583, SGNS 0.578): biological_development

### near in both: disciplinary_application (1)

- epidemiology / hyperthyroidism (PPMI-SVD 0.544, SGNS 0.504): medical_domain_relation

### near in both: disciplinary_pairing (1)

- empiricism / rhetoric (PPMI-SVD 0.436, SGNS 0.433): epistemology-rhetoric

### near in both: ecological_relation (1)

- phenylalanine / lactic (PPMI-SVD 0.739, SGNS 0.65): gut_microbiome_association

### near in both: educational_stage (1)

- vocational / undergraduate (PPMI-SVD 0.836, SGNS 0.501): academic_level, training_type

### near in both: etymological_derivation (1)

- mycenaean / inscription (PPMI-SVD 0.575, SGNS 0.452): linguistic_heritage

### near in both: etymological_similarity (1)

- ecuador / columbian (PPMI-SVD 0.512, SGNS 0.443): etymological_link

### near in both: event_pairing (1)

- parliamentary / convene (PPMI-SVD 0.589, SGNS 0.427): institution_action

### near in both: food_component (1)

- cinnamon / candy (PPMI-SVD 0.557, SGNS 0.408): flavoring, ingredient

### near in both: geographic_association (1)

- ecuador / columbian (PPMI-SVD 0.512, SGNS 0.443): geographical_association

### near in both: geographic_hierarchy (1)

- acadian / alberta (PPMI-SVD 0.455, SGNS 0.517): historical_vs_modern_province

### near in both: geographical_region (1)

- utrecht / bavaria (PPMI-SVD 0.503, SGNS 0.408): geographical_region

### near in both: geopolitical_association (1)

- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): city association

### near in both: grammatical_case (1)

- neuter / genitive (PPMI-SVD 0.944, SGNS 0.643): grammatical_case

### near in both: grammatical_category (1)

- yes / go (PPMI-SVD 0.516, SGNS 0.417): colloquial_affirmative

### near in both: grammatical_gender (1)

- neuter / genitive (PPMI-SVD 0.944, SGNS 0.643): grammatical_gender

### near in both: honor_relation (1)

- hugo / prize (PPMI-SVD 0.67, SGNS 0.459): award_title

### near in both: indicator_relation (1)

- cheerful / smile (PPMI-SVD 0.457, SGNS 0.424): indicates

### near in both: legal_process (1)

- pilate / witness (PPMI-SVD 0.445, SGNS 0.404): trial context

### near in both: linguistic_classification (1)

- cognate / altaic (PPMI-SVD 0.529, SGNS 0.421): language family

### near in both: linguistic_relation (1)

- speak / think (PPMI-SVD 0.46, SGNS 0.433): language-related

### near in both: mathematical_operation (1)

- summation / calculating (PPMI-SVD 0.583, SGNS 0.426): mathematical_operation

### near in both: media_type (1)

- taped / tv (PPMI-SVD 0.44, SGNS 0.449): recording_medium

### near in both: medical_consequence (1)

- insane / suffering (PPMI-SVD 0.441, SGNS 0.546): symptom_condition

### near in both: military_concept (1)

- amphibious / artillery (PPMI-SVD 0.596, SGNS 0.527): warfare-domain

### near in both: morphological_element (1)

- overly / equally (PPMI-SVD 0.495, SGNS 0.469): adverbial_suffix

### near in both: morphological_form (1)

- sorry / silly (PPMI-SVD 0.48, SGNS 0.454): colloquial adjective

### near in both: morphological_relation (1)

- buying / buyer (PPMI-SVD 0.617, SGNS 0.484): derivation

### near in both: museum (1)

- hermitage / guggenheim (PPMI-SVD 0.516, SGNS 0.443): museum

### near in both: musical_instrument (1)

- percussion / harpsichord (PPMI-SVD 0.685, SGNS 0.554): musical_instrument

### near in both: narrative_function (1)

- nanny / protagonist (PPMI-SVD 0.555, SGNS 0.45): narrative-function

### near in both: narrative_role (1)

- nanny / protagonist (PPMI-SVD 0.555, SGNS 0.45): character-role

### near in both: nationality_association (1)

- anderson / american (PPMI-SVD 0.513, SGNS 0.505): nationality_association

### near in both: natural_cycle (1)

- monsoon / storm (PPMI-SVD 0.504, SGNS 0.429): weather_type

### near in both: normative_domain (1)

- moral / legal (PPMI-SVD 0.445, SGNS 0.502): normative_domain

### near in both: oath_violation (1)

- blasphemy / perjury (PPMI-SVD 0.712, SGNS 0.499): oath_violation

### near in both: object_type (1)

- amphibious / artillery (PPMI-SVD 0.596, SGNS 0.527): vehicle-type

### near in both: occupation (1)

- caspar / mathematician (PPMI-SVD 0.592, SGNS 0.477): occupation

### near in both: occupational_identity (1)

- herodotus / pliny (PPMI-SVD 0.807, SGNS 0.575): same_profession

### near in both: occupational_role (1)

- sperm / mating (PPMI-SVD 0.665, SGNS 0.537): role_in

### near in both: opposite_emotion (1)

- confident / dismay (PPMI-SVD 0.56, SGNS 0.467): opposite_emotion

### near in both: optimization_target (1)

- regression / likelihood (PPMI-SVD 0.609, SGNS 0.529): optimization-target

### near in both: organizational (1)

- detachment / military (PPMI-SVD 0.496, SGNS 0.425): organizational

### near in both: organizational_hierarchy (1)

- coordinator / ceo (PPMI-SVD 0.442, SGNS 0.432): organizational_hierarchy

### near in both: part_of_sequence (1)

- introduce / adopt (PPMI-SVD 0.674, SGNS 0.573): sequence

### near in both: part_of_speech_match (1)

- sorry / silly (PPMI-SVD 0.48, SGNS 0.454): part of speech match

### near in both: participation_relation (1)

- parliamentary / convene (PPMI-SVD 0.589, SGNS 0.427): convenes

### near in both: patristic_writer (1)

- dionysius / ignatius (PPMI-SVD 0.565, SGNS 0.466): patristic writer

### near in both: perception_cognition (1)

- sensory / consciousness (PPMI-SVD 0.655, SGNS 0.644): perception_cognition

### near in both: person_person (1)

- sinatra / loren (PPMI-SVD 0.46, SGNS 0.428): person_person

### near in both: person_to_title (1)

- baldwin / empress (PPMI-SVD 0.683, SGNS 0.436): person-to-title

### near in both: philosophical_contrast (1)

- empiricism / rhetoric (PPMI-SVD 0.436, SGNS 0.433): philosophical-contrast

### near in both: philosophical_domain (1)

- conception / kabbalah (PPMI-SVD 0.512, SGNS 0.429): philosophical_domain

### near in both: phonetic_similarity (1)

- bats / basal (PPMI-SVD 0.52, SGNS 0.423): phonetic_similarity

### near in both: phonetic_structure (1)

- sorry / silly (PPMI-SVD 0.48, SGNS 0.454): phonetic structure

### near in both: phonological_feature (1)

- neuter / genitive (PPMI-SVD 0.944, SGNS 0.643): linguistic_feature

### near in both: physical_comparison (1)

- hexagonal / octahedron (PPMI-SVD 0.859, SGNS 0.661): shape_comparison

### near in both: physical_process (1)

- melt / soaked (PPMI-SVD 0.469, SGNS 0.463): absorption

### near in both: physics_concept (1)

- joule / entropy (PPMI-SVD 0.589, SGNS 0.51): physics_concept

### near in both: physics_term (1)

- superposition / arbitrary (PPMI-SVD 0.471, SGNS 0.443): physics_term

### near in both: physiological_response (1)

- heartbeat / nipple (PPMI-SVD 0.449, SGNS 0.399): physiological_response

### near in both: policy_impact (1)

- gdp / privatization (PPMI-SVD 0.548, SGNS 0.457): policy_impact

### near in both: political (1)

- maoist / malayan (PPMI-SVD 0.437, SGNS 0.472): political

### near in both: political_concept (1)

- dignity / absolutism (PPMI-SVD 0.585, SGNS 0.437): political_concept

### near in both: political_context (1)

- proscribed / oligarchy (PPMI-SVD 0.503, SGNS 0.405): political-context

### near in both: political_contrast (1)

- federally / state (PPMI-SVD 0.467, SGNS 0.445): political_contrast

### near in both: political_descriptor (1)

- egalitarian / radical (PPMI-SVD 0.539, SGNS 0.402): political_descriptor

### near in both: political_event (1)

- enactment / laws (PPMI-SVD 0.628, SGNS 0.539): legislative_action

### near in both: polyhedron_relation (1)

- hexagonal / octahedron (PPMI-SVD 0.859, SGNS 0.661): polyhedron_relation

### near in both: positive_attribute (1)

- witty / memorable (PPMI-SVD 0.553, SGNS 0.473): positive_attribute

### near in both: pragmatic_equivalent (1)

- yes / go (PPMI-SVD 0.516, SGNS 0.417): pragmatic_equivalent

### near in both: prerequisite (1)

- convince / willingness (PPMI-SVD 0.438, SGNS 0.402): prerequisite

### near in both: process_product (1)

- enactment / laws (PPMI-SVD 0.628, SGNS 0.539): process_product

### near in both: process_type (1)

- summation / calculating (PPMI-SVD 0.583, SGNS 0.426): process_type

### near in both: professional_baseball (1)

- shortstop / milwaukee (PPMI-SVD 0.593, SGNS 0.488): professional baseball

### near in both: proper_noun (1)

- anderson / american (PPMI-SVD 0.513, SGNS 0.505): surname

### near in both: property_action (1)

- inconsistent / prove (PPMI-SVD 0.548, SGNS 0.41): property_action

### near in both: property_contrast (1)

- hardened / thin (PPMI-SVD 0.469, SGNS 0.424): property-contrast

### near in both: psychological_relation (1)

- addiction / obsessive (PPMI-SVD 0.713, SGNS 0.489): psychological_association

### near in both: quantitative_relation (1)

- geometrically / scalar (PPMI-SVD 0.463, SGNS 0.5): quantitative_attribute

### near in both: quantity_relation (1)

- cardinality / measurable (PPMI-SVD 0.847, SGNS 0.574): size-quantity

### near in both: religious_affiliation (1)

- pentecostal / lutheranism (PPMI-SVD 0.875, SGNS 0.535): denomination

### near in both: religious_context (1)

- wicked / jesus (PPMI-SVD 0.505, SGNS 0.407): religious_context

### near in both: role-relation (1)

- baldwin / empress (PPMI-SVD 0.683, SGNS 0.436): held-title

### near in both: role_classification (1)

- coordinator / ceo (PPMI-SVD 0.442, SGNS 0.432): job_title, leadership_role

### near in both: scientific_relation (1)

- glycine / cytochrome (PPMI-SVD 0.661, SGNS 0.565): biochemical_association

### near in both: semantic_unrelated (1)

- robin / glen (PPMI-SVD 0.704, SGNS 0.504): unrelated_semantically

### near in both: symbolic_representation (1)

- threaded / byte (PPMI-SVD 0.452, SGNS 0.515): data-representation

### near in both: technological_domain (1)

- implemented / package (PPMI-SVD 0.501, SGNS 0.476): software_domain

### near in both: topic_relation (1)

- aquarium / bird (PPMI-SVD 0.521, SGNS 0.503): habitat-subject

### near in both: unit_of_measure (1)

- joule / entropy (PPMI-SVD 0.589, SGNS 0.51): unit_of_measurement

### near in both: usage_context (1)

- comprehensive / foundation (PPMI-SVD 0.479, SGNS 0.481): academic_usage

### near in both: weapon_type (1)

- amphibious / artillery (PPMI-SVD 0.596, SGNS 0.527): military-equipment

## random, no relation

| relation | pairs | share |
|---|---|---|
| none | 90 | 62.9% [55.2, 70.6] |
| associative_relation | 10 | 7.0% [3.5, 11.2] |
| contextual_domain | 7 | 4.9% [1.4, 8.4] |
| thematic_relation | 7 | 4.9% [1.4, 9.1] |
| collocation_relation | 6 | 4.2% [1.4, 7.7] |
| geographic_entity | 4 | 2.8% [0.0, 5.6] |
| no_relation | 4 | 2.8% [0.7, 5.6] |
| creative_association | 3 | 2.1% [0.0, 4.9] |
| medical_consequence | 3 | 2.1% [0.0, 4.9] |
| semantic_similarity | 3 | 2.1% [0.0, 4.9] |
| theoretical_concept | 3 | 2.1% [0.0, 4.9] |
| abbreviation_relation | 2 | 1.4% [0.0, 3.5] |
| descriptive_relation | 2 | 1.4% [0.0, 3.5] |
| emotional_state | 2 | 1.4% [0.0, 3.5] |
| event_type | 2 | 1.4% [0.0, 3.5] |
| figurative_use | 2 | 1.4% [0.0, 3.5] |
| historical_association | 2 | 1.4% [0.0, 3.5] |
| methodological_relation | 2 | 1.4% [0.0, 3.5] |
| modifier_relation | 2 | 1.4% [0.0, 3.5] |
| pairing_relation | 2 | 1.4% [0.0, 3.5] |
| process_relation | 2 | 1.4% [0.0, 3.5] |
| semantic_opposition | 2 | 1.4% [0.0, 3.5] |
| semantic_unrelated | 2 | 1.4% [0.0, 3.5] |
| terminology_type | 2 | 1.4% [0.0, 3.5] |
| textual_reference | 2 | 1.4% [0.0, 3.5] |
| behavioral_trait | 1 | 0.7% [0.0, 2.1] |
| causal_relation | 1 | 0.7% [0.0, 2.1] |
| collection_relation | 1 | 0.7% [0.0, 2.1] |
| comparative_relation | 1 | 0.7% [0.0, 2.1] |
| competency_relation | 1 | 0.7% [0.0, 2.1] |
| component | 1 | 0.7% [0.0, 2.1] |
| component_relation | 1 | 0.7% [0.0, 2.1] |
| conceptual_category | 1 | 0.7% [0.0, 2.1] |
| contextual_relation | 1 | 0.7% [0.0, 2.1] |
| disciplinary_pairing | 1 | 0.7% [0.0, 2.1] |
| ecological_relation | 1 | 0.7% [0.0, 2.1] |
| encyclopedic_fact | 1 | 0.7% [0.0, 2.1] |
| event_classification | 1 | 0.7% [0.0, 2.1] |
| geopolitical_relation | 1 | 0.7% [0.0, 2.1] |
| goal_relation | 1 | 0.7% [0.0, 2.1] |
| grammatical_category | 1 | 0.7% [0.0, 2.1] |
| historical_figure | 1 | 0.7% [0.0, 2.8] |
| legal_concept | 1 | 0.7% [0.0, 2.1] |
| legal_status | 1 | 0.7% [0.0, 2.1] |
| morphological_comparison | 1 | 0.7% [0.0, 2.1] |
| name_emotion_association | 1 | 0.7% [0.0, 2.1] |
| narrative_technique | 1 | 0.7% [0.0, 2.1] |
| natural_cycle | 1 | 0.7% [0.0, 2.1] |
| occupies | 1 | 0.7% [0.0, 2.1] |
| operational_phase | 1 | 0.7% [0.0, 2.1] |
| origin_relation | 1 | 0.7% [0.0, 2.1] |
| part_of_speech_difference | 1 | 0.7% [0.0, 2.1] |
| path_concept | 1 | 0.7% [0.0, 2.1] |
| person_person | 1 | 0.7% [0.0, 2.1] |
| phonetic_similarity | 1 | 0.7% [0.0, 2.1] |
| phrasal_verb_particle | 1 | 0.7% [0.0, 2.1] |
| physical_attribute | 1 | 0.7% [0.0, 2.1] |
| physiological_response | 1 | 0.7% [0.0, 2.1] |
| political_leader | 1 | 0.7% [0.0, 2.8] |
| process_result | 1 | 0.7% [0.0, 2.1] |
| product_of | 1 | 0.7% [0.0, 2.1] |
| proper_noun | 1 | 0.7% [0.0, 2.1] |
| property_relation | 1 | 0.7% [0.0, 2.1] |
| religious_organization | 1 | 0.7% [0.0, 2.1] |
| ritual_relation | 1 | 0.7% [0.0, 2.1] |
| scientific_relation | 1 | 0.7% [0.0, 2.1] |
| social_relation | 1 | 0.7% [0.0, 2.8] |
| social_role_pairing | 1 | 0.7% [0.0, 2.1] |
| state-relation | 1 | 0.7% [0.0, 2.1] |
| target_relation | 1 | 0.7% [0.0, 2.1] |
| temporal_aspect | 1 | 0.7% [0.0, 2.1] |
| temporal_comparison | 1 | 0.7% [0.0, 2.1] |
| temporal_process | 1 | 0.7% [0.0, 2.1] |
| topic_relation | 1 | 0.7% [0.0, 2.1] |
| word_pairing | 1 | 0.7% [0.0, 2.1] |

### random, no relation: none (90), first 40

- cultured / armistice (PPMI-SVD 0.117, SGNS 0.059)
- overt / excuse (PPMI-SVD 0.304, SGNS 0.343)
- nicotine / darkened (PPMI-SVD 0.176, SGNS 0.07)
- haifa / scarcely (PPMI-SVD 0.233, SGNS 0.269)
- emu / ariadne (PPMI-SVD 0.081, SGNS 0.023)
- reaching / cajun (PPMI-SVD 0.051, SGNS 0.02)
- bad / accordingly (PPMI-SVD 0.29, SGNS 0.205)
- duo / secularism (PPMI-SVD -0.005, SGNS 0.046)
- sometime / faroese (PPMI-SVD 0.169, SGNS 0.069)
- fatality / crest (PPMI-SVD 0.07, SGNS 0.001)
- draco / promptly (PPMI-SVD 0.217, SGNS 0.271)
- realist / heterogeneous (PPMI-SVD 0.226, SGNS 0.094)
- consolidated / kidnapping (PPMI-SVD 0.117, SGNS 0.184)
- registered / batch (PPMI-SVD 0.152, SGNS 0.143)
- fate / visionary (PPMI-SVD 0.198, SGNS 0.162)
- benin / transformed (PPMI-SVD 0.06, SGNS 0.062)
- overt / here (PPMI-SVD -0.012, SGNS 0.055)
- combo / marvel (PPMI-SVD 0.025, SGNS 0.21)
- eritrean / obsession (PPMI-SVD -0.032, SGNS 0.065)
- radically / pennsylvania (PPMI-SVD 0.05, SGNS 0.039)
- legislation / einstein (PPMI-SVD 0.112, SGNS 0.138)
- binary / pretend (PPMI-SVD -0.056, SGNS 0.084)
- buffer / montezuma (PPMI-SVD 0.029, SGNS 0.022)
- resist / ultimate (PPMI-SVD 0.308, SGNS 0.227)
- world / varying (PPMI-SVD 0.035, SGNS 0.045)
- neutrino / nationality (PPMI-SVD -0.051, SGNS 0.081)
- latency / fighter (PPMI-SVD 0.032, SGNS 0.155)
- largely / frictional (PPMI-SVD 0.005, SGNS 0.137)
- jacobite / vegetable (PPMI-SVD -0.013, SGNS 0.064)
- imperium / migratory (PPMI-SVD 0.046, SGNS -0.054)
- passover / but (PPMI-SVD -0.005, SGNS 0.192)
- riding / listed (PPMI-SVD 0.1, SGNS 0.125)
- june / flight (PPMI-SVD 0.21, SGNS 0.299)
- relationship / aquila (PPMI-SVD -0.04, SGNS 0.065)
- philology / deceptive (PPMI-SVD 0.035, SGNS 0.138)
- cooper / determination (PPMI-SVD 0.037, SGNS -0.053)
- kin / albert (PPMI-SVD 0.062, SGNS 0.049)
- english / caretaker (PPMI-SVD 0.012, SGNS 0.023)
- except / cow (PPMI-SVD 0.164, SGNS 0.188)
- propane / orbiter (PPMI-SVD -0.016, SGNS 0.118)

### random, no relation: associative_relation (10)

- mauritius / journalistic (PPMI-SVD 0.034, SGNS 0.106): related_to
- extraordinary / cruel (PPMI-SVD 0.362, SGNS 0.328): semantic_association
- realization / keyboardist (PPMI-SVD 0.07, SGNS 0.053): creative_process_association
- dynamics / vietnam (PPMI-SVD -0.028, SGNS 0.074): contextual_association
- plaque / sidewalk (PPMI-SVD 0.188, SGNS 0.217): association
- shear / tennis (PPMI-SVD -0.015, SGNS 0.14): contextual_association
- extinction / hypothetical (PPMI-SVD 0.302, SGNS 0.363): conceptual_association
- lady / veil (PPMI-SVD 0.251, SGNS 0.27): associated_object, cultural_association
- domicile / cd (PPMI-SVD -0.04, SGNS 0.018): contextual_association
- football / wi (PPMI-SVD 0.065, SGNS 0.194): contextual_association, domain_overlap

### random, no relation: contextual_domain (7)

- disaster / hostage (PPMI-SVD 0.276, SGNS 0.362): crisis_domain
- train / augustinian (PPMI-SVD 0.017, SGNS 0.053): educational_context
- epistemological / boar (PPMI-SVD 0.055, SGNS 0.106): different_domains
- successive / derived (PPMI-SVD 0.044, SGNS 0.137): mathematical_context
- grocery / allergy (PPMI-SVD 0.152, SGNS 0.276): food_context
- loyalist / infirmary (PPMI-SVD 0.227, SGNS 0.163): historical context
- timing / siege (PPMI-SVD 0.085, SGNS 0.153): military-context

### random, no relation: thematic_relation (7)

- chaplin / luxury (PPMI-SVD 0.021, SGNS 0.203): film-theme, thematic-element
- disaster / hostage (PPMI-SVD 0.276, SGNS 0.362): thematic_association
- mauritius / journalistic (PPMI-SVD 0.034, SGNS 0.106): location_topic
- fitzgerald / subjectivity (PPMI-SVD 0.04, SGNS 0.134): author-theme
- diminished / appropriation (PPMI-SVD 0.151, SGNS 0.17): thematic_association
- tate / sadness (PPMI-SVD 0.001, SGNS -0.033): literary theme
- description / perpetrator (PPMI-SVD 0.011, SGNS 0.112): subject-matter

### random, no relation: collocation_relation (6)

- fully / focus (PPMI-SVD 0.224, SGNS 0.145): collocation
- derived / fatty (PPMI-SVD 0.326, SGNS 0.166): adjective_noun_association, collocation
- realization / keyboardist (PPMI-SVD 0.07, SGNS 0.053): contextual_cooccurrence
- diminished / appropriation (PPMI-SVD 0.151, SGNS 0.17): adjective_noun_collocation
- completely / void (PPMI-SVD 0.291, SGNS 0.246): collocation
- reading / out (PPMI-SVD 0.102, SGNS 0.235): collocation

### random, no relation: geographic_entity (4)

- mauritius / journalistic (PPMI-SVD 0.034, SGNS 0.106): media_location
- plaque / sidewalk (PPMI-SVD 0.188, SGNS 0.217): location
- soldier / fortress (PPMI-SVD 0.402, SGNS 0.386): military_location
- loyalist / infirmary (PPMI-SVD 0.227, SGNS 0.163): location

### random, no relation: no_relation (4)

- avian / midrash (PPMI-SVD 0.046, SGNS 0.065): no-relation
- outer / guarantee (PPMI-SVD 0.035, SGNS 0.183): no semantic link
- train / augustinian (PPMI-SVD 0.017, SGNS 0.053): unconnected
- freshness / remembering (PPMI-SVD 0.186, SGNS 0.222): no-direct-relation

### random, no relation: creative_association (3)

- pressure / ideology (PPMI-SVD 0.115, SGNS 0.198): conceptual-blend
- fitzgerald / subjectivity (PPMI-SVD 0.04, SGNS 0.134): writer-association
- proverbs / london (PPMI-SVD -0.039, SGNS 0.054): literary_association

### random, no relation: medical_consequence (3)

- shear / tennis (PPMI-SVD -0.015, SGNS 0.14): injury_reference
- loyalist / infirmary (PPMI-SVD 0.227, SGNS 0.163): treated at
- useless / stops (PPMI-SVD 0.118, SGNS 0.118): functional_loss

### random, no relation: semantic_similarity (3)

- extraordinary / cruel (PPMI-SVD 0.362, SGNS 0.328): contextual_overlap
- completely / void (PPMI-SVD 0.291, SGNS 0.246): synonym
- mutualism / exploration (PPMI-SVD 0.031, SGNS 0.163): conceptual_distinction

### random, no relation: theoretical_concept (3)

- fitzgerald / subjectivity (PPMI-SVD 0.04, SGNS 0.134): literary-concept
- rumor / output (PPMI-SVD 0.001, SGNS 0.079): information_concept
- mutualism / exploration (PPMI-SVD 0.031, SGNS 0.163): biological_concept

### random, no relation: abbreviation_relation (2)

- med / lutheran (PPMI-SVD 0.018, SGNS 0.092): abbreviation_vs_derived
- domicile / cd (PPMI-SVD -0.04, SGNS 0.018): related_abbreviation

### random, no relation: descriptive_relation (2)

- mirror / smaller (PPMI-SVD 0.149, SGNS 0.091): comparative-attribute
- description / perpetrator (PPMI-SVD 0.011, SGNS 0.112): describes

### random, no relation: emotional_state (2)

- aroused / burr (PPMI-SVD 0.137, SGNS 0.161): irritation
- tate / sadness (PPMI-SVD 0.001, SGNS -0.033): emotion

### random, no relation: event_type (2)

- projected / docking (PPMI-SVD 0.148, SGNS 0.08): space_mission
- mutualism / exploration (PPMI-SVD 0.031, SGNS 0.163): human_activity

### random, no relation: figurative_use (2)

- pressure / ideology (PPMI-SVD 0.115, SGNS 0.198): metaphorical-extension
- divorce / grammatical (PPMI-SVD 0.082, SGNS 0.123): metaphorical_usage

### random, no relation: historical_association (2)

- privilege / engels (PPMI-SVD 0.276, SGNS 0.202): historical-association
- dynamics / vietnam (PPMI-SVD -0.028, SGNS 0.074): historical_link

### random, no relation: methodological_relation (2)

- grocery / allergy (PPMI-SVD 0.152, SGNS 0.276): dietary_management
- projected / docking (PPMI-SVD 0.148, SGNS 0.08): approach

### random, no relation: modifier_relation (2)

- fully / focus (PPMI-SVD 0.224, SGNS 0.145): adverb_modifier, degree_modifier
- completely / void (PPMI-SVD 0.291, SGNS 0.246): degree_emphasis

### random, no relation: pairing_relation (2)

- beheading / walking (PPMI-SVD 0.128, SGNS 0.265): gerund_pair
- supporting / excellent (PPMI-SVD 0.179, SGNS 0.226): coordinate

### random, no relation: process_relation (2)

- beheading / walking (PPMI-SVD 0.128, SGNS 0.265): locomotion_method
- grocery / allergy (PPMI-SVD 0.152, SGNS 0.276): label_checking

### random, no relation: semantic_opposition (2)

- disney / kantian (PPMI-SVD -0.015, SGNS 0.02): contrast
- shy / speedway (PPMI-SVD 0.029, SGNS 0.033): antonym, semantic_opposition

### random, no relation: semantic_unrelated (2)

- med / lutheran (PPMI-SVD 0.018, SGNS 0.092): unrelated_semantically
- rumor / output (PPMI-SVD 0.001, SGNS 0.079): unrelated_semantically

### random, no relation: terminology_type (2)

- shear / tennis (PPMI-SVD -0.015, SGNS 0.14): sports_term
- domicile / cd (PPMI-SVD -0.04, SGNS 0.018): administrative_term

### random, no relation: textual_reference (2)

- ladder / webster (PPMI-SVD 0.081, SGNS 0.182): lexical_reference
- proverbs / london (PPMI-SVD -0.039, SGNS 0.054): geographic_reference

### random, no relation: behavioral_trait (1)

- organizational / analytical (PPMI-SVD 0.394, SGNS 0.39): cognitive_style

### random, no relation: causal_relation (1)

- useless / stops (PPMI-SVD 0.118, SGNS 0.118): cause_effect

### random, no relation: collection_relation (1)

- proverbs / london (PPMI-SVD -0.039, SGNS 0.054): folklore_collection

### random, no relation: comparative_relation (1)

- divorce / grammatical (PPMI-SVD 0.082, SGNS 0.123): domain_disjoint

### random, no relation: competency_relation (1)

- organizational / analytical (PPMI-SVD 0.394, SGNS 0.39): business_skills

### random, no relation: component (1)

- timing / siege (PPMI-SVD 0.085, SGNS 0.153): critical-factor

### random, no relation: component_relation (1)

- timing / siege (PPMI-SVD 0.085, SGNS 0.153): tactical-element

### random, no relation: conceptual_category (1)

- freshness / remembering (PPMI-SVD 0.186, SGNS 0.222): abstract-concepts

### random, no relation: contextual_relation (1)

- supporting / excellent (PPMI-SVD 0.179, SGNS 0.226): contextual

### random, no relation: disciplinary_pairing (1)

- med / lutheran (PPMI-SVD 0.018, SGNS 0.092): both_professional_domains

### random, no relation: ecological_relation (1)

- mutualism / exploration (PPMI-SVD 0.031, SGNS 0.163): ecological_interaction

### random, no relation: encyclopedic_fact (1)

- ladder / webster (PPMI-SVD 0.081, SGNS 0.182): dictionary_entry

### random, no relation: event_classification (1)

- beheading / walking (PPMI-SVD 0.128, SGNS 0.265): action_category

### random, no relation: geopolitical_relation (1)

- dynamics / vietnam (PPMI-SVD -0.028, SGNS 0.074): geopolitical_relation

### random, no relation: goal_relation (1)

- projected / docking (PPMI-SVD 0.148, SGNS 0.08): target

### random, no relation: grammatical_category (1)

- extraordinary / cruel (PPMI-SVD 0.362, SGNS 0.328): adjective

### random, no relation: historical_figure (1)

- statesman / macbeth (PPMI-SVD 0.063, SGNS 0.119): historical-literary-figure

### random, no relation: legal_concept (1)

- domicile / cd (PPMI-SVD -0.04, SGNS 0.018): legal_concept

### random, no relation: legal_status (1)

- beheading / walking (PPMI-SVD 0.128, SGNS 0.265): historical_punishment

### random, no relation: morphological_comparison (1)

- med / lutheran (PPMI-SVD 0.018, SGNS 0.092): both_adjective_forms

### random, no relation: name_emotion_association (1)

- tate / sadness (PPMI-SVD 0.001, SGNS -0.033): name-emotion association

### random, no relation: narrative_technique (1)

- diminished / appropriation (PPMI-SVD 0.151, SGNS 0.17): critical_discourse

### random, no relation: natural_cycle (1)

- equinox / deterioration (PPMI-SVD 0.043, SGNS 0.094): natural_cycle

### random, no relation: occupies (1)

- soldier / fortress (PPMI-SVD 0.402, SGNS 0.386): occupies

### random, no relation: operational_phase (1)

- timing / siege (PPMI-SVD 0.085, SGNS 0.153): operational-phase

### random, no relation: origin_relation (1)

- proverbs / london (PPMI-SVD -0.039, SGNS 0.054): cultural_origin

### random, no relation: part_of_speech_difference (1)

- divorce / grammatical (PPMI-SVD 0.082, SGNS 0.123): part_of_speech_difference

### random, no relation: path_concept (1)

- projected / docking (PPMI-SVD 0.148, SGNS 0.08): trajectory

### random, no relation: person_person (1)

- monroe / cannon (PPMI-SVD 0.101, SGNS 0.324): romantic-partners

### random, no relation: phonetic_similarity (1)

- indirectly / debris (PPMI-SVD 0.166, SGNS 0.146): phonetic_similarity

### random, no relation: phrasal_verb_particle (1)

- reading / out (PPMI-SVD 0.102, SGNS 0.235): phrasal_verb_particle

### random, no relation: physical_attribute (1)

- mirror / smaller (PPMI-SVD 0.149, SGNS 0.091): size-property

### random, no relation: physiological_response (1)

- aroused / burr (PPMI-SVD 0.137, SGNS 0.161): stimulation

### random, no relation: political_leader (1)

- statesman / macbeth (PPMI-SVD 0.063, SGNS 0.119): political-leader, ruler

### random, no relation: process_result (1)

- useless / stops (PPMI-SVD 0.118, SGNS 0.118): state_change

### random, no relation: product_of (1)

- rumor / output (PPMI-SVD 0.001, SGNS 0.079): source_product

### random, no relation: proper_noun (1)

- tate / sadness (PPMI-SVD 0.001, SGNS -0.033): proper noun

### random, no relation: property_relation (1)

- supporting / excellent (PPMI-SVD 0.179, SGNS 0.226): attribute

### random, no relation: religious_organization (1)

- train / augustinian (PPMI-SVD 0.017, SGNS 0.053): religious_order

### random, no relation: ritual_relation (1)

- observance / hands (PPMI-SVD 0.074, SGNS 0.17): ceremonial_association, ritual_context

### random, no relation: scientific_relation (1)

- derived / fatty (PPMI-SVD 0.326, SGNS 0.166): biochemical_relation

### random, no relation: social_relation (1)

- pressure / ideology (PPMI-SVD 0.115, SGNS 0.198): social-influence

### random, no relation: social_role_pairing (1)

- monroe / cannon (PPMI-SVD 0.101, SGNS 0.324): married

### random, no relation: state-relation (1)

- fast / simultaneous (PPMI-SVD 0.41, SGNS 0.323): concurrent_state

### random, no relation: target_relation (1)

- soldier / fortress (PPMI-SVD 0.402, SGNS 0.386): defends

### random, no relation: temporal_aspect (1)

- fast / simultaneous (PPMI-SVD 0.41, SGNS 0.323): temporal_property

### random, no relation: temporal_comparison (1)

- fast / simultaneous (PPMI-SVD 0.41, SGNS 0.323): speed_vs_timing

### random, no relation: temporal_process (1)

- equinox / deterioration (PPMI-SVD 0.043, SGNS 0.094): temporal_change

### random, no relation: topic_relation (1)

- description / perpetrator (PPMI-SVD 0.011, SGNS 0.112): about

### random, no relation: word_pairing (1)

- organizational / analytical (PPMI-SVD 0.394, SGNS 0.39): adjective_pair

## random, any

| relation | pairs | share |
|---|---|---|
| none | 91 | 63.6% [55.9, 72.0] |
| associative_relation | 10 | 7.0% [2.8, 11.9] |
| semantic_opposition | 7 | 4.9% [1.4, 8.4] |
| collocation_relation | 6 | 4.2% [1.4, 7.7] |
| modifier_relation | 5 | 3.5% [0.7, 6.3] |
| contextual_domain | 4 | 2.8% [0.7, 6.3] |
| grammatical_relation | 3 | 2.1% [0.0, 4.9] |
| methodological_relation | 3 | 2.1% [0.0, 4.9] |
| process_relation | 3 | 2.1% [0.0, 4.9] |
| terminology_type | 3 | 2.1% [0.0, 4.9] |
| causal_relation | 2 | 1.4% [0.0, 3.5] |
| comparative_relation | 2 | 1.4% [0.0, 3.5] |
| connection_relation | 2 | 1.4% [0.0, 3.5] |
| disciplinary_domain | 2 | 1.4% [0.0, 3.5] |
| grammatical_category | 2 | 1.4% [0.0, 4.2] |
| historical_figure | 2 | 1.4% [0.0, 3.5] |
| no_relation | 2 | 1.4% [0.0, 3.5] |
| philosophical_concept | 2 | 1.4% [0.0, 3.5] |
| phonetic_similarity | 2 | 1.4% [0.0, 3.5] |
| temporal_stage | 2 | 1.4% [0.0, 3.5] |
| thematic_relation | 2 | 1.4% [0.0, 3.5] |
| abbreviation_relation | 1 | 0.7% [0.0, 2.1] |
| adverbial_relation | 1 | 0.7% [0.0, 2.1] |
| artistic_classification | 1 | 0.7% [0.0, 2.1] |
| conceptual_category | 1 | 0.7% [0.0, 2.1] |
| conflict_relation | 1 | 0.7% [0.0, 2.1] |
| contextual_relation | 1 | 0.7% [0.0, 2.1] |
| creative_product | 1 | 0.7% [0.0, 2.1] |
| creator-product_relation | 1 | 0.7% [0.0, 2.1] |
| cultural_movement | 1 | 0.7% [0.0, 2.1] |
| event_pairing | 1 | 0.7% [0.0, 2.1] |
| figurative_use | 1 | 0.7% [0.0, 2.8] |
| geographic_entity | 1 | 0.7% [0.0, 2.1] |
| geographic_location | 1 | 0.7% [0.0, 2.1] |
| geographical_pairing | 1 | 0.7% [0.0, 2.1] |
| grammatical_comparison | 1 | 0.7% [0.0, 2.1] |
| life_stage_relation | 1 | 0.7% [0.0, 2.1] |
| linguistic_device | 1 | 0.7% [0.0, 2.1] |
| location_relation | 1 | 0.7% [0.0, 2.1] |
| mathematical_operation | 1 | 0.7% [0.0, 2.1] |
| mathematical_process | 1 | 0.7% [0.0, 2.1] |
| measurement_relation | 1 | 0.7% [0.0, 2.1] |
| morphological_derivation | 1 | 0.7% [0.0, 2.1] |
| morphological_element | 1 | 0.7% [0.0, 2.1] |
| morphological_form | 1 | 0.7% [0.0, 2.1] |
| morphological_parallel | 1 | 0.7% [0.0, 2.1] |
| mythological_modern | 1 | 0.7% [0.0, 2.1] |
| naming_convention | 1 | 0.7% [0.0, 2.1] |
| naming_origin | 1 | 0.7% [0.0, 2.1] |
| natural_vs_artificial | 1 | 0.7% [0.0, 2.1] |
| numeral_equivalence | 1 | 0.7% [0.0, 2.1] |
| orthographic_similarity | 1 | 0.7% [0.0, 2.1] |
| part-whole_relation | 1 | 0.7% [0.0, 2.1] |
| penalty_context | 1 | 0.7% [0.0, 2.1] |
| philosophical_contrast | 1 | 0.7% [0.0, 2.1] |
| place_vs_action | 1 | 0.7% [0.0, 2.1] |
| polar_opposite | 1 | 0.7% [0.0, 2.1] |
| prerequisite | 1 | 0.7% [0.0, 2.1] |
| process_type | 1 | 0.7% [0.0, 2.1] |
| proper_noun_vs_common_noun | 1 | 0.7% [0.0, 2.1] |
| proper_noun_vs_verb | 1 | 0.7% [0.0, 2.1] |
| property_relation | 1 | 0.7% [0.0, 2.1] |
| protective_artificial | 1 | 0.7% [0.0, 2.1] |
| psychological_concept | 1 | 0.7% [0.0, 2.1] |
| quantitative_relation | 1 | 0.7% [0.0, 2.1] |
| semantic_similarity | 1 | 0.7% [0.0, 2.1] |
| semantic_unrelated | 1 | 0.7% [0.0, 2.1] |
| social_role_pairing | 1 | 0.7% [0.0, 2.1] |
| spatial_relation | 1 | 0.7% [0.0, 2.1] |
| statistical_relation | 1 | 0.7% [0.0, 2.1] |
| structural_analogy | 1 | 0.7% [0.0, 2.8] |
| structural_relation | 1 | 0.7% [0.0, 2.1] |
| symbolic_representation | 1 | 0.7% [0.0, 2.1] |
| technical_standard | 1 | 0.7% [0.0, 2.1] |
| temporal_aspect | 1 | 0.7% [0.0, 2.1] |
| textual_reference | 1 | 0.7% [0.0, 2.1] |
| theoretical_framework | 1 | 0.7% [0.0, 2.1] |
| verb-object_relation | 1 | 0.7% [0.0, 2.1] |

### random, any: none (91), first 40

- roth / bringing (PPMI-SVD 0.11, SGNS 0.144)
- rally / cable (PPMI-SVD -0.001, SGNS 0.188)
- basil / shanghai (PPMI-SVD 0.14, SGNS 0.158)
- primacy / eight (PPMI-SVD 0.001, SGNS 0.051)
- mayoral / convert (PPMI-SVD -0.076, SGNS -0.096)
- westernmost / reconstruct (PPMI-SVD 0.072, SGNS 0.22)
- thyroid / mag (PPMI-SVD 0.071, SGNS 0.221)
- oriole / each (PPMI-SVD 0.064, SGNS 0.179)
- staunchly / dos (PPMI-SVD -0.074, SGNS -0.047)
- switch / noted (PPMI-SVD 0.058, SGNS 0.101)
- monomer / strategy (PPMI-SVD -0.097, SGNS 0.094)
- swaziland / superintendent (PPMI-SVD 0.103, SGNS 0.048)
- subsurface / distinctively (PPMI-SVD 0.124, SGNS 0.027)
- colorful / cartoonist (PPMI-SVD 0.114, SGNS 0.215)
- amusing / adult (PPMI-SVD 0.159, SGNS 0.066)
- father / aa (PPMI-SVD -0.006, SGNS -0.022)
- translate / interrupt (PPMI-SVD 0.209, SGNS 0.226)
- precaution / misogyny (PPMI-SVD 0.32, SGNS 0.105)
- billiards / herbaceous (PPMI-SVD 0.091, SGNS 0.08)
- geology / indivisible (PPMI-SVD -0.039, SGNS 0.161)
- astrobiology / saxe (PPMI-SVD 0.027, SGNS -0.013)
- himmler / neuron (PPMI-SVD 0.015, SGNS 0.022)
- appellation / faulty (PPMI-SVD 0.215, SGNS 0.104)
- toll / predominant (PPMI-SVD -0.008, SGNS 0.101)
- arcade / reputation (PPMI-SVD -0.024, SGNS 0.068)
- invasion / lined (PPMI-SVD -0.029, SGNS 0.09)
- marrakesh / doric (PPMI-SVD 0.171, SGNS 0.142)
- dawson / helios (PPMI-SVD -0.006, SGNS -0.031)
- oppression / sacramento (PPMI-SVD -0.048, SGNS -0.098)
- bright / audit (PPMI-SVD 0.014, SGNS -0.01)
- experiential / prominence (PPMI-SVD 0.13, SGNS 0.141)
- correctness / peerage (PPMI-SVD -0.004, SGNS 0.027)
- seventies / eel (PPMI-SVD 0.112, SGNS 0.047)
- lebanon / royalty (PPMI-SVD -0.08, SGNS 0.141)
- bauhaus / leary (PPMI-SVD 0.188, SGNS 0.11)
- compensation / links (PPMI-SVD 0.014, SGNS 0.04)
- abdominal / favorable (PPMI-SVD -0.03, SGNS -0.009)
- montage / adversely (PPMI-SVD 0.036, SGNS 0.065)
- dressing / despair (PPMI-SVD 0.278, SGNS 0.289)
- elaborate / durango (PPMI-SVD -0.139, SGNS -0.132)

### random, any: associative_relation (10)

- collective / convenience (PPMI-SVD 0.201, SGNS 0.258): conceptual_association
- rehabilitation / visit (PPMI-SVD 0.197, SGNS 0.235): contextual-association
- marrakesh / symbolic (PPMI-SVD 0.011, SGNS 0.135): cultural_association
- passion / aspirin (PPMI-SVD 0.055, SGNS 0.051): weak_association
- milestone / girl (PPMI-SVD 0.01, SGNS 0.017): associated_with
- save / unfinished (PPMI-SVD 0.182, SGNS 0.291): contextual_association
- veterinary / improve (PPMI-SVD 0.248, SGNS 0.26): contextual_association
- gogh / recognise (PPMI-SVD -0.057, SGNS -0.026): associated_with
- figure / airlift (PPMI-SVD -0.023, SGNS -0.064): contextual_association, domain_overlap
- dm / hogan (PPMI-SVD 0.235, SGNS 0.064): low_association

### random, any: semantic_opposition (7)

- allied / unfavourable (PPMI-SVD 0.193, SGNS 0.205): antonym
- collagen / ives (PPMI-SVD 0.014, SGNS 0.046): lexical-mismatch
- intangible / harpoon (PPMI-SVD 0.048, SGNS -0.042): conceptual_opposition
- tentative / manichaeism (PPMI-SVD 0.151, SGNS 0.147): conceptual_opposite
- implicated / annihilated (PPMI-SVD 0.078, SGNS 0.196): semantic_contrast
- qualification / literal (PPMI-SVD 0.21, SGNS 0.158): contextual_opposition, semantic_contrast
- enzymatic / manufactured (PPMI-SVD 0.035, SGNS 0.246): antonym

### random, any: collocation_relation (6)

- collective / convenience (PPMI-SVD 0.201, SGNS 0.258): collocation
- implicated / annihilated (PPMI-SVD 0.078, SGNS 0.196): contextual_cooccurrence
- seeker / fijian (PPMI-SVD 0.05, SGNS 0.056): contextual_cooccurrence
- impress / wholly (PPMI-SVD 0.19, SGNS 0.087): collocation_potential
- strengthening / electronically (PPMI-SVD 0.074, SGNS 0.14): collocation_potential
- ideal / fellowship (PPMI-SVD 0.111, SGNS 0.151): collocation

### random, any: modifier_relation (5)

- seeker / fijian (PPMI-SVD 0.05, SGNS 0.056): geographic_modifier
- impress / wholly (PPMI-SVD 0.19, SGNS 0.087): adverb_modifies_verb, degree_modifier
- strengthening / electronically (PPMI-SVD 0.074, SGNS 0.14): adverbial_modifier
- qualification / literal (PPMI-SVD 0.21, SGNS 0.158): linguistic_modifier
- elimination / unbiased (PPMI-SVD 0.288, SGNS 0.262): modifies

### random, any: contextual_domain (4)

- unreleased / transcendence (PPMI-SVD -0.018, SGNS 0.048): artistic_context
- examination / sociological (PPMI-SVD 0.309, SGNS 0.282): academic_context
- distance / linearity (PPMI-SVD 0.056, SGNS 0.166): geometric-context
- deathbed / tubing (PPMI-SVD -0.068, SGNS -0.023): medical_context

### random, any: grammatical_relation (3)

- impress / wholly (PPMI-SVD 0.19, SGNS 0.087): syntactic_dependency
- examination / sociological (PPMI-SVD 0.309, SGNS 0.282): modifier_noun
- penal / handball (PPMI-SVD 0.126, SGNS 0.122): modifier_noun

### random, any: methodological_relation (3)

- skeleton / statement (PPMI-SVD 0.033, SGNS 0.156): framework-for
- baseline / sampling (PPMI-SVD 0.335, SGNS 0.347): data_collection_method, technical_procedure
- collecting / clash (PPMI-SVD 0.024, SGNS 0.002): gaming_mechanics

### random, any: process_relation (3)

- save / unfinished (PPMI-SVD 0.182, SGNS 0.291): computing_workflow
- conscript / fashioned (PPMI-SVD 0.145, SGNS 0.179): creation_process
- baseline / sampling (PPMI-SVD 0.335, SGNS 0.347): measurement_step

### random, any: terminology_type (3)

- collective / convenience (PPMI-SVD 0.201, SGNS 0.258): social_term
- el / madagascar (PPMI-SVD 0.032, SGNS 0.245): linguistic term
- penal / handball (PPMI-SVD 0.126, SGNS 0.122): sports_terminology

### random, any: causal_relation (2)

- scale / factorization (PPMI-SVD 0.078, SGNS 0.287): factor-related
- veterinary / improve (PPMI-SVD 0.248, SGNS 0.26): purpose_relationship

### random, any: comparative_relation (2)

- stylistic / benchmark (PPMI-SVD 0.286, SGNS 0.255): evaluation_criteria
- dm / hogan (PPMI-SVD 0.235, SGNS 0.064): domain_mismatch

### random, any: connection_relation (2)

- unreleased / transcendence (PPMI-SVD -0.018, SGNS 0.048): conceptual_link
- rematch / multiple (PPMI-SVD -0.047, SGNS 0.039): contextual_link

### random, any: disciplinary_domain (2)

- scripted / geographical (PPMI-SVD 0.048, SGNS 0.041): different-fields
- examination / sociological (PPMI-SVD 0.309, SGNS 0.282): field_of_study

### random, any: grammatical_category (2)

- el / madagascar (PPMI-SVD 0.032, SGNS 0.245): definite article
- actively / ha (PPMI-SVD 0.03, SGNS -0.05): different-word-class

### random, any: historical_figure (2)

- hook / huygens (PPMI-SVD 0.102, SGNS 0.077): contemporary_scientist, scientific_figure
- gogh / recognise (PPMI-SVD -0.057, SGNS -0.026): famous_artist

### random, any: no_relation (2)

- planck / thyroid (PPMI-SVD -0.032, SGNS 0.13): no-relation
- actively / ha (PPMI-SVD 0.03, SGNS -0.05): no-direct-relation

### random, any: philosophical_concept (2)

- tao / exceeding (PPMI-SVD 0.065, SGNS 0.073): philosophical concept, transcendence
- ideal / fellowship (PPMI-SVD 0.111, SGNS 0.151): philosophical_concept

### random, any: phonetic_similarity (2)

- meson / ellison (PPMI-SVD 0.095, SGNS 0.048): phonetic_similarity
- biochemist / brahman (PPMI-SVD -0.038, SGNS 0.11): phonetic_similarity

### random, any: temporal_stage (2)

- milestone / girl (PPMI-SVD 0.01, SGNS 0.017): developmental_stage
- ordovician / xxii (PPMI-SVD 0.057, SGNS 0.147): geological period

### random, any: thematic_relation (2)

- unreleased / transcendence (PPMI-SVD -0.018, SGNS 0.048): thematic_association
- ideal / fellowship (PPMI-SVD 0.111, SGNS 0.151): thematic_association

### random, any: abbreviation_relation (1)

- dm / hogan (PPMI-SVD 0.235, SGNS 0.064): acronym_vs_proper_noun

### random, any: adverbial_relation (1)

- strengthening / electronically (PPMI-SVD 0.074, SGNS 0.14): manner_relation

### random, any: artistic_classification (1)

- absolute / filmmaker (PPMI-SVD 0.054, SGNS 0.021): cinematic-genre

### random, any: conceptual_category (1)

- intangible / harpoon (PPMI-SVD 0.048, SGNS -0.042): abstract_concrete

### random, any: conflict_relation (1)

- hook / huygens (PPMI-SVD 0.102, SGNS 0.077): historical_rivalry

### random, any: contextual_relation (1)

- veterinary / improve (PPMI-SVD 0.248, SGNS 0.26): domain_action

### random, any: creative_product (1)

- gogh / recognise (PPMI-SVD -0.057, SGNS -0.026): artwork

### random, any: creator-product_relation (1)

- originator / broom (PPMI-SVD 0.199, SGNS 0.061): creator-product, inventor-invention, maker-made

### random, any: cultural_movement (1)

- absolute / filmmaker (PPMI-SVD 0.054, SGNS 0.021): art-movement

### random, any: event_pairing (1)

- collecting / clash (PPMI-SVD 0.024, SGNS 0.002): activity_pair

### random, any: figurative_use (1)

- skeleton / statement (PPMI-SVD 0.033, SGNS 0.156): metaphor

### random, any: geographic_entity (1)

- el / madagascar (PPMI-SVD 0.032, SGNS 0.245): geographic entity

### random, any: geographic_location (1)

- antarctic / syria (PPMI-SVD 0.004, SGNS 0.155): geographical_locations

### random, any: geographical_pairing (1)

- antarctic / syria (PPMI-SVD 0.004, SGNS 0.155): both_places

### random, any: grammatical_comparison (1)

- concealed / struggling (PPMI-SVD 0.234, SGNS 0.123): both_adjectives

### random, any: life_stage_relation (1)

- milestone / girl (PPMI-SVD 0.01, SGNS 0.017): gender_specific_milestone

### random, any: linguistic_device (1)

- rematch / multiple (PPMI-SVD -0.047, SGNS 0.039): repetition

### random, any: location_relation (1)

- deathbed / tubing (PPMI-SVD -0.068, SGNS -0.023): hospital_setting

### random, any: mathematical_operation (1)

- scale / factorization (PPMI-SVD 0.078, SGNS 0.287): mathematical-operation

### random, any: mathematical_process (1)

- scale / factorization (PPMI-SVD 0.078, SGNS 0.287): algebraic-process

### random, any: measurement_relation (1)

- stylistic / benchmark (PPMI-SVD 0.286, SGNS 0.255): assessment_metric

### random, any: morphological_derivation (1)

- transsexual / ism (PPMI-SVD 0.168, SGNS 0.09): suffixation, word_formation

### random, any: morphological_element (1)

- biochemist / brahman (PPMI-SVD -0.038, SGNS 0.11): word_structure

### random, any: morphological_form (1)

- scripted / geographical (PPMI-SVD 0.048, SGNS 0.041): adjective-form

### random, any: morphological_parallel (1)

- meson / ellison (PPMI-SVD 0.095, SGNS 0.048): suffix_match

### random, any: mythological_modern (1)

- aegis / android (PPMI-SVD 0.137, SGNS 0.13): mythological_modern

### random, any: naming_convention (1)

- ordovician / xxii (PPMI-SVD 0.057, SGNS 0.147): historical dating system

### random, any: naming_origin (1)

- aegis / android (PPMI-SVD 0.137, SGNS 0.13): greek_etymology

### random, any: natural_vs_artificial (1)

- enzymatic / manufactured (PPMI-SVD 0.035, SGNS 0.246): natural_vs_artificial

### random, any: numeral_equivalence (1)

- ordovician / xxii (PPMI-SVD 0.057, SGNS 0.147): roman numeral

### random, any: orthographic_similarity (1)

- collagen / ives (PPMI-SVD 0.014, SGNS 0.046): typo-likely

### random, any: part-whole_relation (1)

- penal / handball (PPMI-SVD 0.126, SGNS 0.122): compound_component

### random, any: penalty_context (1)

- penal / handball (PPMI-SVD 0.126, SGNS 0.122): penalty_context

### random, any: philosophical_contrast (1)

- tentative / manichaeism (PPMI-SVD 0.151, SGNS 0.147): philosophical_contrast

### random, any: place_vs_action (1)

- crete / redistribute (PPMI-SVD -0.029, SGNS 0.039): place_vs_action

### random, any: polar_opposite (1)

- allied / unfavourable (PPMI-SVD 0.193, SGNS 0.205): polar_opposite

### random, any: prerequisite (1)

- baseline / sampling (PPMI-SVD 0.335, SGNS 0.347): prerequisite

### random, any: process_type (1)

- enzymatic / manufactured (PPMI-SVD 0.035, SGNS 0.246): process_type

### random, any: proper_noun_vs_common_noun (1)

- meson / ellison (PPMI-SVD 0.095, SGNS 0.048): proper_noun_vs_common_noun

### random, any: proper_noun_vs_verb (1)

- crete / redistribute (PPMI-SVD -0.029, SGNS 0.039): proper_noun_vs_verb

### random, any: property_relation (1)

- elimination / unbiased (PPMI-SVD 0.288, SGNS 0.262): characteristic

### random, any: protective_artificial (1)

- aegis / android (PPMI-SVD 0.137, SGNS 0.13): protective_artificial

### random, any: psychological_concept (1)

- performance / conformity (PPMI-SVD 0.035, SGNS 0.144): psychological_concepts

### random, any: quantitative_relation (1)

- rematch / multiple (PPMI-SVD -0.047, SGNS 0.039): quantifier_association

### random, any: semantic_similarity (1)

- transposition / betrothal (PPMI-SVD 0.203, SGNS 0.02): conceptual_distinction

### random, any: semantic_unrelated (1)

- passion / aspirin (PPMI-SVD 0.055, SGNS 0.051): semantic_unrelated

### random, any: social_role_pairing (1)

- conscript / fashioned (PPMI-SVD 0.145, SGNS 0.179): military_civilian_contrast

### random, any: spatial_relation (1)

- distance / linearity (PPMI-SVD 0.056, SGNS 0.166): measured-along

### random, any: statistical_relation (1)

- performance / conformity (PPMI-SVD 0.035, SGNS 0.144): behavioral_correlation

### random, any: structural_analogy (1)

- skeleton / statement (PPMI-SVD 0.033, SGNS 0.156): structural-analogy

### random, any: structural_relation (1)

- implicated / annihilated (PPMI-SVD 0.078, SGNS 0.196): grammatical_parallel

### random, any: symbolic_representation (1)

- marrakesh / symbolic (PPMI-SVD 0.011, SGNS 0.135): symbolic_reference

### random, any: technical_standard (1)

- stylistic / benchmark (PPMI-SVD 0.286, SGNS 0.255): quality_standard

### random, any: temporal_aspect (1)

- ordovician / xxii (PPMI-SVD 0.057, SGNS 0.147): era notation

### random, any: textual_reference (1)

- seeker / fijian (PPMI-SVD 0.05, SGNS 0.056): cultural_reference

### random, any: theoretical_framework (1)

- tao / exceeding (PPMI-SVD 0.065, SGNS 0.073): metaphysical relation

### random, any: verb-object_relation (1)

- originator / broom (PPMI-SVD 0.199, SGNS 0.061): agent-object
