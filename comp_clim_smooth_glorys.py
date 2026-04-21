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

var = 'mlotst'  # mlotst, thetao, zos, ssu, ssv

path = '/data/mgehne/S2S/MAPP/data/'

# read in raw climatology from file
filevar=var 
if var=='thetao':
    filevar='sst'   

# ds = xr.open_dataset(path+'Clim_'+filevar+'_GLORYS.nc')
# ClimA = ds[var]
ds = xr.open_dataset(path+'Clim_'+filevar+'_GLORYS_update.nc')
ClimA = ds['mld']

print(ClimA)

# compute smooth climatology (mean and first 3 harmonics of the seasonal cycle)
cfft = np.fft.rfft(ClimA, axis=0)
if var in ['mlotst', 'zos', 'ssu', 'ssv']:
    cfft[4::,:,:] = 0
else:
    cfft[4::,:,:,:] = 0    
ClimA.values = np.fft.irfft(cfft, axis=0, n=366)

print(ClimA)

# save spectra in netcdf file
print('saving climatology')
fileout = 'ClimSmooth_'+filevar+'_GLORYS_update.nc'
print('saving climatology to file: '+path+fileout)
ds = xr.Dataset({var: ClimA})
ds.to_netcdf(path+fileout)
ds.close()