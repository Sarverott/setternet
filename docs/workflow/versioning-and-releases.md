# Versioning and releases

## Where the version lives

`versioning.numbers` in `.github/bos.json`, e.g. `[0, 1, 0]`, is the source (decision Q6).
The same version is written in `pyproject.toml`, `uv.lock`, `package.json`,
`src/seiaic-techlab/seiaic_techlab/__init__.py` and `Cargo.toml`; `CMakeLists.txt` reads
bos.json itself. `task version` shows them all and fails when they differ;
`task check` runs it before every commit.

## What moves it (decision Q7)

| Event | Number | On |
| ----- | ------ | -- |
| a pull request merged into `development` | patch, `0.1.0` to `0.1.1` | `development` |
| a pull request merged into `master` | minor, `0.1.x` to `0.2.0` | `master`, then `master` is merged back into `development` |
| a GitHub milestone closed | major, `0.x` to `1.0.0` | `development` |

Nobody bumps by hand on a member's branch. `.github/workflows/bump.yml` does it with
commitizen (provider `bos`, `src/seiaic-techlab/seiaic_techlab/_cz.py`): the numbers in bos.json first, then
every other file, `CHANGELOG.md` from the conventional commits, and the tag `v<version>`.
By hand, when needed: `task bump -- --increment PATCH --dry-run`, or the workflow's
"Run workflow" button.

## How a release is made

Every bump is pushed to the branch `releasing`, and `.github/workflows/release.yml` makes
the GitHub release of its tag, with its section of `CHANGELOG.md` as notes. Patch
versions are pre-releases; minor and major ones are full releases. A person pushing to
`releasing` starts the same workflow.

While `.github/RELEASE_NOTICE.md` exists, every release starts with it: today the
warning that the project is an early, unsecured prototype. Its `@TAG@` becomes the
release's tag, so its links show that release's files. Deleting the file ends it.

When `master` moved while `development` got patches, merging `master` back may conflict
on the version lines; the workflow then opens a pull request for a person, who keeps the
higher numbers.
