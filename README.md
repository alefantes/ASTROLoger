# ASTROLoger

ASTROLoger is source-available under the ASTROLoger Personal Noncommercial
Source-Available License 1.4.

The public license permits a natural person to view the source code and run or
privately modify ASTROLoger solely for free personal, private, household, or
hobby noncommercial use.

No rights are granted to a company, employer, client, nonprofit, educational
or research institution, government body, or other legal entity without
separate written permission. Commercial and organizational use are prohibited.

Distribution of modified or unmodified copies, public or private hosting,
releases, installers, containers, derivative products, and independent
modified versions is not permitted without separate written permission.

GitHub may separately permit users to view and fork the public repository
through its platform. Under the project license, a natural person may modify,
build, and test code in a public GitHub fork only to prepare and submit a pull
request. No contribution, module, or plugin becomes part of the official
project without approval from Alefantes.

## Installation from source

Install Python **3.13.12** from the [official release page](https://www.python.org/downloads/release/python-31312/)
and Node.js **22.12 or newer** with npm. The project scripts require this exact Python version.
Run the commands below from the repository root; the virtual environment will
be created in `venv/`. Replace the `cd` path if your clone is elsewhere. You
do not need to activate the virtual environment.

### Windows (PowerShell)

```powershell
cd 'D:\Project Astrologer\ASTROLoger'
py -3.13 --version
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
& .\scripts\win\install_release_windows_deps.bat
.\venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend ci
```

Check that `py -3.13 --version` prints `Python 3.13.12`. The Windows script
installs the locked backend dependencies without `uvloop`, which does not
support Windows, and installs the release build tool.

### macOS (Terminal)

```bash
cd /path/to/ASTROLoger
python3.13 --version
python3.13 -m venv venv
./venv/bin/python -m pip install --upgrade pip
bash scripts/mac/install_release_macos_deps.sh
./venv/bin/python -m pip check
npm --prefix frontend ci
```

Check that `python3.13 --version` prints `Python 3.13.12`. The macOS script
installs the locked backend dependencies and the release build tool. The npm
command installs the frontend dependencies from `frontend/package-lock.json`.

## Commercial and Other Licensing

Commercial use, organizational use, commercial distribution, hosting, resale,
integration into products or services, and other licensing scenarios require
separate written permission from Alefantes.

For licensing requests, contact the project owner through GitHub:

- https://github.com/alefantes
- https://github.com/alefantes/ASTROLoger

## Contributions

Contributions are accepted only under the ASTROLoger Contributor License
Agreement version 1.3 and only from a natural person who personally owns the
original submitted material. Contributions owned or controlled by a company,
employer, client, organization, institution, government body, or other legal
entity are not accepted. An accepted contribution, including the original
code of a plugin or module, may be used, modified, commercialized,
sublicensed, and relicensed by the project owner without further approval from
its contributor or the community. Backend runtimes, frontend frameworks,
libraries, packages, fonts, build tools, data sources, services, and vendor
components remain under their own licenses and are not relicensed through the
CLA.

The project owner may publish future ASTROLoger versions under different or
additional licenses. A new license does not retroactively revoke a license
already granted for an earlier copy.

## Third-Party Software and Services

Third-party software, dependencies, plugins, data, catalogs, APIs, tile
providers, network resources, and other external services remain under their
own licenses, terms, notices, and policies. All applicable third-party rights,
restrictions, attribution requirements, and service terms must be respected.
The project license grants no rights in those third-party items or services.

Any third-party warranty, obligation, or liability exists only as stated in
applicable third-party terms or required by law. To the maximum extent
permitted by applicable law, Alefantes assumes none of them and is not
responsible or liable for third-party content, availability, accuracy,
security, compatibility, legality, defects, failures, changes,
discontinuation, data loss, service interruption, or other resulting loss or
damage. Their use is at the user's own risk.

See:

- `Licenses/LICENSE` for the public license;
- `Licenses/NOTICE` for required notices and attribution;
- `Licenses/THIRD_PARTY_NOTICES.md` for third-party components and data;
- `Licenses/CONTRIBUTING.md` and `Licenses/CONTRIBUTOR_LICENSE_AGREEMENT.md` before submitting a
  contribution.

## Russian Translations

Russian versions are available in `README_RU.md`, `Licenses/LICENSE_RU`,
`Licenses/NOTICE_RU`, `Licenses/THIRD_PARTY_NOTICES_RU.md`,
`Licenses/CONTRIBUTING_RU.md`, `Licenses/CONTRIBUTOR_LICENSE_AGREEMENT_RU.md`,
`.github/PULL_REQUEST_TEMPLATE_RU.md`, `docs/licensing_plan_RU.md`, and the
`plugins/*_RU.md` documents. If there is any discrepancy, ambiguity, or
conflict between language versions, the Russian text controls.

This licensing information is not legal advice.
