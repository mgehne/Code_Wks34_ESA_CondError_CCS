import numpy as np
import xarray as xr
import pandas as pd
import geopandas as gpd
import tools as tls
import glob
import dask

def vectorized_slope(x_full, y_full, indices):
    # Select all samples for all bootstrap iterations
    # Reshape to (nsample, n_subset, nlead, nlat, nlon)
    x = x_full[indices, ...]
    y = y_full[indices, ...]
    
    # Calculate means along the subset dimension (axis 1)
    x_mean = x.mean(axis=1, keepdims=True)
    y_mean = y.mean(axis=1, keepdims=True)
    
    # Covariance and Variance components
    x_diff = x - x_mean
    y_diff = y - y_mean
    
    numerator = (x_diff * y_diff).sum(axis=1)
    denominator = (x_diff**2).sum(axis=1)
    
    return numerator / denominator

##########################################

var = 'v10' 
ccsvar = 'mlotst010'

modelyear = 2022

anom = True # anomalies are used to compute the AE T/F - model output used are always anomalies
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

#years = np.arange(modelyear-20,modelyear,1)
years = [2002]
#years = [2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017]
nyear = len(years)

experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'
pathout = '/data/mgehne/S2S/MAPP/data/Regression/'


try:
	print('reading '+var)
	#filename = path+'ModelVerif_anom_'+var+'_ecmf_'+str(modelyear)+\
	#	'_lat-20-80_lon0-360_'+str(year)+'.nc'
	#ds = xr.open_dataset(filename,decode_cf=False)
	filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_'+str(modelyear)+'_lat-20-80_lon0-360_????.nc')
	ds = xr.open_mfdataset(filelist,decode_cf=False)
	Averif = ds['Verif'].rename({'longitude':'lon','latitude':'lat'})
	Amodel = ds['Data'].rename({'longitude':'lon','latitude':'lat'})
	time = pd.to_datetime(Averif.date.values) 
	Averif  = Averif.assign_coords(date=time)
	Amodel  = Amodel.assign_coords(date=time)
except FileNotFoundError:
	print('All of: '+filelist[0]+' does not exist.')
	pass
weights = np.cos(np.deg2rad(Averif['lat']))
Averif 	= Averif.sel(lon=slice(120,260))
Amodel 	= Amodel.sel(lon=slice(120,260)).mean('number')

Amodel = Amodel[:,1::,:,:]
Averif = Averif[:,1::,:,:]

try:
	print('reading '+ccsvar)
	if ccsvar=='mlotst010':
		filelist = glob.glob(path+'ModelVerif_anom'+climstr+ccsvar+'_ecmf_'+str(modelyear)+'_lat-20-80_lon120-260_????.nc')
	else:
		filelist = glob.glob(path+'ModelVerif_anom'+climstr+ccsvar+'_ecmf_'+str(modelyear)+'_lat-20-80_lon0-360_????.nc')
	#ds = xr.open_dataset(filename,decode_cf=False)
	ds = xr.open_mfdataset(filelist,decode_cf=False)
	Overif = ds['Verif_ORAS'].sel(longitude=slice(120,260))
	Gverif = ds['Verif'].sel(longitude=slice(120,260))
	Omodel = ds['Data'].sel(longitude=slice(120,260))
	time = pd.to_datetime(Overif.date.values) 
	Overif  = Overif.assign_coords(date=time)
	Gverif  = Gverif.assign_coords(date=time)
	Omodel  = Omodel.assign_coords(date=time).mean('number')
except FileNotFoundError:
	#print('File: '+filename+' does not exist.')
	print('All of: '+filelist[0]+' does not exist.')
	pass	


with dask.config.set(**{'array.slicing.split_large_chunks': False}):
	Omodel = Omodel.sel(latitude=Amodel.lat,longitude=Amodel.lon,method='nearest')
	Overif = Overif.sel(latitude=Amodel.lat,longitude=Amodel.lon,method='nearest')
	Gverif = Gverif.sel(latitude=Amodel.lat,longitude=Amodel.lon,method='nearest')

