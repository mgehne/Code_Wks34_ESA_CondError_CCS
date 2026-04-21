"""
Compute the daily, lead-time dependent climatology for given variable in the ecmf s2s forecasts.
"""
import numpy as np
import xarray as xr
import datetime
from scipy.interpolate import CubicSpline

import tools as tls

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name
"""

var = 'prate'  # ustar.sfc, air.2m, uwnd.10m, vwind.10m, prate, hgt500, uwnd200, vwnd200
lev = ''

path = '/data/mgehne/S2S/MAPP/data/'

# read in raw climatology from file
filevar = var+'.'+lev
if lev in ['200','500']:
    filevar=var+lev
if lev=='':
    filevar=var    

ds = xr.open_dataset(path+'Clim_'+filevar+'_ERA5.nc')
ClimA = ds[var]

print(ClimA)

# compute smooth climatology (mean and first 3 harmonics of the seasonal cycle)
cfft = np.fft.rfft(ClimA, axis=0)
cfft[4::,:,:] = 0
ClimA.values = np.fft.irfft(cfft, axis=0, n=366)

print(ClimA)

# save spectra in netcdf file
print('saving climatology')
fileout = 'ClimSmooth_'+filevar+'_ERA5.nc'
print('saving climatology to file: '+path+fileout)
ds = xr.Dataset({var: ClimA})
ds.to_netcdf(path+fileout)
ds.close()