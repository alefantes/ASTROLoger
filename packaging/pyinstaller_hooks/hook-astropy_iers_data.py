from PyInstaller.utils.hooks import collect_data_files, copy_metadata


datas = collect_data_files("astropy_iers_data")
datas += copy_metadata("astropy-iers-data")

