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
#import geopandas as gpd
import matplotlib.pyplot as plt
from descartes import PolygonPatch
from shapely.geometry import Point, Polygon

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name
"""

Punitscale = 4 # to change to mm/d in the ecmf model
PunitscaleVer = 24*3600 # verification (ERA5)


pathverclim = '/data/mgehne/S2S/MAPP/data/'
# pathver = '/Projects/GLORYS/Dailies/monolevel/'
# if var in ['tp','u10','v10','t2m']: # use ERA5
# 	pathver = '/Projects/era5/Dailies/monolevel/'

#%% read model and verification data

def get_ecmf_dates(modelyear):
	filelist = glob.glob('/Projects/NMME/S2S/sst/ecmf/'+str(modelyear)+'/sst_daily_ecmf_cf_*.nc4')
	alldates = []
	for file in filelist:
		date = file[-12:-4]   # choose the unique dates in the filename yyyymmdd
		alldates.append(date)
	alldates.sort()
	del filelist

	return alldates

def read_ecmf_control(var, date, modelyear, region_lats=[-90,90],region_lons=[0,360]):

	if var=='ustarsfc':
		path = '/data/mgehne/S2S/MAPP/data/ecmf/'+str(modelyear)+'/'
		filebase = var+'_daily_ecmf_cf_'  
		filelist = glob.glob(path+filebase+date+'.nc')
		var='ustar'
	else:	
		path = '/Projects/NMME/S2S/'+var+'/ecmf/'+str(modelyear)+'/'
		filebase = var+'_daily_ecmf_cf_'  
		filelist = glob.glob(path+filebase+'*'+date+'.nc4')

	ds = xr.open_dataset(filelist[0])
	ds = ds.sortby('latitude',ascending=True)
	data = ds[var].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))
	
	if var=='tp':
		data[1::,:,:] = data[1::,:,:].values - data[0:-1,:,:].values
		data.values = np.where(data<0,0,data)
		data = data[1::,:,:].resample(time='1D').mean('time')
		data.values = data.values*Punitscale
		data.values = np.nan_to_num(data,False,0)
	ds.close()

	[nlead,nlat,nlon] = data.shape
	if var in ['u10','v10','ustar10']:
		if nlead>50:
			data = data[0::4,:,:]

	return data

def read_ecmf_ensemble(var, date, modelyear, region_lats=[-90,90],region_lons=[0,360]):
	
	if var=='ustarsfc':
		path = '/data/mgehne/S2S/MAPP/data/ecmf/'+str(modelyear)+'/'
		filebase = var+'_daily_ecmf_pf_'  
		filelist = glob.glob(path+filebase+date+'.nc')
		var='ustar'
	else:	
		path = '/Projects/NMME/S2S/'+var+'/ecmf/'+str(modelyear)+'/'
		filebase = var+'_daily_ecmf_pf_'  
		filelist = glob.glob(path+filebase+'*'+date+'.nc4')


	ds = xr.open_dataset(filelist[0])
	ds = ds.sortby('latitude',ascending=True)
	data = ds[var].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))
	
	if var=='tp':
		data[1::,:,:] = data[1::,:,:,:].values - data[0:-1,:,:,:].values
		data.values = np.where(data<0,0,data)
		data = data[1::,:,:,:].resample(time='1D').mean('time')
		data.values = data.values*Punitscale
		data.values = np.nan_to_num(data,False,0)
	ds.close()

	[nlead,nens,nlat,nlon] = data.shape
	if var in ['u10','v10','ustar10']:
		if nlead>50:
			data = data[0::4,:,:,:]

	return data	

def read_ecmf_control_level(var, date, level, modelyear, region_lats=[-90,90],region_lons=[0,360]):

	path = '/Projects/NMME/S2S/'+var+'/ecmf/'+str(modelyear)+'/'
	filebase = var+'_daily_ecmf_cf_'  
	filelist = glob.glob(path+filebase+'*'+date+'.nc4')

	ds = xr.open_dataset(filelist[0])
	ds = ds.sortby('latitude',ascending=True)
	data = ds[var].sel(level=level,latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))
	
	[nlead,nlat,nlon] = data.shape
	if var in ['u10','v10','ustar10']:
		if nlead>50:
			data = data[0::4,:,:]

	return data

def read_ecmf_ensemble_level(var, date, level, modelyear, region_lats=[-90,90],region_lons=[0,360]):
	
	path = '/Projects/NMME/S2S/'+var+'/ecmf/'+str(modelyear)+'/'
	filebase = var+'_daily_ecmf_pf_'  
	filelist = glob.glob(path+filebase+'*'+date+'.nc4')


	ds = xr.open_dataset(filelist[0])
	ds = ds.sortby('latitude',ascending=True)
	data = ds[var].sel(level=level,latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))

	[nlead,nens,nlat,nlon] = data.shape
	if var in ['u10','v10','ustar10']:
		if nlead>50:
			data = data[0::4,:,:,:]

	return data	

# read verification data
def read_verif_data(varver,var,yy,region_lats=[-90,90],region_lons=[0,360]):

	year =str(yy)
	pathver = '/Projects/GLORYS/Dailies/monolevel/'
	if var in ['tp','u10','v10','t2m','gh500','ustar10','ustarsfc','u200','v200']: # use ERA5
		#pathver = '/Projects/era5/Dailies/monolevel/'
		pathver = '/data/mgehne/era5/1p5/'

	if varver=='sst':
		filever = 'sst'
		varver = 'thetao'
	elif varver=='uwnd.10m':
		filever = 'uwnd.10m'
		varver = 'uwnd'
	elif varver=='vwnd.10m':
		filever = 'vwnd.10m'
		varver = 'vwnd'	 
	elif varver=='ustar.10m':
		filever = 'ustar.10m'
		varver = 'uwnd'	
	elif varver=='ustar.sfc':
		filever = 'ustar.sfc'
		varver = 'ustar'		
	elif varver=='air.2m':
		filever = 'air.2m'
		varver = 'air'   
	elif varver=='hgt500':
		filever = 'hgt500'
		varver = 'hgt' 
	elif varver=='uwnd200':
		filever = 'uwnd200'
		varver = 'uwnd' 
	elif varver=='vwnd200':
		filever = 'vwnd200'
		varver = 'vwnd' 		  	   
	else:
		filever = varver	
	if var in ['u10','v10','t2m','gh500','u200','v200','ustar10','ustarsfc']: # use ERA5
		filelistver = [pathver+filever+'.1p5.1x.'+year+'.nc', pathver+filever+'.1p5.1x.'+str(yy+1)+'.nc']
		print(filelistver)
		#dsver = xr.open_mfdataset(filelistver,combine='by_coords')
		dsver = xr.open_dataset(filelistver[0])
		dsver = dsver.rename({'lon':'longitude'})
		dsver = dsver.rename({'lat':'latitude'})
		dsver = dsver.sortby('latitude',ascending=True)	
		dsver1 = xr.open_dataset(filelistver[1])
		dsver1 = dsver1.rename({'lon':'longitude'})
		dsver1 = dsver1.rename({'lat':'latitude'})
		dsver1 = dsver1.sortby('latitude',ascending=True)	
		vertmp = dsver[varver].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
		vertmp1 = dsver1[varver].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))
		dataver	= xr.concat([vertmp,vertmp1],dim='time')
		del vertmp, vertmp1
		dsver1.close()
	elif var in ['tp']:
		file = 'prate.1x.1p5.2000-2022.nc'
		dsver = xr.open_dataset(pathver+file)
		dsver = dsver.rename({'lon':'longitude'})
		dsver = dsver.rename({'lat':'latitude'}) 
		dsver = dsver.sortby('latitude',ascending=True)	
		dataver = dsver[varver].sel(time=slice(year+'-01-01',str(yy+1)+'-12-31'),latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	elif varver in ['mld']:
		pathver = '/Projects/Air_Sea/jscott/GLORYS/Dailies/'
		#filelistver = [pathver+filever+'.0.01delta.daily.mean.'+year+'.NP.nc', pathver+filever+'.0.01delta.daily.mean.'+str(yy+1)+'.NP.nc']
		#dsver = xr.open_mfdataset(filelistver,combine='by_coords')
		file = filever+'.0.01delta.daily.mean.1993-2025.NP.nc'
		dsver = xr.open_dataset(pathver+file)
		dsver = dsver.sortby('latitude',ascending=True)
		#dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
		dataver = dsver[varver].sel(time=slice(year+'-01-01',str(yy+1)+'-12-31'),latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
		dataver.load()
		#print(dataver)
		dsver.close()
		time = dataver['time']
		dtime = pd.to_datetime(time.values)
		dtime = dtime - dt.timedelta(hours=12)
		dataver = dataver.assign_coords(time=dtime)
	else:
		filelistver = [pathver+filever+'.daily.mean.'+year+'.nc', pathver+filever+'.daily.mean.'+str(yy+1)+'.nc']
		dsver = xr.open_mfdataset(filelistver,combine='by_coords')
		dsver = dsver.sortby('latitude',ascending=True)
		dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
		dataver = dsver[varver].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
		dataver.load()
		#print(dataver)
		dsver.close()
		time = dataver['time']
		dtime = pd.to_datetime(time.values)
		dtime = dtime -dt.timedelta(hours=12)
		dataver = dataver.assign_coords(time=dtime)

	if var=='tp':
		dataver = dataver*PunitscaleVer
	if var=='sst':
		dataver = dataver + 273.15
	dataver.squeeze()	

	return dataver


def read_oras_data(varver,var,yy,region_lats=[-90,90],region_lons=[0,360]):

	year =str(yy)
	pathver = '/Projects/oras5/Dailies/monolevel/'
	if varver=='sst_oras':
		filever = varver
		varver = 'thetao_oras'
		pathver = '/data/mgehne/oras5/'
	elif varver=='mlotst':
		filever = 'mlotst'
		varver = 'mlotst_oras'
	else:
		filever = varver	
	filelistver = [pathver+filever+'.daily.mean.'+year+'.nc', pathver+filever+'.daily.mean.'+str(yy+1)+'.nc']
	dsver = xr.open_mfdataset(filelistver,combine='by_coords')
	dsver = dsver.sortby('latitude',ascending=True)
	dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
	dsver = dsver.sortby('longitude',ascending=True)
	dataver = dsver[varver].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	dataver.load()
	#print(dataver)
	dsver.close()
	time = dataver['time']
	# print(time)
	# dtime = pd.to_datetime(time.values)
	# dtime = dtime -dt.timedelta(hours=12)
	# dataver = dataver.assign_coords(time=dtime)

	if var=='tp':
		dataver = dataver*PunitscaleVer
	if var=='sst':
		dataver = dataver + 273.15

	dataver.squeeze()	

	return dataver


#%%
### read climatologies

def read_ecmf_clim(var, modelyear,region_lats=[-90,90],region_lons=[0,360]):
	# read model climatology
	pathclim = '/data/mgehne/S2S/MAPP/data/'
	fileclim = 'Clim_'+var+'_ecmf_'+str(modelyear)+'_lat-90-90_lon0-360.nc'
	ds = xr.open_dataset(pathclim+fileclim)
	ds = ds.sortby('latitude',ascending=True)
	Clim = ds['Clim'].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	ds.close()
	#if var=='tp':
	#	Clim = Clim*Punitscale
	return Clim

def read_ecmf_clim_smooth(var, modelyear,region_lats=[-90,90],region_lons=[0,360]):
	# read model climatology
	pathclim = '/data/mgehne/S2S/MAPP/data/'
	fileclim = 'ClimSmooth_'+var+'_ecmf_'+str(modelyear)+'_lat-90-90_lon0-360.nc'
	ds = xr.open_dataset(pathclim+fileclim)
	ds = ds.sortby('latitude',ascending=True)
	Clim = ds['Clim'].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	ds.close()
	#if var=='tp':
	#	Clim = Clim*Punitscale
	return Clim

def read_verif_clim(varver,var,region_lats=[-90,90],region_lons=[0,360]):
	# read verification climatology

	if varver=='sst':
		filever = 'thetao'
	elif varver=='uwnd.10m':
		filever = 'uwnd'
	elif varver=='vwnd.10m':
		filever = 'vwnd'
	elif varver=='ustar.10m':
		filever = 'uwnd'	
	elif varver=='ustar.sfc':
		filever = 'ustar'	
	elif varver=='air.2m':
		filever = 'air'
	elif varver=='hgt500':
		filever = 'hgt'
		varver = 'hgt.500' 	
	elif varver=='uwnd200':
		filever = 'uwnd'
		varver = 'uwnd200' 
	elif varver=='vwnd200':
		filever = 'vwnd'
		varver = 'vwnd200' 	
	else:
		filever = varver
	if var in ['tp','u10','v10','t2m','ustar10','ustarsfc','gh500','u200','v200']: # use ERA5
		dsver = xr.open_dataset(pathverclim+'Clim_'+varver+'_ERA5.nc')
		dsver = dsver.rename({'lon':'longitude'})
		dsver = dsver.rename({'lat':'latitude'})
		dsver = dsver.sortby('latitude',ascending=True)
	else:	
		dsver = xr.open_dataset(pathverclim+'Clim_'+varver+'_GLORYS.nc')
		try:
			lontmp  = dsver['longitude']
		except KeyError:
			dsver = dsver.rename({'lon':'longitude'})
			dsver = dsver.rename({'lat':'latitude'})
		dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
		dsver = dsver.sortby('latitude',ascending=True)
	Climver = dsver[filever].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	Climver = Climver.assign_coords(time=Climver['time.dayofyear'])
	Climver = Climver.rename({'time':'dayofyear'}) 
	Climver.load()
	dsver.close()
	if var=='tp':
		Climver = Climver*PunitscaleVer	
	if varver=='sst':
		Climver = Climver + 273.15	

	return Climver

def read_verif_clim_smooth(varver,var,region_lats=[-90,90],region_lons=[0,360]):
	# read verification climatology

	if varver=='sst':
		filever = 'thetao'
	elif varver=='uwnd.10m':
		filever = 'uwnd'
	elif varver=='vwnd.10m':
		filever = 'vwnd'
	elif varver=='ustar.10m':
		filever = 'uwnd'	
	elif varver=='ustar.sfc':
		filever = 'ustar'	
	elif varver=='air.2m':
		filever = 'air'
	elif varver=='hgt500':
		filever = 'hgt'
		varver = 'hgt500' 	
	elif varver=='uwnd200':
		filever = 'uwnd'
		varver = 'uwnd200' 
	elif varver=='vwnd200':
		filever = 'vwnd'
		varver = 'vwnd200' 	
	else:
		filever = varver
	if var in ['tp','u10','v10','t2m','ustar10','ustarsfc','gh500','u200','v200']: # use ERA5
		dsver = xr.open_dataset(pathverclim+'ClimSmooth_'+varver+'_ERA5.nc')
		dsver = dsver.rename({'lon':'longitude'})
		dsver = dsver.rename({'lat':'latitude'})
		dsver = dsver.sortby('latitude',ascending=True)
	else:	
		dsver = xr.open_dataset(pathverclim+'ClimSmooth_'+varver+'_GLORYS_orig.nc')
		try:
			lontmp  = dsver['longitude']
		except KeyError:
			dsver = dsver.rename({'lon':'longitude'})
			dsver = dsver.rename({'lat':'latitude'})
		dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
		dsver = dsver.sortby('latitude',ascending=True)
	Climver = dsver[filever].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	Climver = Climver.assign_coords(time=Climver['time.dayofyear'])
	Climver = Climver.rename({'time':'dayofyear'}) 
	Climver.load()
	dsver.close()
	if var=='tp':
		Climver = Climver*PunitscaleVer	
	if varver=='sst':
		Climver = Climver + 273.15	

	return Climver


def read_oras_clim(varver,var,region_lats=[-90,90],region_lons=[0,360]):
	# read verification climatology

	if varver=='sst_oras':
		filever = 'thetao_oras'
	elif varver=='mlotst_oras':
		filever	= 'mlotst_oras'
	else:
		filever = varver	

	dsver = xr.open_dataset(pathverclim+'Clim_'+varver+'_ORAS5.nc')
	dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
	dsver = dsver.sortby('latitude',ascending=True)
	dsver = dsver.sortby('longitude',ascending=True)
	Climver = dsver[filever].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	Climver = Climver.assign_coords(time=Climver['time.dayofyear'])
	Climver = Climver.rename({'time':'dayofyear'})
	Climver.load()
	dsver.close()

	if varver=='sst_oras':
		Climver = Climver + 273.15	

	return Climver

def read_oras_clim_smooth(varver,var,region_lats=[-90,90],region_lons=[0,360]):
	# read verification climatology

	if varver=='sst_oras':
		filever = 'thetao_oras'
	elif varver=='mlotst_oras':
		filever	= 'mlotst_oras'
	else:
		filever = varver	

	dsver = xr.open_dataset(pathverclim+'ClimSmooth_'+varver+'_ORAS5.nc')
	dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
	dsver = dsver.sortby('latitude',ascending=True)
	dsver = dsver.sortby('longitude',ascending=True)
	Climver = dsver[filever].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	Climver = Climver.assign_coords(time=Climver['time.dayofyear'])
	Climver = Climver.rename({'time':'dayofyear'})
	Climver.load()
	dsver.close()

	if varver=='sst_oras':
		Climver = Climver + 273.15	

	return Climver

def read_oisst_clim(varver,var,region_lats=[-90,90],region_lons=[0,360]):
	# read verification climatology

	filever = varver	
	print('open dataset')
	dsver = xr.open_dataset(pathverclim+'Clim_'+varver+'_OISSTv2.nc')
	print('change coordinate names')
	try:
		lontmp  = dsver['longitude']
	except KeyError:
		dsver = dsver.rename({'lon':'longitude'})
		dsver = dsver.rename({'lat':'latitude'})
	#dsver = dsver.assign_coords(longitude=(((dsver['longitude'] + 360) % 360)))
	print('sort coordinates')
	dsver = dsver.sortby('latitude',ascending=True)
	dsver = dsver.sortby('longitude',ascending=True)
	print('read data into array')
	Climver = dsver[filever].sel(latitude=slice(region_lats[0],region_lats[1]), longitude=slice(region_lons[0],region_lons[1]))	
	print('assign time coordinate')
	Climver = Climver.assign_coords(time=Climver['time.dayofyear'])
	print('change time coordinate name')
	Climver = Climver.rename({'time':'dayofyear'})
	#print('load data')
	#Climver.load()
	print('close dataset file')
	dsver.close()

	if varver=='sst':
		print('change units to K')
		Climver = Climver + 273.15	

	return Climver



#%% read error files

def read_ecmf_AE(var, dd, year, modelyear, region_lats, region_lons):
	path = '/data/mgehne/S2S/MAPP/data/AE/'
	filename = 'AE_'+var+'_ecmf_'+str(modelyear)+'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+str(year)+'.nc'

	ds = xr.open_dataset(path+filename)
	ae = ds['AE']
	ae = ae[dd,:,:]
	ds.close()

	return ae

##################################################################################################################################
#%% generate regridding array

def get_regridder_ecmf_verif(varver,var,modelyear,region_lats=[-90,90],region_lons=[0,360],regrid_method='conservative'):
	Clim = read_ecmf_clim(var,modelyear,region_lats,region_lons)
	Climver = read_verif_clim(varver,var,region_lats,region_lons)
	'''
	----------------------------------------------------------
	set up regridding weights for verification to model grid
	----------------------------------------------------------
	'''
	ds_out = xr.Dataset({
		"lat": (["latitude"], Clim['latitude']),
		"lon": (["longitude"], Clim['longitude'])})
	ds_in = xr.Dataset({
		"lat": (["latitude"], Climver['latitude']),
		"lon": (["longitude"], Climver['longitude'])})

	# high-resolution corners	
	lon_centers = Climver['longitude'].values
	lat_centers = Climver['latitude'].values
	dlon = lon_centers[1]-lon_centers[0]
	dlat = lat_centers[1]-lat_centers[0]
	lon_corners = np.full(len(lon_centers)+1,np.nan)
	lat_corners = np.full(len(lat_centers)+1,np.nan)
	lon_corners[1:-1] = 0.5*(lon_centers[:-1] + lon_centers[1:])
	lat_corners[1:-1] = 0.5* (lat_centers[:-1]+ lat_centers[1:])
	lon_corners[0] = lon_centers[0]-0.5*dlon
	lon_corners[-1] = lon_centers[-1]+0.5*dlon
	lat_corners[0] = lat_centers[0]-0.5*dlat
	lat_corners[-1] = lat_centers[-1]+0.5*dlat
	nlonc = len(lon_corners)
	nlatc = len(lat_corners)
	lon_corners = np.tile(lon_corners,[nlatc,1])
	lat_corners = np.transpose(np.tile(lat_corners,[nlonc,1]))
	ds_in["lon_b"] = xr.DataArray(data=lon_corners, dims=("y","x"))
	ds_in["lat_b"] = xr.DataArray(data=lat_corners, dims=("y","x"))
	ds_in = ds_in.assign_coords({"lon_b": ds_in["lon_b"], "lat_b": ds_in["lat_b"]})

	# low-resolution corners	
	lon_centers = Clim['longitude'].values
	lat_centers = Clim['latitude'].values
	dlon = lon_centers[1]-lon_centers[0]
	dlat = lat_centers[1]-lat_centers[0]
	lon_corners = np.full(len(lon_centers)+1,np.nan)
	lat_corners = np.full(len(lat_centers)+1,np.nan)
	lon_corners[1:-1] = 0.5*(lon_centers[:-1] + lon_centers[1:])
	lat_corners[1:-1] = 0.5* (lat_centers[:-1]+ lat_centers[1:])
	lon_corners[0] = lon_centers[0]-0.5*dlon
	lon_corners[-1] = lon_centers[-1]+0.5*dlon
	lat_corners[0] = lat_centers[0]-0.5*dlat
	lat_corners[-1] = lat_centers[-1]+0.5*dlat
	nlonc = len(lon_corners)
	nlatc = len(lat_corners)
	lon_corners = np.tile(lon_corners,[nlatc,1])
	lat_corners = np.transpose(np.tile(lat_corners,[nlonc,1]))
	ds_out["lon_b"] = xr.DataArray(data=lon_corners, dims=("y","x"))
	ds_out["lat_b"] = xr.DataArray(data=lat_corners, dims=("y","x"))
	ds_out = ds_out.assign_coords({"lon_b": ds_out["lon_b"], "lat_b": ds_out["lat_b"]})

	# make regridding weights
	regridder = xe.Regridder(ds_in, ds_out, regrid_method, periodic=True, reuse_weights=True)
	print(regridder)

	return regridder


def get_regridder_ecmf_oras(varver,var,modelyear,region_lats=[-90,90],region_lons=[0,360],regrid_method='conservative'):
	Clim = read_ecmf_clim(var,modelyear,region_lats,region_lons)
	Climver = read_oras_clim(varver,var,region_lats,region_lons)
	'''
	----------------------------------------------------------
	set up regridding weights for verification to model grid
	----------------------------------------------------------
	'''
	ds_out = xr.Dataset({
		"lat": (["latitude"], Clim['latitude']),
		"lon": (["longitude"], Clim['longitude'])})
	ds_in = xr.Dataset({
		"lat": (["latitude"], Climver['latitude']),
		"lon": (["longitude"], Climver['longitude'])})

	# high-resolution corners	
	lon_centers = Climver['longitude'].values
	lat_centers = Climver['latitude'].values
	dlon = lon_centers[1]-lon_centers[0]
	dlat = lat_centers[1]-lat_centers[0]
	lon_corners = np.full(len(lon_centers)+1,np.nan)
	lat_corners = np.full(len(lat_centers)+1,np.nan)
	lon_corners[1:-1] = 0.5*(lon_centers[:-1] + lon_centers[1:])
	lat_corners[1:-1] = 0.5* (lat_centers[:-1]+ lat_centers[1:])
	lon_corners[0] = lon_centers[0]-0.5*dlon
	lon_corners[-1] = lon_centers[-1]+0.5*dlon
	lat_corners[0] = lat_centers[0]-0.5*dlat
	lat_corners[-1] = lat_centers[-1]+0.5*dlat
	nlonc = len(lon_corners)
	nlatc = len(lat_corners)
	lon_corners = np.tile(lon_corners,[nlatc,1])
	lat_corners = np.transpose(np.tile(lat_corners,[nlonc,1]))
	ds_in["lon_b"] = xr.DataArray(data=lon_corners, dims=("y","x"))
	ds_in["lat_b"] = xr.DataArray(data=lat_corners, dims=("y","x"))
	ds_in = ds_in.assign_coords({"lon_b": ds_in["lon_b"], "lat_b": ds_in["lat_b"]})

	# low-resolution corners	
	lon_centers = Clim['longitude'].values
	lat_centers = Clim['latitude'].values
	dlon = lon_centers[1]-lon_centers[0]
	dlat = lat_centers[1]-lat_centers[0]
	lon_corners = np.full(len(lon_centers)+1,np.nan)
	lat_corners = np.full(len(lat_centers)+1,np.nan)
	lon_corners[1:-1] = 0.5*(lon_centers[:-1] + lon_centers[1:])
	lat_corners[1:-1] = 0.5* (lat_centers[:-1]+ lat_centers[1:])
	lon_corners[0] = lon_centers[0]-0.5*dlon
	lon_corners[-1] = lon_centers[-1]+0.5*dlon
	lat_corners[0] = lat_centers[0]-0.5*dlat
	lat_corners[-1] = lat_centers[-1]+0.5*dlat
	nlonc = len(lon_corners)
	nlatc = len(lat_corners)
	lon_corners = np.tile(lon_corners,[nlatc,1])
	lat_corners = np.transpose(np.tile(lat_corners,[nlonc,1]))
	ds_out["lon_b"] = xr.DataArray(data=lon_corners, dims=("y","x"))
	ds_out["lat_b"] = xr.DataArray(data=lat_corners, dims=("y","x"))
	ds_out = ds_out.assign_coords({"lon_b": ds_out["lon_b"], "lat_b": ds_out["lat_b"]})

	# make regridding weights
	regridder = xe.Regridder(ds_in, ds_out, regrid_method, periodic=True, reuse_weights=True)
	print(regridder)

	return regridder


def get_bins(var):
	bins = np.arange(-11,11,2)
	if var=='sst':
		bins = np.arange(-3,33,2)
	if var=='mlotst010':
		bins = np.arange(0,100,5)

	return bins	


#################################################################
#%% Shapefile masking functions below

# def load_shape_file(filepath):
#     """Loads the shape file desired to mask a grid.
#     Args:
#         filepath: Path to *.shp file
#     """
#     shpfile = gpd.read_file(filepath)
#     print("""Shapefile loaded. To prepare for masking, run the function
#         `select_shape`.""")
#     return shpfile

