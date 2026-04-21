import numpy as np
import xarray as xr
import pandas as pd
import geopandas as gpd
import tools as tls
import glob
import dask

def compute_regression(x, y):
    """
    Computes regression coefficients (slope and intercept) between two 3D variables.

    The regression is calculated in time at each latitude and longitude point.

    Args:
        x (np.ndarray): The independent variable with dimensions (time, lat, lon).
        y (np.ndarray): The dependent variable with dimensions (time, lat, lon).

    Returns:
        tuple[np.ndarray, np.ndarray]: A tuple containing:
            - slope (np.ndarray): A 2D array (lat, lon) of regression slopes.
            - intercept (np.ndarray): A 2D array (lat, lon) of regression intercepts.
    """
    # 1. Get the dimensions of the input arrays
    if x.shape != y.shape:
        raise ValueError("Input arrays must have the same shape.")
    
    time_dim, lead_dim, lat_dim, lon_dim = x.shape
    n_points = lat_dim * lon_dim * lead_dim
    
    # 2. Reshape the 3D arrays to 2D for vectorized computation
    # The new shape will be (time, lat * lon)
    x_reshaped = x.reshape(time_dim, n_points)
    y_reshaped = y.reshape(time_dim, n_points)
    
    # 3. Compute the means of x and y for each spatial point (along the time axis)
    # The result of this operation is a 1D array of shape (n_points,)
    x_mean = np.mean(x_reshaped, axis=0)
    y_mean = np.mean(y_reshaped, axis=0)

    # 4. Compute the covariance and variance terms
    # Broadcasting automatically handles the subtraction of the 1D mean arrays
    # from the 2D data arrays.
    cov_xy = np.sum((x_reshaped - x_mean) * (y_reshaped - y_mean), axis=0)
    var_x = np.sum((x_reshaped - x_mean)**2, axis=0)

    # 5. Compute the slope and intercept
    slope = cov_xy / var_x
    intercept = y_mean - slope * x_mean

    # 6. Reshape the 1D result arrays back to 2D maps
    slope_map = slope.reshape(lead_dim, lat_dim, lon_dim)
    intercept_map = intercept.reshape(lead_dim, lat_dim, lon_dim)
    
    return slope_map, intercept_map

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
Rmodel = Amodel[0,:,:,:].copy()
RverifO = Omodel[0,:,:,:].copy()
RverifG = Omodel[0,:,:,:].copy()

ntim, nlead, nlat, nlon = Amodel.shape


Rmodel = xr.DataArray(np.full((nsample,nlead,nlat,nlon),np.nan),dims=('sample','leadtime','lat','lon'),\
					  coords={'sample':np.arange(0,nsample),'leadtime':Amodel.leadtime,'lat':Amodel.lat,'lon':Amodel.lon})
RverifO = Rmodel.copy()
RverifG = Rmodel.copy()

for ns in np.arange(0,nsample,1):
	print('sample: '+str(ns+1)+'('+str(nsample)+')')
	index = np.random.choice(ntim, round(ntim*0.9), replace=False)
	x = Amodel[index,:,:,:].values
	y = Omodel[index,:,:,:].values
	slope_map, intercept_map = compute_regression(x, y)
	Rmodel[ns,:,:,:] = slope_map
	x = Averif[index,:,:,:].values
	y = Overif[index,:,:,:].values
	slope_map, intercept_map = compute_regression(x, y)
	RverifO[ns,:,:,:] = slope_map
	y = Gverif[index,:,:,:].values
	slope_map, intercept_map = compute_regression(x, y)
	RverifG[ns,:,:,:] = slope_map
	# for o, ll in enumerate(Amodel.leadtime[1:-1]):
	# 	for n, lt in enumerate(Amodel.lat):
	# 		for m, ln in enumerate(Amodel.lon):
	# 			x = Amodel[index,o,n,m].values
	# 			tmp = Omodel[index,o,:,:]
	# 			y = tmp.sel(latitude=Amodel[index,o,n,m].lat,longitude=Amodel[index,o,n,m].lon,method='nearest').values
	# 			rcoeff = np.polyfit(x,y, deg=1)
	# 			Rmodel[ns,o,n,m] = rcoeff[1]
	# 			x = Averif[index,o,n,m].values
	# 			tmp = Overif[index,o,:,:]
	# 			y = tmp.sel(latitude=Amodel[index,o,n,m].lat,longitude=Amodel[index,o,n,m].lon,method='nearest').values
	# 			rcoeff = np.polyfit(x,y, deg=1)
	# 			RverifO[ns,o,n,m] = rcoeff[1]
	# 			x = Averif[index,o,n,m].values
	# 			tmp = Overif[index,o,:,:]
	# 			y = tmp.sel(latitude=Amodel[index,o,n,m].lat,longitude=Amodel[index,o,n,m].lon,method='nearest').values
	# 			rcoeff = np.polyfit(x,y, deg=1)
	# 			RverifG[ns,o,n,m] = rcoeff[1]
	
print(Rmodel)	

# Rmodel95 = Rmodel.quantile(0.95,dim='sample')
# Rmodel50 = Rmodel.quantile(0.5,dim='sample')
# Rmodel05 = Rmodel.quantile(0.05,dim='sample')
# RverifO95 = RverifO.quantile(0.95,dim='sample')
# RverifO50 = RverifO.quantile(0.5,dim='sample')
# RverifO05 = RverifO.quantile(0.05,dim='sample')
# RverifG95 = RverifG.quantile(0.95,dim='sample')
# RverifG50 = RverifG.quantile(0.5,dim='sample')
# RverifG05 = RverifG.quantile(0.05,dim='sample')

# print(Rmodel50)
# print(Rmodel95)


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




	