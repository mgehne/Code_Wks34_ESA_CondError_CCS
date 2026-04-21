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

var = 'tp'  # ustarsfc, ewss, nsss, sst, tp, mlotst010, sav300, zos, t2m, u10, v10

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
		dt = datetime.datetime(2020,mon,day) # all years are leap years for the climatology
		doy = dt.timetuple().tm_yday
		print('DOY: '+str(doy))

			
		print('read control forecast '+ var+':')
		data = tls.read_ecmf_control(var, date, modelyear, region_lats, region_lons)
		print('read perturbed forecasts '+var+':')
		ens_data = tls.read_ecmf_ensemble(var, date, modelyear, region_lats, region_lons)

		print(data.min(), data.max())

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
ClimA = ClimA.mean('number',skipna=True)

# interpolate climatology to cover all dates
if var in ['ewss', 'nsss', 'sst', 'mlotst010', 'sav300', 'zos', 't2m']:
	subdates = Ndoy.dropna(dim='date').date
	mask = np.where(np.isnan(ClimA.sel(date=subdates[0])),0,1)
	tmp = np.where(mask==0,0,ClimA.sel(date=subdates))
	cs = CubicSpline(subdates, tmp, axis=0)
	ClimA.values = cs(np.arange(0,366,1))
	ClimA.values = np.where(mask==0,np.nan,ClimA)
else:
	subdates = Ndoy.dropna(dim='date').date
	cs = CubicSpline(subdates, ClimA.sel(date=subdates), axis=0)
	ClimA.values = cs(np.arange(0,366,1))

# compute smooth climatology (mean and first 3 harmonics of the seasonal cycle)
cfft = np.fft.rfft(ClimA, axis=0)
cfft[4::,:,:,:] = 0
ClimA.values = np.fft.irfft(cfft, axis=0, n=366)

print(ClimA)

# save spectra in netcdf file
print('saving climatology')
fileout = 'ClimSmooth_'+var+'_'+experiment+'_'+str(modelyear)+'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+'_lon'+str(region_lons[0])+'-'+str(region_lons[1])
pathout = '/data/mgehne/S2S/MAPP/data/'
print('saving climatology to file: '+pathout+fileout+'.nc')
ds = xr.Dataset({'Clim': ClimA})
ds.to_netcdf(pathout+fileout+".nc")
ds.close()