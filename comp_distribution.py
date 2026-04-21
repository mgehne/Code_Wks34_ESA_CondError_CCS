"""
Make model and verification processed output files for variables in the ecmf s2s forecasts.
"""
import numpy as np
import xarray as xr
import datetime
import scipy.signal.windows as ssw 

import tools as tls

"""
local scripts, if loading from a different directory include that with a '.' between
directory name and script name
"""

var = 'mlotst010' #'mlotst010'  # ewss, nsss, sst, tp, mlotst010, sav300, zos, t2m, u10, v10
varver = 'mlotst' #'mlotst'
varver_oras = 'mlotst_oras' #'mlotst_oras'

anom = True

modelyear = 2022

unitscale = 1

years = np.arange(2010,2019,1)
#years = [2002,2006,2007,2014,2015]
nyear = len(years)

#region_lats = [-20,80] 
#region_lons = [0,360] 
region_lats = [-20,80] 
region_lons = [120,260] 


nseed = 10 # number of seeds per initial date, except for control which only has one 
experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

fhrs = np.arange(0,24*47,24)
if var=='mlotst010' or var=='zos' or var=='sav300' or var=='t2m' or var=='sst':
	fhrs = np.arange(24,24*47,24)
fhrstrs = str(fhrs).zfill(3)
nfhrs = len(fhrs)

alldates = tls.get_ecmf_dates(modelyear)
regridder = tls.get_regridder_ecmf_verif(varver,var,modelyear,region_lats=region_lats,region_lons=region_lons,regrid_method='conservative') # regrid_method='conservative' #regrid_method='bilinear'
regridder_oras = tls.get_regridder_ecmf_oras(varver_oras,var,modelyear,region_lats=region_lats,region_lons=region_lons,regrid_method='conservative')

if anom==True:
	# read model climatology
	Clim = tls.read_ecmf_clim_smooth(var,modelyear,region_lats,region_lons)
	# read verification climatology
	Climver  = tls.read_verif_clim_smooth(varver,var,region_lats,region_lons)
	Climver2 = tls.read_oras_clim_smooth(varver_oras,var,region_lats,region_lons)
	print(Climver)

