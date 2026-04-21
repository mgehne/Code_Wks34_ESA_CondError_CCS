"""
Compute the daily, lead-time dependent absolute error with observations 
for a given variable in the ecmf s2s forecasts.
"""
import numpy as np
import xarray as xr
import glob
import xesmf as xe
import datetime as dt
import pandas as pd
import geopandas as gpd

import tools as tls

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name#
"""
#seasons = ['DJF','MAM','JJA','SON']
seasons = ['FMA','MJJ','ASO','NDJ']
seasonmonths = [[2,3,4],[5,6,7],[8,9,10],[11,12,1]]

modelyear = 2022

# error region
print('loading shapefile:')
shpfile = gpd.read_file('./LMEs66.shp')  

ANOM=True
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

path = '/data/mgehne/S2S/MAPP/data/processed/'

#vars = ['sst','mlotst010','zos']
vars = ['mlotst010','zos']

for vv,var in enumerate(vars):
	print('=================================================================')
	print("reading variable: "+var)
	if ANOM:
		if var in ['sst','mlotst010','zos']:
			filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon120-260_????.nc') 
		else:	 
			filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon0-360_????.nc')   
	else:
		filelist = glob.glob(path+'ModelVerif_'+var+'_ecmf_2022_lat0-60_lon130-290_????.nc')      
	ds = xr.open_mfdataset(filelist)

	lat = ds['latitude']
	weights = np.cos(np.deg2rad(lat))

	if (var=='sst'):
		model = ds['Data'] - 273.15
	else:
		model = ds['Data']
	if ANOM:
		model = ds['Data']	
	glorys = ds['Verif']
	oras  = ds['Verif_ORAS']

	# assign time coordinates
	time = pd.to_datetime(model.date.values) 
	model  = model.assign_coords(date=time)
	glorys = glorys.assign_coords(date=time)
	oras   = oras.assign_coords(date=time)

	print(model)
	print(oras)
	print(glorys[0,0,0,120].values)

	Mask = tls.generate_mask_array(model.longitude,model.latitude,shpfile)

	model = model*Mask.values
	glorys = glorys*Mask.values
	oras = oras*Mask.values

	AEglorys = np.abs(model-glorys)
	AEoras = np.abs(model-oras)
	AEobs = np.abs(glorys-oras)

	print('compute autocorrelation')
	Gzero = np.expand_dims(glorys[:,0,:,:], axis=1)
	Ozero = np.expand_dims(oras[:,0,:,:], axis=1)
	GautoC = np.mean(glorys*Gzero,axis=0)/np.mean(Gzero*Gzero,axis=0)
	OautoC = np.mean(oras*Ozero,axis=0)/np.mean(Ozero*Ozero,axis=0)	

	AEgPers = np.abs(glorys-glorys[:,0,:,:]*GautoC)
	AEoPers = np.abs(oras-oras[:,0,:,:]*OautoC)

	AEglorys = AEglorys.weighted(weights).mean(('latitude','longitude'))
	AEoras = AEoras.weighted(weights).mean(('latitude','longitude'))
	AEobs = AEobs.weighted(weights).mean(('latitude','longitude'))
	AEgPers = AEgPers.weighted(weights).mean(('latitude','longitude'))
	AEoPers = AEoPers.weighted(weights).mean(('latitude','longitude'))

	print('load data into memory')
	AEglorys.load()
	AEoras.load()
	AEobs.load()
	AEgPers.load()
	AEoPers.load()

	for ss,season in enumerate(seasons):
		print('================')
		print(''+season)
		#G = AEglorys.sel(date=AEglorys['date.season']==season).mean('date')
		#O = AEoras.sel(date=AEoras['date.season']==season).mean('date')
		#GO = AEobs.sel(date=AEobs['date.season']==season).mean('date')

		G = AEglorys.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		O = AEoras.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		GO = AEobs.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		Gpers = AEgPers.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		Opers = AEoPers.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')

		print(Gpers)

		# save in netcdf file
		if ANOM:
			fileout = 'AE'+climstr+var+'_anom_ecmf_'+str(modelyear)+'_CCS_'+season
		else:	
			fileout = 'AE_'+var+'_ecmf_'+str(modelyear)+'_CCS_'+season
		pathout = '/data/mgehne/S2S/MAPP/data/AE/'
		print('saving regional absolute error to file: '+pathout+fileout+'.nc')
		ds = xr.Dataset({'AEglorys': G, 'AEoras': O, 'AEobs': GO, 'AEoPersist': Opers, 'AEgPersist': Gpers})
		ds.to_netcdf(pathout+fileout+".nc")
		ds.close()


