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

var = 'u' #'gh'  # gh500, v200, u200
level = 200 #500

modelyear = 2022

unitscale = 1

years = np.arange(2002,2022,1)
nyear = len(years)

region_lats = [-90,90] 
region_lons = [0,360] 


nseed = 10 # number of seeds per initial date, except for control which only has one 
experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']
expnames = ['control','ensemble']  #['TRMM', 'control', 'ca_control']

fhrs = np.arange(0,24*47,24)
if var=='mlotst010' or var=='zos' or var=='sav300' or var=='t2m' or var=='sst':
	fhrs = np.arange(24,24*47,24)
fhrstrs = str(fhrs).zfill(3)
nfhrs = len(fhrs)

alldates = tls.get_ecmf_dates(modelyear)

for yy in years:
	year = str(yy)
	print("processing year "+year)
	# choose part of the entire date set to process and save
	newdates = []
	for date in alldates:
		if date[0:4]==year:
			newdates.append(date)
	dates = newdates
	ndates = len(dates)

	print('loop through dates, seeds:')

	for dd, date in enumerate(dates):
		print('====================================')
		print('date: '+date)
		yyyy = int(int(date)/10000)
		mmdd = int(date) - yyyy*10000
		mon = int(mmdd/100)
		day = int(mmdd - mon*100)
		dt = datetime.datetime(2020,mon,day)
		doy = dt.timetuple().tm_yday
		print('DOY: '+str(doy))

		print('read control forecast '+ var+':')
		data = tls.read_ecmf_control_level(var, date, level, modelyear, region_lats, region_lons)
		print(data.min(), data.max())

		print('read perturbed forecasts '+var+':')
		ens_data = tls.read_ecmf_ensemble_level(var, date, level, modelyear, region_lats, region_lons)

		try:
			ClimA
		except NameError:
			dims = data.shape
			nlat = dims[1]
			nlon = dims[2]
			ClimA = xr.DataArray(np.full([366, nfhrs, nseed+1, nlat, nlon],np.nan), 
				dims=['date', 'leadtime', 'number', 'latitude', 'longitude'], coords={'date': np.arange(0,366,1), 
				'leadtime': fhrs, 'number':np.arange(0, nseed+1, 1), 'latitude': data['latitude'], 'longitude': data['longitude']})
			Ndoy = xr.DataArray(np.full([366],np.nan), dims=['date'], coords={'date': np.arange(0,366,1)})
		
		if np.isnan(Ndoy[doy-1]):
			Ndoy[doy-1] = 1
		else:
			Ndoy[doy-1] = Ndoy[doy-1]+1	

		print(data.shape)
		if yy==np.min(years):
			ClimA[doy-1,:,0,:,:] = data.values
			ClimA[doy-1,:,1::,:,:] = ens_data.values
		else:
			try:
				ClimA[doy-1,:,0,:,:] = ClimA[doy-1,:,0,:,:] + data.values
				ClimA[doy-1,:,1::,:,:] = ClimA[doy-1,:,1::,:,:] + ens_data.values	
			except ValueError:
				continue	

		
print(Ndoy)

# average over years and ensemble members
ClimA = ClimA/nyear	
ClimA = ClimA.mean('number')

# interpolate climatology to cover all dates
cs = CubicSpline(Ndoy.dropna(dim='date').date, ClimA.dropna(dim='date'), axis=0)
ClimA.values = cs(np.arange(0,366,1))

# compute smooth climatology (mean and first 3 harmonics of the seasonal cycle)
cfft = np.fft.rfft(ClimA, axis=0)
cfft[4::,:,:,:] = 0
ClimA.values = np.fft.irfft(cfft, axis=0, n=366)

print(ClimA)

# save spectra in netcdf file
print('saving climatology')
fileout = 'ClimSmooth_'+var+str(level)+'_'+experiment+'_'+str(modelyear)+'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+'_lon'+str(region_lons[0])+'-'+str(region_lons[1])
pathout = '/data/mgehne/S2S/MAPP/data/'
print('saving climatology to file: '+pathout+fileout+'.nc')
ds = xr.Dataset({'Clim': ClimA})
ds.to_netcdf(pathout+fileout+".nc")
ds.close()

del ClimA

