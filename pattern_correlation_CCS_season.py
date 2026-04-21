"""
Compute the daily, lead-time dependent absolute error with observations 
for a given variable in the ecmf s2s forecasts.
"""
import numpy as np
import xarray as xr
import glob
import xesmf as xe
import datetime as dt
import geopandas as gpd
import pandas as pd

import tools as tls

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name
"""

# seasons = ['DJF','MAM','JJA','SON']
seasons = ['FMA','MJJ','ASO','NDJ']
seasonmonths = [[2,3,4],[5,6,7],[8,9,10],[11,12,1]]

modelyear = 2022

# error region
print('loading shapefile:')
shpfile = gpd.read_file('./LMEs66.shp')  

path = '/data/mgehne/S2S/MAPP/data/processed/'

vars = ['sst','mlotst010','zos']
#vars = ['mlotst010']

smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

for vv,var in enumerate(vars):
	print('=================================================================')
	print("reading variable: "+var)
	if var=='mlotst010':
		filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon120-260_????.nc') 
	else:	 
		filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon0-360_????.nc')  
	ds = xr.open_mfdataset(filelist)

	model = ds['Data']	
	glorys = ds['Verif']
	oras  = ds['Verif_ORAS']
	leadtime = ds['leadtime']
	lat = ds['latitude']
	weights = np.cos(np.deg2rad(lat))

	# assign time coordinates
	time = pd.to_datetime(model.date.values) 
	model  = model.assign_coords(date=time)
	glorys = glorys.assign_coords(date=time)
	oras   = oras.assign_coords(date=time)

	print(model)
	print(oras)
	print(glorys)

	Mask = tls.generate_mask_array(model.longitude,model.latitude,shpfile)

	model 	= model*Mask.values
	glorys 	= glorys*Mask.values
	oras 	= oras*Mask.values

	print('compute autocorrelation')
	Gzero = np.expand_dims(glorys[:,0,:,:], axis=1)
	Ozero = np.expand_dims(oras[:,0,:,:], axis=1)
	GautoC = np.mean(glorys*Gzero,axis=0)/np.mean(Gzero*Gzero,axis=0)
	OautoC = np.mean(oras*Ozero,axis=0)/np.mean(Ozero*Ozero,axis=0)	

	model 	= model*weights
	glorys 	= glorys*weights
	oras  	= oras*weights
	glorysP = glorys[:,0,:,:]*GautoC*weights
	orasP   = oras[:,0,:,:]*OautoC*weights

	print('stack space dims')
	model 	= model.stack(space=['latitude','longitude'])
	glorys 	= glorys.stack(space=['latitude','longitude'])
	oras 	= oras.stack(space=['latitude','longitude'])
	glorysP	= glorysP.stack(space=['latitude','longitude'])
	orasP 	= orasP.stack(space=['latitude','longitude'])
	print(model)

	print('compute pattern correlation')
	PCglorys = xr.corr(model,glorys,dim='space')
	print(PCglorys)
	PCoras = xr.corr(model,oras,dim='space')
	PCobs = xr.corr(oras,glorys,dim='space')
	PCglorysP 	= xr.corr(glorysP,glorys,dim='space')
	PCorasP 	= xr.corr(orasP,oras,dim='space')

	PCglorys.load()
	PCoras.load()
	PCobs.load()
	PCglorysP.load()
	PCorasP.load()

	for ss, season in enumerate(seasons):
		print('================')
		print(''+season)
		# G = PCglorys.sel(date=PCglorys['date.season']==season).mean('date')
		# O = PCoras.sel(date=PCoras['date.season']==season).mean('date')
		# GO = PCobs.sel(date=PCobs['date.season']==season).mean('date')

		G = PCglorys.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		O = PCoras.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		GO = PCobs.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		Gpers = PCglorysP.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')
		Opers = PCorasP.sel(date=time[time.month.isin(seasonmonths[ss])]).mean('date')

		print(G)

		# save in netcdf file
		fileout = 'PC'+climstr+var+'_ecmf_'+str(modelyear)+'_CCS_'+season
		pathout = '/data/mgehne/S2S/MAPP/data/AE/'
		print('saving regional absolute error to file: '+pathout+fileout+'.nc')
		ds = xr.Dataset({'PCglorys': G, 'PCoras': O, 'PCobs': GO, 'PCglorysP': Gpers, 'PCorasP': Opers,})
		ds.to_netcdf(pathout+fileout+".nc")
		ds.close()

	# # compute pattern correlation
	# try:
	# 	PC
	# except NameError:
	# 	dims = model.shape
	# 	ntime = dims[0]
	# 	nlead = dims[1]
	# 	nens = dims[2]
	# 	PC = xr.DataArray(np.full([ntime, nlead, nens],np.nan), 
	# 		dims=['time', 'leadtime', 'number'], coords={'time': time, 
	# 		'leadtime': leadtime, 'number':np.arange(0, nens, 1)})	

	# 	for ff in range(0,nlead):
	# 		print('computing correlation at lead time: '+str(leadtime[ff]))
	# 		# turn current lead time into numpy array
	# 		x = model[ff,:,:]
	# 		x1d = np.ndarray.flatten(x.values)
			
	# 		# verification array conservatively interpolated to model grid
	# 		y1d = np.ndarray.flatten(glorys[ff,:,:].values)
	# 		ivalid = np.where((~np.isnan(x1d)) & (~np.isnan(y1d)))
	# 		cc = np.corrcoef(x1d[ivalid],y1d[ivalid])
	# 		print('control: '+str(cc[0,1]))
	# 		PC[dd,ff,0] = cc[0,1]
	# 		for ee in range(0,10):
	# 			# turn current lead time into numpy array
	# 			x = ens_anom[ff,ee,:,:]*Mask.values
	# 			x1d = np.ndarray.flatten(x.values)
	# 			cc = np.corrcoef(x1d[ivalid],y1d[ivalid])
	# 			print('ensemble member '+str(ee+1)+': '+str(cc[0,1]))
	# 			PC[dd,ff,ee+1] = cc[0,1]




