# Regression tests

Goldens-based regression tests for `text_metrics.no_palavras_metrics`. Each
input text under `inputs/` is paired (by filename stem) with a JSON golden
under `goldens/`. The test fails when computed metrics drift from the golden
beyond a small float tolerance.

## Requirements

- Docker, with the `cohmetrix:noble` image available locally.
- A running Postgres container exposing the cohmetrix lexical data, linked
  into the test container as `pgs_cohmetrix`. By default the host container
  is also named `pgs_cohmetrix`; override with `--pgs-container NAME`.

## Run the tests

```sh
tests/run_tests.sh                       # uses pgs_cohmetrix
tests/run_tests.sh test --pgs-container my_pgs
tests/run_tests.sh test -- -k cartomante # extra pytest args after `--`
```

## Add a new input

1. Drop a UTF-8 `.txt` file in `tests/inputs/`, e.g. `tests/inputs/foo.txt`.
2. Generate its golden:
   ```sh
   tests/run_tests.sh update foo
   ```
   (No stem regenerates all goldens.)
3. Commit `tests/inputs/foo.txt` and `tests/goldens/foo.json` together.

## Interpreting failures

A failing test prints one line per drifted metric:

```
mean_noun_phrase: golden=2.500000 actual=2.428571 delta=-7.143e-02
```

Tolerance lives in `conftest.py` (`RTOL = 1e-6`, `ATOL = 1e-9`). If a change
is intentional (e.g. an algorithm fix), regenerate the affected goldens with
`tests/run_tests.sh update <stem>` and commit the updated JSON.

## Layout

```
tests/
  conftest.py           # paths, tolerance, compute/compare helpers
  test_regression.py    # parametrized over inputs/*.txt
  update_goldens.py     # CLI to (re)generate goldens
  run_tests.sh          # docker entry point
  inputs/               # input texts (one .txt per case)
  goldens/              # JSON goldens, one per input by stem
```

## Validation of the corrected results

The baseline is `5416e43`. For each of the 12 texts with an input file,
the baseline matched all 152 saved values. We reran the same inputs at
each stage and changed only the 336 values with an identified cause.
The independent calculations used the same models, lexical resources
and linguistic annotations. All 1,824 calculations agreed with the
public scores within the error from rounding to five decimal places.
The suite's regression tolerances above have not changed.

| Revision | Affected cells at that step | Explanation |
| --- | ---: | --- |
| `9350f4d` | 44 | brWaC aggregation, case and conjunction boundaries |
| `a94401d` | 1 | DELAF gender and number in anaphora |
| `2d7dbcc` | 33 | Content word proportions per sentence |
| `2ee5dfc` | 247 | Lexical choices, word lists, senses and psycholinguistic scales |
| `83e03e5` | 12 | Clitics, demonstratives and LSA pair population |
| `420125b` | 3 | Preserving tokenization in LXParser |

Four `hypernyms_verbs` cells changed at two steps, giving 340 step
changes and 336 distinct changes. None of the other steps, through
`a60531f`, changed the fixture scores. The unpaired
`goldens/juridico_abstrato.json` is preserved as received. It cannot
be validated without the missing input.

The separate [controlled FLAT cases](flat_controls.json) cover the other
48 columns. Their expected counts are independent of the current parser
response. The suite exercises three field separators and both forms of
sentence termination. It does not need access to PALAVRAS.

The numerical tests in [test_lsa_precision.py](test_lsa_precision.py)
cover two near-dependent sentence vectors whose exact span is a plane.
They check the cosine for a vector in that plane and for a vector outside
it, using both single- and double-precision inputs. The history-length
boundary is covered separately in [test_lsa_boundaries.py](test_lsa_boundaries.py).

### Dale-Chall V1-O

[Issue #122](https://github.com/galdutro13/nilcmetrix/issues/122#issuecomment-8165159750)
adds 24 spelling pairs to the local lookup in `dalechall_adapted`.
Only two of the 1,824 reference values change relative to `784e77d`.

| Input | Newly recognized form | Unknown words / total | V1 | V1-O |
| --- | --- | --- | ---: | ---: |
| `bone_uniforme` | ideia | 19 → 18 / 95 | 7.97250 | 7.80629 |
| `cartomante_enredo` | tranquilo | 64 → 63 / 240 | 8.69745 | 8.63166 |

Both remain above 5% unknown words. Each unrounded score drops by
`15.79 / total_words`. The fixtures retain five decimal places.
See [the lexical tests](test_lexical_rules.py) for the spelling pairs,
lemma lookup, threshold, and isolation from other Biderman consumers.
