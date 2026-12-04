# Contributing to Axis Engineering

Axis Engineering is designed to be cross-platform and domain-agnostic.
Currently, the experimental evidence in `experiment-results.md` is weighted heavily
toward Salesforce and Azure environments.

We actively welcome contributions that test the methodology in other domains, particularly:

- Frontend frameworks (React, Vue, etc.)
- Data engineering and pipelines (Spark, Airflow, dbt)
- Mobile development (iOS, Android, React Native)
- Systems programming (Rust, Go, C++)
- DevOps and Infrastructure as Code

## How to Contribute an Experiment

If you have run an Axis Engineering Two-Pass Review or a Triangle Protocol
experiment, you can submit your results via a Pull Request.

### 1. Run the Experiment

Run your selected protocol against a piece of code or a design document.

**Important:** Please ensure that any code or designs you use are either
public/open-source or that you have heavily redacted any proprietary or
confidential information before submission.

### 2. Format the Output

Follow the structure of existing applications in `experiment-results.md`.
Include the **Scoring Rubric** at the bottom of your submission to ensure standardisation:

```markdown
### Review Rubric & Metrics
- **P0 / P1 count:** [Number of critical and high findings]
- **Rediscovery %:** [Overlap with previous/baseline runs]
- **Model used:** [exact model name and version, as the tool reports it]
- **Elapsed time:** [recorded by the orchestrator, e.g. 3 minutes; "not recorded" if not measured]
- **Cost / tokens:** [recorded by the orchestrator, e.g. ~120k tokens; "not recorded" if not measured]
```

Elapsed time and token cost are recorded by the orchestrator (you, or the tool that launches the agents). Do not ask the agent for them: an agent's own report of a quantity is not trusted.

### 3. Submit a Pull Request

Add your writeup to `experiment-results.md` (incrementing the Application number)
and, if you wish to share them, commit your raw, redacted AI outputs under
`axis/runs/<YYYY-MM-DD>-<subject>-<protocol>/` (see `two-pass-strategy.md`'s "Output
Structure" section) rather than `testing/` — that directory is gitignored (local-only
example outputs) and anything placed there won't reach your PR.

Submit your PR against the `main` branch.

**Maintainer note:** the "Public Redaction Scan" check needs a `REDACTION_TERMS` Actions secret in this repository (one term per line), and it fails if the secret is not set. Pull requests from forks cannot read secrets, so they are not scanned; the maintainer checks them before merge.

By contributing, you agree that your contributions will be licensed under the project's [CC BY 4.0](LICENSE) license.
