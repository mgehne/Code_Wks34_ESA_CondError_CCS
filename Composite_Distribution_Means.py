import numpy as np
import xarray as xr
import pandas as pd
#import tools as tls


def vectorized_subsample(da, dim='time', n_iterations=500, percent_retained=0.9):
    """
    Subsamples an xarray DataArray without loops using vectorized indexing.
    """
    if not da.chunks:
        da = da.chunk({dim: -1, 'leadtime': 'auto', 'latitude': 'auto', 'longitude': 'auto'})
        
    # 1. Get the size of the dimension we are sampling from
    n_samples = int(da.sizes[dim]*percent_retained)
    
    # 2. Create a 2D array of random indices
    # Shape will be (500, n_samples)
    print('create indices')
    rand_indices = np.argsort(np.random.random((n_iterations, da.sizes[dim])), axis=1)[:, :n_samples]
    
    # 3. Convert indices into an xarray DataArray 
    # This allows xarray to map the indices to a new 'iteration' dimension
    print('create indexer')
    indexer = xr.DataArray(rand_indices, dims=['sample', 'time_idx'])
    
    # 4. Use 'isel' with the DataArray indexer
    # This broadcasts 'da' across the 'sample' dimension automatically
    print('select values using indexer')
    subsampled_cube = da.isel({dim: indexer})
    
    result = xr.DataArray(np.zeros((n_iterations, da.leadtime.size, da.latitude.size, da.longitude.size)),
    dims=['sample','leadtime','latitude','longitude'],
    coords={'sample': np.arange(n_iterations),'leadtime': da.leadtime,'latitude': da.latitude,'longitude': da.longitude})

    # 5. Compute the mean across the original dimension
    # This leaves us with (sample, lead, lat, lon)
    print('take the mean across the original dimension')
    lazy_mean = subsampled_cube.mean(dim='time_idx').transpose('sample','leadtime','latitude','longitude')
    result.values = lazy_mean.compute()  # Trigger computation and store in result
    return result

#############################
var = 'gh500' 
atmvar = 'v10'
ccsvar = 'sst'
ccsvar2 = 'mlotst010'

labelvar = 'Z500'
labelccs = 'SST'
labelccs2 = 'MLD'

condlead = '1d1d'
posneg = 'positive'
threshold = 0
modelyear = 2022

anom = True # anomalies are used to compute the AE T/F - model output used are always anomalies
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

years = np.arange(modelyear-20,modelyear,1)
#years = [2000,2001,2002,2003,2004,2005,2006,2007,2008,2009,2010,2011,2012,2013,2014,2015,2016,2017]
nyear = len(years)

nseed = 10 # number of seeds per initial date, except for control which only has one 
experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'

if var=='gh500':
    # # gh500 - sst/mld/ssh
    latMin = 20
    latMax = 60
    lonMin = 190
    lonMax = 230
if var=='v10':
	# v10 - sst/mld/ssh
	latMin = 10
	latMax = 60
	lonMin = 210
	lonMax = 240   
      

pathout = '/data/mgehne/S2S/MAPP/data/Composite/'
fileout = 'Composite_Distribution'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'\
    +condlead+'_'+posneg            
ds = xr.open_dataset(pathout+fileout+'.nc')
if posneg=='negative':
    AD 	= ds.AnegD
    #AMD	= ds.AMnegD
    AD2  = ds.AnegD2
    #AMD2 = ds.AMnegD2
    GD	= ds.GnegD
    #OD	= ds.OnegD
    #MD	= ds.MnegD
if posneg=='positive':
    AD 	= ds.AposD
    #AMD	= ds.AMposD
    AD2  = ds.AposD2
    #AMD2 = ds.AMposD2
    GD	= ds.GposD
    #OD	= ds.OposD
    #MD	= ds.MposD    

fileout = 'Composite_Distribution'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'\
    +condlead+'_'+posneg            
ds = xr.open_dataset(pathout+fileout+'.nc')
if posneg=='negative':
    GD2	= ds.GnegD
    #OD2	= ds.OnegD
    #MD2	= ds.MnegD
if posneg=='positive':
    GD2	= ds.GposD
    #OD2	= ds.OposD
    #MD2	= ds.MposD    

AD = AD.rename({'lat':'latitude','lon':'longitude'})
#AMD = AMD.rename({'lat':'latitude','lon':'longitude'})
AD2 = AD2.rename({'lat':'latitude','lon':'longitude'})
#AMD2 = AMD2.rename({'lat':'latitude','lon':'longitude'})

# print('compute distribution of means:')
# print('Adist')
# Adist = vectorized_subsample(AD.sel(latitude=slice(-20,80),longitude=slice(120,260)),dim='time')
# print('save distribution of means')
# fileout = 'Composite_Distribution_Means'+climstr+var+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_'+posneg            
# ds = xr.Dataset({'Adist': Adist})
# ds.to_netcdf(pathout+fileout+".nc")
# ds.close() 
# print('----------------')
# print('A2dist')
# A2dist = vectorized_subsample(AD2.sel(latitude=slice(-20,80),longitude=slice(120,260)),dim='time')
# print('save distribution of means')
# fileout = 'Composite_Distribution_Means'+climstr+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_'+posneg            
# ds = xr.Dataset({'A2dist': A2dist})
# ds.to_netcdf(pathout+fileout+".nc")
# ds.close() 
# print('----------------')
# print('Gdist')
# Gdist = vectorized_subsample(GD.sel(latitude=slice(-20,80),longitude=slice(120,260)),dim='time')
# print('save distribution of means')
# fileout = 'Composite_Distribution_Means'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_'+posneg            
# ds = xr.Dataset({'Gdist': Gdist})
# ds.to_netcdf(pathout+fileout+".nc")
# ds.close() 
# print('----------------')
print('G2dist')
G2dist = vectorized_subsample(GD2.sel(latitude=slice(-20,80),longitude=slice(120,260)),dim='time')
print('save distribution of means')
fileout = 'Composite_Distribution_Means'+climstr+ccsvar2+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_'+posneg            
ds = xr.Dataset({'G2dist': G2dist})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 
print('----------------')




	