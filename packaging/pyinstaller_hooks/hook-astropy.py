from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata


ASTROPY_RUNTIME_MODULES = (
    "astropy",
    "astropy.config",
    "astropy.constants",
    "astropy.coordinates",
    "astropy.io.fits",
    "astropy.time",
    "astropy.units",
    "astropy.utils",
    "astropy.wcs",
)


def _runtime_submodule(name: str) -> bool:
    excluded_parts = (".tests", ".visualization", ".samp")
    return not any(part in name for part in excluded_parts)


datas = collect_data_files("astropy")
datas += copy_metadata("astropy")
datas += copy_metadata("numpy")
for path, target in collect_data_files("astropy", include_py_files=True):
    if path.endswith(("_parsetab.py", "_lextab.py")):
        datas.append((path, target))

hiddenimports = [
    "astropy.tests.runner",
    "numpy.lib.recfunctions",
]
for module_name in ASTROPY_RUNTIME_MODULES:
    hiddenimports += collect_submodules(
        module_name,
        on_error="ignore",
        filter=lambda name: _runtime_submodule(name),
    )
