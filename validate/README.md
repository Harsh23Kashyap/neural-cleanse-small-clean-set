# validate

Written separately from src/ and scripts/ and imports neither (numpy and the standard library only).

- validate_extension.py: recomputes the ratios, median, sign count, 6-label MAD test, verdict, PNG L1 norms and trigger-box shares from results/extension-amend-1/, checks the receipts and both seals, and plants 10 corruptions that must be rejected. Writes results/extension-validation.json and refuses to overwrite it.
- compare_rerun.py: compares results/rerun-1/ with attempt 2 under the protocol's rerun rule (each norm within 2%, verdict exact). Writes results/rerun.json and refuses to overwrite it.

To check the saved outputs again without writing a record, see "How to run" in the package README.
