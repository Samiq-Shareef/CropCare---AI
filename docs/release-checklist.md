# v1.0 release preparation

## What users will see

- Session analytics by predicted crop and label source.
- A separate count for manually selected demo labels.
- Mean AI confidence with the number of valid model-labelled scores behind it.
- A filtered CSV export containing analysis metadata.

## M4 branch verification

- Six automated checks passed on Python 3.11, including Streamlit reruns, both language settings, filtered export data and history reset.
- A local Chrome smoke test exercised a corrupt upload, real inference on a synthetic PNG, a manual demo selection, CSV download and the Kannada view.
- The M3 validation and persistence branches still need to be integrated and tested with this change.

## Before tagging

- [ ] Review the pull requests for [validation](https://github.com/leelaprasadkr/CropCare---AI/issues/1), [persistent records](https://github.com/leelaprasadkr/CropCare---AI/issues/3), and [analytics](https://github.com/leelaprasadkr/CropCare---AI/issues/2). Each PR needs its own test evidence and a genuine peer review.
- [ ] Confirm whether the persistence PR changes the source labels or record schema. Adapt the analytics input to match and verify manual choices are still excluded from the model confidence average.
- [ ] Run the full test suite from a clean checkout. Exercise one valid leaf, one corrupt upload, and one manual demo label. Confirm the expected history counts and check both language settings.
- [ ] Verify record reload behavior after restart and confirm one user cannot see another user's records. Check that declined uploads create no history or stored records.
- [ ] Download a filtered CSV and open it to confirm it matches the visible filters.
- [ ] Verify the deployed app loads the intended validator, disease model and class map. Update the screenshots and milestone evidence if the merged UI changes.
- [ ] After peer review and successful integration, publish v1.0 from the verified main commit with the test results and known limitations.

## AI-use declaration

OpenAI Codex assisted with the M4 implementation, tests, documentation, and verification. Test results should be attributed to the environment and commands that produced them. A teammate should record their own review in the pull request.