for yy in years:
	year = str(yy)
	print("processing year "+year)
	# choose part of the entire date set to process and save
	newdates = []
	datesclim = []
	for date in alldates:
		if date[0:4]==year:
			newdates.append(date)
		if date[0:4]=='2002':
			datesclim.append(date)	
	dates = newdates
	ndates = len(dates)

	if yy==np.min(years):
		doy = []
		for dc in datesclim:
			yyyy = int(int(dc)/10000)
			mmdd = int(dc) - yyyy*10000
			mon = int(mmdd/100)
			day = int(mmdd - mon*100)
			dt = datetime.datetime(2020,mon,day)
			doy.append(dt.timetuple().tm_yday)

	print("reading verification data:")
	dataver = tls.read_verif_data(varver,var,yy,region_lats,region_lons)
	print(dataver.min(), dataver.max())
	if ((varver_oras=='mlotst_oras') and (yy>2019)):
		ntim, nlat, nlon = dataver_oras_old.shape
		dataver_oras = xr.DataArray(np.zeros((len(dataver['time']),nlat,nlon)), dims=('time','latitude','longitude'),
							  coords={'time':dataver['time'],'latitude':dataver_oras_old['latitude'],'longitude':dataver_oras_old['longitude']})
	else:	
		dataver_oras = tls.read_oras_data(varver_oras,var,yy,region_lats,region_lons)
		dataver_oras_old = dataver_oras
	print(dataver_oras.min(), dataver_oras.max())
	if anom==True:
		dataver.squeeze()
		Climver.squeeze()
		dataver[0:366,:,:] = dataver[0:366,:,:] - Climver.values
		dimstmp = dataver[366::,:,:].shape
		dataver[366::,:,:] = dataver[366::,:,:] - Climver[0:dimstmp[0],:,:].values
		# adjust times to match model times
		dataver = dataver.assign_coords(time=dataver['time'].dt.floor('D'))
		dataver_oras.squeeze()
		Climver2.squeeze()
		dataver_oras[0:366,:,:] = dataver_oras[0:366,:,:] - Climver2.values
		dimstmp = dataver_oras[366::,:,:].shape
		dataver_oras[366::,:,:] = dataver_oras[366::,:,:] - Climver2[0:dimstmp[0],:,:].values
		# adjust times to match model times
		dataver_oras = dataver_oras.assign_coords(time=dataver_oras['time'].dt.floor('D'))
		print(dataver.min(), dataver.max())
		print(dataver_oras.min(), dataver_oras.max())

	print('loop through dates, seeds:')

	for dd, date in enumerate(dates):
		print('====================================')
		print('date: '+date)

		print('read control forecast '+ var+':')
		data = tls.read_ecmf_control(var, date, modelyear, region_lats, region_lons)
		if anom==True:
			print(data.shape)
			print(Clim.shape)
			nlead, nlat, lon = data.shape
			try:
				data.values = data.values - Clim[:,-nlead::,:,:].sel(date=datesclim[dd])
			except KeyError:
				data.values = data.values - Clim[:,-nlead::,:,:].sel(date=doy[dd])
		print(data.min(), data.max())

		print('read perturbed forecasts '+var+':')
		ens_data = tls.read_ecmf_ensemble(var, date, modelyear, region_lats, region_lons)
		if anom==True:
			print(ens_data.shape)
			try:
				ens_data.values = ens_data.values - Clim[:,-nlead::,:,:].sel(date=datesclim[dd]).expand_dims(dim={'number':ens_data['number']},axis=1)
			except KeyError:
				ens_data.values = ens_data.values - Clim[:,-nlead::,:,:].sel(date=doy[dd]).expand_dims(dim={'number':ens_data['number']},axis=1)

		try:
			DataAll
		except NameError:
			datatmp = tls.read_ecmf_control(var, date, modelyear, region_lats, region_lons)
			fulllat = datatmp['latitude']
			fulllon = datatmp['longitude']
			del datatmp
			dims = data.shape
			nlat = dims[1]
			nlon = dims[2]
			DataAll = xr.DataArray(np.full([len(dates), nfhrs, nseed+1, nlat, nlon],np.nan), 
				dims=['date', 'leadtime', 'number', 'latitude', 'longitude'], coords={'date': dates, 
				'leadtime': fhrs, 'number':np.arange(0, nseed+1, 1), 'latitude': data['latitude'], 'longitude': data['longitude']})
			DataVerAll = xr.DataArray(np.full([len(dates), nfhrs, nlat, nlon],np.nan), 
				dims=['date', 'leadtime', 'latitude', 'longitude'], coords={'date': dates, 
				'leadtime': fhrs, 'latitude': data['latitude'], 'longitude': data['longitude']})
			DataVerAll2 = xr.DataArray(np.full([len(dates), nfhrs, nlat, nlon],np.nan), 
				dims=['date', 'leadtime', 'latitude', 'longitude'], coords={'date': dates, 
				'leadtime': fhrs, 'latitude': data['latitude'], 'longitude': data['longitude']})	
		print(data.shape)

		try:
			DataAll[dd,:,0,:,:] = data.values
			DataAll[dd,:,1::,:,:] = ens_data.values	

			vertmp = np.squeeze(regridder(dataver.sel(time=data['time'])).values)
			vertmp = xr.DataArray(vertmp,dims=['time','latitude','longitude'],
									coords={'time':data['time'],'latitude':fulllat,'longitude':fulllon})
			DataVerAll[dd,:,:,:] = vertmp.sel(latitude=data['latitude'].values,longitude=data['longitude'].values).values
			print(np.nanmin(DataVerAll),np.nanmax(DataVerAll))
			vertmp = np.squeeze(regridder_oras(dataver_oras.sel(time=data['time'])).values)
			vertmp = xr.DataArray(vertmp,dims=['time','latitude','longitude'],
									coords={'time':data['time'],'latitude':fulllat,'longitude':fulllon})
			DataVerAll2[dd,:,:,:] = vertmp.sel(latitude=data['latitude'].values,longitude=data['longitude'].values).values
		except ValueError:
			continue	


	# save data and verification in netcdf file
	print('saving model processed output')
	fileout = 'ModelVerif_'+var+'_'+experiment+'_'+str(modelyear)+\
				'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+\
					'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+year
	if anom==True:
		fileout = 'ModelVerif_anom_smooth_'+var+'_'+experiment+'_'+str(modelyear)+\
				'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+\
					'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+year
	pathout = '/data/mgehne/S2S/MAPP/data/processed/'
	print('saving to file: '+pathout+fileout+'.nc')
	if (varver=='mlotst_oras' and yy>2019):
		ds = xr.Dataset({'Data': DataAll, 'Verif': DataVerAll})
	else:	
		ds = xr.Dataset({'Data': DataAll, 'Verif': DataVerAll, 'Verif_ORAS': DataVerAll2})
	ds.to_netcdf(pathout+fileout+".nc")
	ds.close()

	del DataAll, DataVerAll


