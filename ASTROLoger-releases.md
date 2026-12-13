# ASTROLoger Releases Repository

## Purpose

An `astrologer-releases` repository can be used as an official release channel
for ASTROLoger binary artifacts.

The main `ASTROLoger` repository remains the source repository. The releases
repository should store release artifacts and release metadata, not become a
second source tree or an independent fork.

## Recommended Contents

The releases repository may contain:

- installers;
- zipped application bundles;
- DMG / EXE / archive artifacts;
- checksums;
- release notes;
- license and notice files copied from the matching ASTROLoger release.

Each release should include:

- `Licenses/LICENSE.md`;
- `Licenses/LICENSE_RU.md`;
- `Licenses/NOTICE.md`;
- `Licenses/NOTICE_RU.md`;
- `Licenses/THIRD_PARTY_NOTICES.md`;
- `Licenses/THIRD_PARTY_NOTICES_RU.md`;
- checksums for distributed artifacts.

## Suggested README Wording

```text
Official binary releases for ASTROLoger.

Source code:
https://github.com/alefantes/ASTROLoger

ASTROLoger original project materials are distributed under the ASTROLoger
Personal Noncommercial Source-Available License unless a file, dependency,
asset, data set, or separate written agreement states different terms.

Third-party components, dependencies, data, APIs, tile providers, network
resources, and external services remain governed by their own licenses, terms,
notices, and policies.
```

## License Logic

The current ASTROLoger license allows the owner to designate another official
repository in writing.

Publishing `astrologer-releases` as an official release repository is therefore
consistent with the project license if the repository clearly states that it is
an official binary release channel for ASTROLoger.

The releases repository should not imply that third parties may create their own
public releases. The public project license still does not allow independent
user-created releases, installers, archives, containers, hosted deployments, or
modified versions without prior written permission.

## What Not To Do

Do not use the releases repository as:

- a mirror source repository;
- a separate project structure;
- a fork with different licensing;
- a place for modified source trees;
- an independent distribution channel detached from the main ASTROLoger source
  repository.

## Light Pollution Data

Do not include `backend/data/lightpollution.tif` in release artifacts unless the
exact EOG / VIIRS product, version, and redistribution terms are confirmed for
that release.

The current release packaging can reference a user-provided local
`lightpollution.tif`, but the GeoTIFF itself should remain outside the release
unless reviewed separately.

## Third-Party Notices

If a release includes bundled Python or JavaScript dependencies, keep the
matching third-party notices and license files with the release.

When Python or JavaScript dependencies change, update both notice files in the
main project before publishing a release:

- `Licenses/THIRD_PARTY_NOTICES.md`;
- `Licenses/THIRD_PARTY_NOTICES_RU.md`.

## Recommended Release Repository Shape

Prefer a minimal structure:

```text
README.md
releases/
  vX.Y.Z/
    ASTROLoger-...
    checksums.txt
    release-notes.md
    Licenses/
```

This keeps the release channel clear and avoids creating a second ASTROLoger
project layout.
