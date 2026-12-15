# Python Template

A Python project template to save you time and energy.

[![Licence](https://img.shields.io/github/license/justintime50/python-template)](LICENSE)

Python projects take a long time to setup with all the various files, the virtual environment, and keeping things uniform across projects. With this Python template, you can quickly setup boilerplate code and miscellaneous items for your Python project saving you time and energy so you can get back to coding.

## Install

Install [Copier](https://copier.readthedocs.io), then generate a project from this template:

```bash
uvx copier copy gh:Justintime50/python-template path/to/new-project
```

Copier asks a few questions (project name, GitHub username, description, minimum Python version and whether to publish to PyPI) and records the answers in `.copier-answers.yml` so the project can be updated later.

## Usage

### File configuration

1. Configure the `pyproject.toml` file
1. Configure the `justfile` targets
1. Update the name in the `LICENSE` or swap it out entirely
1. Configure the `.github/workflows/build.yml` file
1. Update the `CHANGELOG.md` with your own info
1. Rename other files/folders as needed and configure their content

### GitHub configuration

1. Configure a PyPI Trusted Publisher for your project pointing to `.github/workflows/pypi.yml` (no environment required) so automated releases publish from GitHub Actions via OIDC

### Update a project

Pull the latest template changes into a project generated from it:

```bash
uvx copier update
```

### Sync the fleet

Open one draft PR per repo to sync it with the latest template (a dry run that prints the diffs unless `--apply` is passed). Repos must already have a `.copier-answers.yml`:

```bash
# All active Python repos
python3 scripts/sync_fleet.py

# Specific repos, opening the PRs
python3 scripts/sync_fleet.py woodchips pretty-tables --apply
```

## Attribution

* Watch [the video](https://youtu.be/ZMfcl3CnRhA) where I built this template.