def select_shape(shpfile, category, name, plot=True):
    """Select the submask of interest from the shapefile.
    Args:
        shpfile: (*.shp) loaded through `load_shape_file`
        category: (str) header of shape file from which to filter shape.
            (Run print(shpfile) to see options)
        name: (str) name of shape relative to category.
        plot: (optional bool) if True, plot the polygon that will be masking.
    Returns:
        shapely polygon
    Example:
        from esmask.mask import load_shape_file, select_shape
        LME = load_shape_file('LMEs.shp')
        CalCS = select_shape(LME, 'LME_NAME', 'California Current')
    """
    s = shpfile
    polygon = s[s[category] == name]
    polygon = polygon.geometry[:].unary_union
    if plot:
        f, ax = plt.subplots()
        ax.add_patch(PolygonPatch(polygon, fc='#6699cc', ec='#6699cc',
                     alpha=0.5))
        ax.axis('scaled')
        plt.show()
    return polygon

def serial_mask(lon, lat, polygon):
    """Masks longitude and latitude by the input shapefile.
    Args:
        lon, lat: longitude and latitude grids.
            (use np.meshgrid if they start as 1D grids)
        polygon: output from `select_shape`. a shapely polygon of the region
                 you want to mask.
    Returns:
        mask: boolean mask with same dimensions as input grids.
    Resource:
       adapted from https://stackoverflow.com/questions/47781496/
                    python-using-polygons-to-create-a-mask-on-a-given-2d-grid
    """
    # You might need to change this...
    if ( (len(lon.shape) != 2) | (len(lat.shape) != 2) ):
        raise ValueError("""Please input a longitude and latitude *grid*.
            I.e., it should be of two dimensions.""")
    lon, lat = np.asarray(lon), np.asarray(lat)
    # convert to -180 to 180, as I expect most shapefiles are that way.
    lon[lon > 180] = lon[lon > 180] - 360
    lon1d, lat1d = lon.reshape(-1), lat.reshape(-1)
    # create list of all points in longitude and latitude.
    a = np.array([Point(x, y) for x, y in zip(lon1d, lat1d)], dtype=object)
    # loop through and check whether each point is inside polygon.
    mask = np.array([polygon.contains(point) for point in a])
    # reshape to input grid.
    mask = mask.reshape(lon.shape)
    return mask

def generate_mask_array(longitude, latitude, shpfile, region='California Current'):
	#regions = ['California Current']
	regions = [region]
	print('generating 2D meshgrid of lat/lon')
	lon, lat = np.meshgrid(longitude, latitude)
	#print('load shapefile')
	#shpfile = load_shape_file(shpfilepath)

	# indices = np.unique(shpfile['index']))
	# you could change i to be an array of indices associated 
	# with your regions
	for i, R in zip(np.arange(len(regions)), regions):
		print('extract region shape'+R)
		polygon = select_shape(shpfile, 'LME_NAME', R, plot=False)
		# longitude/latitude for your data.
		print(f"masking {R}...")
		Mask = serial_mask(lon, lat, polygon)
		# set integer for the given region.
		Mask = xr.DataArray(Mask, dims=['nlat', 'nlon']) # dims should be like your base data array you'll be masking
		# Assign NaNs outside of mask, and index within
		Mask = (Mask.where(Mask) + i).fillna(0)
		# Add masked region to master array.
		#finalMask = finalMask.fillna(0) + temp_mask
		# Make your zeros NaNs again.
		Mask = Mask.where(Mask > 0)

	return Mask	