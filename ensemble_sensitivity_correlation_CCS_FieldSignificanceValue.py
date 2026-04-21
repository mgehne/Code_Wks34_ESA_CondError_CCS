"""
Compute the daily, lead-time dependent pattern correlation with observations 
for a given variable in the ecmf s2s forecasts.
"""
import numpy as np
import xarray as xr
import pandas as pd
import glob
import xesmf as xe
import datetime as dt
import geopandas as gpd

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name
"""
import tools as tls

#vars = ['gh500', 'v10', 'u200', 'ustarsfc', 'u10', 't2m', 'v200', 'tp']
vars = ['gh500', 'v10']
#vars = ['sst', 'mlotst010','zos']

errvar = 'mlotst010' # mlotst010, sst, zos

modelyear = 2022

smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

anom = True # anomalies are used to compute the AE T/F - model output for global fields used are always anomalies

years = np.arange(modelyear-20,modelyear-2,1)
#years = [2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017]
#years = [2002]
nyear = len(years)


nseed = 10 # number of seeds per initial date, except for control which only has one 
experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']


# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'

# read error time series from file
errorpath = '/data/mgehne/S2S/MAPP/data/AE/'


if anom==True:
	ds = xr.open_dataset(errorpath+'AE'+climstr+errvar+'_anom_ecmf_'+str(modelyear)+'_CCS.nc', chunks={"date": 10})
	AEallG = ds['AEglorys']
else:
	ds = xr.open_dataset(errorpath+'AE_'+errvar+'_ecmf_'+str(modelyear)+'_CCS.nc', chunks={"date": 10})	
	AEallG = ds['AEglorys']
tmptime = pd.to_datetime(AEallG.date.values) 	
AEallG = AEallG.assign_coords(date=tmptime)	

for var in vars:
	print('processing variable: '+var)
	for year in years:
		print('processing year: '+str(year))
		try:
			AE 	= AEallG.sel(date=slice(str(year)+'-01-01',str(year+1)+'-01-01'))
		except KeyError:
			print('No record for year '+str(year)+' in the error file.')
			continue

		try:
			if var=='mlotst010':
				filename = path+'ModelVerif_anom'+climstr+var+'_ecmf_'+str(modelyear)+'_lat-20-80_lon120-260_'+str(year)+'.nc'
			else:	
				filename = path+'ModelVerif_anom'+climstr+var+'_ecmf_'+str(modelyear)+'_lat-20-80_lon0-360_'+str(year)+'.nc'
			ds = xr.open_dataset(filename, chunks={"date": 10})
			model = ds['Data']
			time = pd.to_datetime(model.date.values) 
			model  = model.assign_coords(date=time)
		except FileNotFoundError:
			print('File: '+filename+' does not exist.')
			continue	

		#print(AE)
		#print(model)

		dims = model.shape
		ndates = dims[0]
		nlead = dims[1]
		nens = dims[2]
		nlat = dims[3]
		nlon = dims[4]	

		print('compute ensemble mean')
		model = model - model.mean(dim='number')

		# compute ensemble cross-correlation
		try:
			COrand
		except NameError:	
			COrand = xr.DataArray(np.zeros([ndates, 6, 6, nlat, nlon]), 
				dims=['date', 'leadweek', 'lag', 'latitude', 'longitude'], 
				coords={'date': time, 'leadweek': np.arange(1,7,1), 
				'lag':np.arange(0,6,1), 'latitude':model['latitude'], 'longitude':model['longitude']})
			std = xr.DataArray(np.full([ndates, 6, 6, nlat, nlon],np.nan), 
				dims=['date', 'leadweek', 'lag', 'latitude', 'longitude'], 
				coords={'date': time, 'leadweek': np.arange(1,7,1), 
				'lag':np.arange(0,6,1), 'latitude':model['latitude'], 'longitude':model['longitude']})

		print('computing ensemble sensitivity correlation')
		for ww in range(0,6):
			#print('computing ESA at lead week: '+str(ww+1))
			#print('valid month: ')
			x = np.nanmean(AE[:,ww*7:(ww+1)*7,:],axis=1)
			r = np.random.normal(0,1,size=x.shape)

			for ll in range(0,ww+1):
				y = np.nanmean(model[:,(ww-ll)*7:(ww-ll+1)*7,:,:,:],axis=1)
				std[:,ww,ll,:,:] = np.nanstd(y,axis=1)
				for ee in np.arange(0,nseed+1,1):
					COrand[:,ww,ll,:,:] = COrand[:,ww,ll,:,:]+np.broadcast_to(np.expand_dims(r[:,ee],(1,2)), y[:,ee,:,:].shape)*y[:,ee,:,:]
				COrand[:,ww,ll,:,:] = COrand[:,ww,ll,:,:]/(nseed+1)

		COrand = COrand/std

		# save spectra in netcdf file
		print('saving ensemble sensitivity correlation pattern')
		if anom==True:
			fileout = 'EnsSensCorr_anom'+climstr+var+'_'+experiment+'_'+str(modelyear)+'_random_CCS'
		else:
			fileout = 'EnsSensCorr_'+var+'_'+experiment+'_'+str(modelyear)+'_random_CCS'

		pathout = '/data/mgehne/S2S/MAPP/data/EnsSensCorr/'
		print('saving ensemble sensitivity correlation to file: '+pathout+fileout+'_'+str(year)+'.nc')
		ds = xr.Dataset({'COrand': COrand, 'std': std})
		ds.to_netcdf(pathout+fileout+'_'+str(year)+'.nc')
		ds.close()

		del AE, model


