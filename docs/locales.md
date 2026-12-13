# User interface translations on Windows and macOS

ASTROLoger loads desktop application translations from the following folder.
On Windows, paste this path into File Explorer:

```text
%LOCALAPPDATA%\ASTROLoger\locales\
```

On macOS, use:

```text
~/Library/Application Support/ASTROLoger/locales/
```

The first launch creates the folder and copies `en.json` there if it is missing.
English is the default language on both platforms. Other languages must be added
to this folder manually.
Existing files are left untouched, so translations remain available across app
reinstalls and updates.

To add a translation, create a UTF-8 JSON file named with its locale code, such
as `de.json`. Use `frontend/src/locales/en.json` as the structure and key
reference. The file must contain a JSON object. Add its display name under the
`locale` section, for example:

```json
{
  "locale": {
    "de": "Deutsch"
  }
}
```

Missing keys use English fallback text. Restart ASTROLoger after adding or
editing a locale file. This folder currently applies to the main application;
plugins may keep their own translations.
