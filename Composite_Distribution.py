import numpy as np
import xarray as xr
import pandas as pd
#import tools as tls


def vectorized_subsample(da, dim='time', n_iterations=500, percent_retained=0.8):
    """
    Subsamples an xarray DataArray without loops using vectorized indexing.
    """
    # 1. Get the size of the dimension we are sampling from
    n_samples = int(da.sizes[dim]*percent_retained)
    
    # 2. Create a 2D array of random indices
    # Shape will be (500, n_samples)
    print('create indices')
    rand_indices = np.random.randint(0, n_samples, size=(n_iterations, n_samples))
    
    # 3. Convert indices into an xarray DataArray 
    # This allows xarray to map the indices to a new 'iteration' dimension
    print('create indexer')
    indexer = xr.DataArray(
        rand_indices, 
        dims=['sample', dim],
        coords={'sample': np.arange(n_iterations)}
    )
    
    # 4. Use 'isel' with the DataArray indexer
    # This broadcasts 'da' across the 'sample' dimension automatically
    print('select values using indexer')
    subsampled_cube = da.isel({dim: indexer})
    
    # 5. Compute the mean across the original dimension
    # This leaves us with (sample, lead, lat, lon)
    print('take the mean across the original dimension')
    result = subsampled_cube.mean(dim=dim)

    return result


var = 'gh500' 
ccsvar = 'mlotst010' #'mlotst010' 'sst'
atmvar = 'v10'

modelyear = 2022

anom = True # anomalies are used to compute the AE T/F - model output used are always anomalies
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

years = np.arange(modelyear-20,modelyear,1)
#years = [2008]
nyear = len(years)

experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'
pathout = '/data/mgehne/S2S/MAPP/data/Composite/'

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

##########################################
NnegD = 0
NposD = 0
for year in years:
	print('=================')
	print(str(year)+'')
	try:
		fileDate = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative_'+str(year)            
		ds = xr.open_dataset(pathout+fileDate+".nc")
		indneg = ds['indneg']
		ds.close() 
		fileDate = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive_'+str(year)            
		ds = xr.open_dataset(pathout+fileDate+".nc")
		indpos = ds['indpos']
		ds.close()
		NnegD = NnegD + len(indneg)
		NposD = NposD + len(indpos)
	except FileNotFoundError:
		print('File: '+pathout+fileDate+".nc"+' does not exist.')
		continue
