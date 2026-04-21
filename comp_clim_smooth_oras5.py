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

var = 'vo_oras'  # mlotst_oras, zos_oras, thetao_oras, uo_oras, vo_oras

path = '/data/mgehne/S2S/MAPP/data/'

# read in raw climatology from file
filevar=var 
if var=='thetao_oras':
    filevar='sst_oras'   

ds = xr.open_dataset(path+'Clim_'+filevar+'_ORAS5.nc')
ClimA = ds[var]

print(ClimA)

# compute smooth climatology (mean and first 3 harmonics of the seasonal cycle)
cfft = np.fft.rfft(ClimA, axis=0)
if var in ['mlotst_oras', 'zos_oras']:
    cfft[4::,:,:] = 0
else:
    cfft[4::,:,:,:] = 0    
ClimA.values = np.fft.irfft(cfft, axis=0, n=366)

print(ClimA)

# save spectra in netcdf file
print('saving climatology')
fileout = 'ClimSmooth_'+filevar+'_ORAS5.nc'
print('saving climatology to file: '+path+fileout)
ds = xr.Dataset({var: ClimA})
ds.to_netcdf(path+fileout)
ds.close()