print(Amodel.shape)
print(Averif.shape)
print(Omodel.shape)
print(Gverif.shape)
print(Overif.shape)	

print('common dates and load arrays into memory')
commondates = np.intersect1d(Omodel['date'],Amodel['date'])
Amodel = Amodel.sel(date=commondates).load()
Averif = Averif.sel(date=commondates).load()
Omodel = Omodel.sel(date=commondates).load()
Overif = Overif.sel(date=commondates).load()
Gverif = Gverif.sel(date=commondates).load()

print('compute regression:')
nsample = 500
#Rmodel = Amodel[0,:,:,:].copy()
#RverifO = Omodel[0,:,:,:].copy()
#RverifG = Omodel[0,:,:,:].copy()

ntim, nlead, nlat, nlon = Amodel.shape

# 1. Pre-generate all bootstrap indices at once
# Shape: (nsample, n_subset_size)
n_subset = round(ntim * 0.9)
indices = np.random.randint(0, ntim, size=(nsample, n_subset))

# 2. Extract underlying numpy arrays once to avoid xarray overhead in the loop
# We keep these in memory to avoid repeated .values calls
# A_vals = Amodel.values
# O_vals = Omodel.values
# Av_vals = Averif.values
# Ov_vals = Overif.values
# Gv_vals = Gverif.values

# 3. Compute all regressions
print("Computing vectorized regressions...")
Rmodel_data  = vectorized_slope(Amodel, Omodel, indices)
RverifO_data = vectorized_slope(Averif, Overif, indices)
RverifG_data = vectorized_slope(Averif, Gverif, indices)

# 4. Wrap back into xarray DataArrays
coords = {'sample': np.arange(nsample), 'leadtime': Amodel.leadtime, 'lat': Amodel.lat, 'lon': Amodel.lon}
dims = ('sample', 'leadtime', 'lat', 'lon')

Rmodel  = xr.DataArray(Rmodel_data, coords=coords, dims=dims)
RverifO = xr.DataArray(RverifO_data, coords=coords, dims=dims)
RverifG = xr.DataArray(RverifG_data, coords=coords, dims=dims)
	
print(Rmodel)	

print('save coefficients to file:')

fileout = 'Regression_distribution_'+ccsvar+'_on_'+var            
ds = xr.Dataset({'Rmodel': Rmodel,'RverifG': RverifG,'RverifO': RverifO})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

# fileout = 'Regression_'+ccsvar+'_on_'+var  
# #ds = xr.Dataset({'Rmodel95': Rmodel95,'Rmodel50': Rmodel50,'Rmodel05': Rmodel05,\
# #				 'RverifG95': RverifG95,'RverifG50': RverifG50,'RverifG05': RverifG05,\
# #					'RverifO95': RverifO95,'RverifO50': RverifO50,'RverifO05': RverifO05},compat='override')
# dsRmodel95 = xr.Dataset({'Rmodel95': Rmodel95})
# dsRmodel50 = xr.Dataset({'Rmodel95': Rmodel50})
# dsRmodel05 = xr.Dataset({'Rmodel95': Rmodel05})
# dsRverifG95 = xr.Dataset({'Rmodel95': RverifG95})
# dsRverifG50 = xr.Dataset({'Rmodel95': RverifG50})
# dsRverifG05 = xr.Dataset({'Rmodel95': RverifG05})
# dsRverifO95 = xr.Dataset({'Rmodel95': RverifO95})
# dsRverifO50 = xr.Dataset({'Rmodel95': RverifO50})
# dsRverifO05 = xr.Dataset({'Rmodel95': RverifO05})
# ds = xr.merge([dsRmodel95,dsRmodel50,dsRmodel05,dsRverifG95,dsRverifG50,dsRverifG05,dsRverifO95,dsRverifO50,dsRverifO05],compat='override')
# ds.to_netcdf(pathout+fileout+".nc")
# ds.close() 




	