# skill-eval matrix

Latest **reportable** run per series (actual model × effort × target × k), derived from the committed `run.json` records. A run that recorded no actual model or effort is `unknown`: it belongs to no series and is never a baseline. Absolute pass rates compare only *within* a model/target; the cross-series comparable metric is **lift over the run's own bare baseline**.

| actual model | effort | requested | target | k | run | tasks | skill % | bare % | lift (pp) | mean Hake |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| unknown | unknown | sonnet | cloud | 3 | `20260804T093635Z-5183` | 30 | 88% | 88% | +0.0 | -0.23 |
