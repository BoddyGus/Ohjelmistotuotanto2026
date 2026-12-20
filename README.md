# Mini project 2026

[![CI](https://github.com/BoddyGus/Ohjelmistotuotanto2026/actions/workflows/ci.yaml/badge.svg)](https://github.com/BoddyGus/Ohjelmistotuotanto2026/actions/workflows/ci.yaml)
[![codecov](https://codecov.io/gh/BoddyGus/Ohjelmistotuotanto2026/graph/badge.svg)](https://codecov.io/gh/BoddyGus/Ohjelmistotuotanto2026)

## Group rules
See our [group rules](grouprules.md)

## Product backlog

[Product backlog](https://github.com/users/BoddyGus/projects/4)

## Sprint 1 backlog

[Sprint 1 backlog](https://github.com/users/BoddyGus/projects/4/views/3)

## Sprint 2 backlog  

[Sprint 2 backlog](https://github.com/users/BoddyGus/projects/4/views/4)   

## Sprint 3 backlog

[Sprint 3 backlog](https://github.com/users/BoddyGus/projects/4/views/5)

## Report
[Final report (raportti.md)](https://github.com/BoddyGus/Ohjelmistotuotanto2026/blob/main/raportti.md)

## Unit test coverage

The Codecov badge above shows the latest unit test coverage. Coverage is limited to application, entity, validation, repository, service, and utility modules suitable for unit testing. The [latest GitHub Actions run](https://github.com/BoddyGus/Ohjelmistotuotanto2026/actions/workflows/ci.yaml) also publishes an HTML report as the `unit-test-coverage-report` artifact. Configure the repository's `CODECOV_TOKEN` Actions secret to enable Codecov uploads.

## BibTeX export

On the reference list, choose which references to export and review the live BibTeX preview. All visible references are selected by default; use Select all or Clear all to update the selection. The downloaded file contains the references shown in the preview.

## DoD

A task is complete when:

- the functionality has been implemented
- all tests pass
- GitHub Actions completes successfully
- the change has been reviewed
- the pull request has been merged into the `main` branch

## OKD
Link to the application:
https://route-ohjelmistotuotanto-lahiopetus-2026-18.ext.okd-cs-test-0.k8s.cs.helsinki.fi

## Local setup

Create a `.env` file in the project root:
```env
DATABASE_URL=sqlite:///test.db
SECRET_KEY=dev-secret
TEST_ENV=true
```

Then run:
```bash
cd Ohjelmistotuotanto2026
uv sync
uv run python src/index.py
```

The app creates any missing schema tables at startup without deleting existing data.
Finally open: http://localhost:5001
