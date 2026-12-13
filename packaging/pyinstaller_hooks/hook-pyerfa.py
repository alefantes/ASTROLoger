from PyInstaller.utils.hooks import collect_dynamic_libs, copy_metadata


binaries = collect_dynamic_libs("erfa")
datas = copy_metadata("pyerfa")