NnegCount = 0
NposCount = 0 
for year in years:
	print('=================')
	print(str(year)+'')
	try: 
		fileDate = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative_'+str(year)            
		ds = xr.open_dataset(pathout+fileDate+".nc")
		indneg = ds['indneg']
		ds.close() 
		fileDate = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive_'+str(year)            
		ds = xr.open_dataset(pathout+fileDate+".nc")
		indpos = ds['indpos']
		ds.close()
	except FileNotFoundError:
		print('File: '+pathout+fileDate+".nc"+' does not exist.')
		continue
	try:
		filename = path+'ModelVerif_anom'+climstr+var+'_ecmf_'+str(modelyear)+\
			'_lat-20-80_lon0-360_'+str(year)+'.nc'
		ds = xr.open_dataset(filename,decode_cf=False)
		Averif = ds['Verif'].rename({'longitude':'lon','latitude':'lat'})
		Amodel = ds['Data'].rename({'longitude':'lon','latitude':'lat'})
		time = pd.to_datetime(Averif.date.values) 
		Averif  = Averif.assign_coords(date=time)
		Amodel  = Amodel.assign_coords(date=time)
	except FileNotFoundError:
		print('File: '+filename+' does not exist.')
		continue
	try:
		filename = path+'ModelVerif_anom'+climstr+atmvar+'_ecmf_'+str(modelyear)+\
			'_lat-20-80_lon0-360_'+str(year)+'.nc'
		ds = xr.open_dataset(filename,decode_cf=False)
		Averif2 = ds['Verif'].rename({'longitude':'lon','latitude':'lat'})
		Amodel2 = ds['Data'].rename({'longitude':'lon','latitude':'lat'})
		time2 = pd.to_datetime(Averif.date.values) 
		Averif2  = Averif2.assign_coords(date=time2)
		Amodel2  = Amodel2.assign_coords(date=time2)
	except FileNotFoundError:
		print('File: '+filename+' does not exist.')
		continue

	try:
		if ccsvar=='mlotst010':
			filename = path+'ModelVerif_anom'+climstr+ccsvar+'_ecmf_'+str(modelyear)+\
				'_lat-20-80_lon120-260_'+str(year)+'.nc'
		else:
			filename = path+'ModelVerif_anom'+climstr+ccsvar+'_ecmf_'+str(modelyear)+\
				'_lat-20-80_lon0-360_'+str(year)+'.nc'
		print(filename)	
		ds = xr.open_dataset(filename,decode_cf=False)
		Overif = ds['Verif_ORAS']
		Gverif = ds['Verif']
		Omodel = ds['Data']
		time = pd.to_datetime(Overif.date.values) 
		Overif  = Overif.assign_coords(date=time)
		Gverif  = Gverif.assign_coords(date=time)
		Omodel  = Omodel.assign_coords(date=time)
	except FileNotFoundError:
		print('File: '+filename+' does not exist.')
		continue	


	try:
		AnegD[NnegCount:NnegCount+len(indneg),:,:,:] 	= Averif[indneg,:,:,:]
		AMnegD[NnegCount:NnegCount+len(indneg),:,:,:,:] = Amodel[indneg,:,:,:,:]
		OnegD[NnegCount:NnegCount+len(indneg),1:,:,:] 	= Overif[indneg,:,:,:]
		GnegD[NnegCount:NnegCount+len(indneg),1:,:,:] 	= Gverif[indneg,:,:,:]
		MnegD[NnegCount:NnegCount+len(indneg),1:,:,:,:] = Omodel[indneg,:,:,:,:]
		AnegD2[NnegCount:NnegCount+len(indneg),:,:,:] 	= Averif2[indneg,:,:,:]
		AMnegD2[NnegCount:NnegCount+len(indneg),:,:,:,:]= Amodel2[indneg,:,:,:,:]
	except NameError:
		nind, nlead, nens, nlat, nlon = Amodel.shape
		AnegD 	= xr.DataArray(np.full((NnegD,nlead,nlat,nlon),np.nan),dims=('time','leadtime','lat','lon'),
						coords={'leadtime':Averif.leadtime,'lat':Averif.lat,'lon':Averif.lon})
		AMnegD 	= xr.DataArray(np.full((NnegD,nlead,nens,nlat,nlon),np.nan),dims=('time','leadtime','number','lat','lon'),
						coords={'leadtime':Amodel.leadtime,'number':Amodel.number,'lat':Amodel.lat,'lon':Amodel.lon})
		AnegD2 	= AnegD.copy() 
		AMnegD2 = AMnegD.copy()
		nind, nlead, nens, nlat, nlon = Omodel.shape
		OnegD 	= xr.DataArray(np.full((NnegD,nlead+1,nlat,nlon),np.nan),dims=('time','leadtime','latitude','longitude'),
						coords={'leadtime':Averif.leadtime,'latitude':Gverif.latitude,'longitude':Gverif.longitude})
		GnegD 	= OnegD.copy() 
		MnegD 	= xr.DataArray(np.full((NnegD,nlead+1,nens,nlat,nlon),np.nan),dims=('time','leadtime','number','latitude','longitude'),
						coords={'leadtime':Amodel.leadtime,'number':Omodel.number,'latitude':Omodel.latitude,'longitude':Omodel.longitude})
		AnegD[NnegCount:NnegCount+len(indneg),:,:,:] 	= Averif[indneg,:,:,:]
		AMnegD[NnegCount:NnegCount+len(indneg),:,:,:,:] = Amodel[indneg,:,:,:,:]
		OnegD[NnegCount:NnegCount+len(indneg),1:,:,:] 	= Overif[indneg,:,:,:]
		GnegD[NnegCount:NnegCount+len(indneg),1:,:,:] 	= Gverif[indneg,:,:,:]
		MnegD[NnegCount:NnegCount+len(indneg),1:,:,:,:] = Omodel[indneg,:,:,:,:]
		AnegD2[NnegCount:NnegCount+len(indneg),:,:,:] 	= Averif2[indneg,:,:,:]
		AMnegD2[NnegCount:NnegCount+len(indneg),:,:,:,:]= Amodel2[indneg,:,:,:,:]
	NnegCount = NnegCount + len(indneg)

	try:
		AposD[NposCount:NposCount+len(indpos),:,:,:] 	= Averif[indpos,:,:,:]
		AMposD[NposCount:NposCount+len(indpos),:,:,:,:] = Amodel[indpos,:,:,:,:]
		OposD[NposCount:NposCount+len(indpos),1:,:,:] 	= Overif[indpos,:,:,:]
		GposD[NposCount:NposCount+len(indpos),1:,:,:] 	= Gverif[indpos,:,:,:]
		MposD[NposCount:NposCount+len(indpos),1:,:,:,:] = Omodel[indpos,:,:,:,:]
		AposD2[NposCount:NposCount+len(indpos),:,:,:] 	= Averif2[indpos,:,:,:]
		AMposD2[NposCount:NposCount+len(indpos),:,:,:,:]= Amodel2[indpos,:,:,:,:]
	except NameError:	
		nind, nlead, nens, nlat, nlon = Amodel.shape
		AposD 	= xr.DataArray(np.full((NposD,nlead,nlat,nlon),np.nan),dims=('time','leadtime','lat','lon'),
						coords={'leadtime':Averif.leadtime,'lat':Averif.lat,'lon':Averif.lon})
		AMposD 	= xr.DataArray(np.full((NposD,nlead,nens,nlat,nlon),np.nan),dims=('time','leadtime','number','lat','lon'),
						coords={'leadtime':Amodel.leadtime,'number':Amodel.number,'lat':Amodel.lat,'lon':Amodel.lon})
		AposD2 	= AposD.copy() 
		AMposD2 = AMposD.copy()
		nind, nlead, nens, nlat, nlon = Omodel.shape
		OposD 	= xr.DataArray(np.full((NposD,nlead+1,nlat,nlon),np.nan),dims=('time','leadtime','latitude','longitude'),
						coords={'leadtime':Averif.leadtime,'latitude':Gverif.latitude,'longitude':Gverif.longitude})
		GposD 	= OposD.copy() 
		MposD 	= xr.DataArray(np.full((NposD,nlead+1,nens,nlat,nlon),np.nan),dims=('time','leadtime','number','latitude','longitude'),
						coords={'leadtime':Amodel.leadtime,'number':Omodel.number,'latitude':Omodel.latitude,'longitude':Omodel.longitude})
		AposD[NposCount:NposCount+len(indpos),:,:,:] 	= Averif[indpos,:,:,:]
		AMposD[NposCount:NposCount+len(indpos),:,:,:,:] = Amodel[indpos,:,:,:,:]
		OposD[NposCount:NposCount+len(indpos),1:,:,:] 	= Overif[indpos,:,:,:]
		GposD[NposCount:NposCount+len(indpos),1:,:,:] 	= Gverif[indpos,:,:,:]
		MposD[NposCount:NposCount+len(indpos),1:,:,:,:] = Omodel[indpos,:,:,:,:]
		AposD2[NposCount:NposCount+len(indpos),:,:,:] 	= Averif2[indpos,:,:,:]
		AMposD2[NposCount:NposCount+len(indpos),:,:,:,:]= Amodel2[indpos,:,:,:,:]
	NposCount = NposCount + len(indpos)
 
print(NposD)



fileout = 'Composite_Distribution'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative'            
ds = xr.Dataset({'AnegD': AnegD,'AMnegD': AMnegD,'AnegD2': AnegD2,'AMnegD2': AMnegD2,'GnegD': GnegD,'OnegD': OnegD,'MnegD': MnegD})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 
fileout = 'Composite_Distribution'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive'            
ds = xr.Dataset({'AposD': AposD,'AMposD': AMposD,'AposD2': AposD2,'AMposD2': AMposD2,'GposD': GposD,'OposD': OposD,'MposD': MposD})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 


	