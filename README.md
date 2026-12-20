# ISO 27001 Risk Management

A portfolio demonstration that calculates inherent and residual information security risk and generates a prioritized CSV register. Requires Python 3.11 or later.

```shell
python risk_register.py sample/risks.csv risk-register.csv
```

Each row names an asset, a scenario, a risk owner, a treatment choice, a review date, and likelihood and impact estimates before and after treatment. This demo uses an illustrative 1–5 scale and multiplies likelihood by impact. It sorts by residual score, then inherent score, then ID. Organizational risk acceptance criteria and treatment approvals belong in the organization’s own ISMS.

## Run the tests

```shell
python -m unittest -v
```

The test suite checks score boundaries, sample order and scores, duplicate IDs, and the CLI's output and overwrite behavior. GitHub Actions runs the tests and the sample command on Python 3.11.
