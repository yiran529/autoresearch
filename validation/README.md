# Validation subproject

greedylore-validation is an independent Git repository mounted here as a submodule.
Develop and commit validation changes inside that directory. Commit the submodule
reference in CORAL when adopting a new validation revision.

The standalone remote is hosted on the experiment server:
ssh://wyr@219.146.211.36:3673/home/wyr/git/greedylore-validation.git

Clone CORAL with --recurse-submodules. SSH access to the experiment server is
required to fetch this submodule. This server checkout uses a local path override
for the same bare repository.

The legacy /home/wyr/greedylore-validation path is a symlink to this submodule.
Historical runs, diagnostics outputs, caches and locks remain on disk and are
excluded from source control. New clones contain code, fixed method snapshots,
recipes, campaign definitions and CPU-only tests.

Run validation checks from the submodule:
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v

When updating:
1. Commit and push validation to its remote.
2. In CORAL, stage validation/greedylore-validation and commit its revision change.

A fresh submodule checkout may have detached HEAD. Switch to a working branch
before developing. The experiment-server worktree uses main.

