"""
Compute the daily, lead-time dependent climatology for given variable in the ecmf s2s forecasts.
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

var = 'gh' #'gh'  # gh500
varver = 'hgt' #'hgt'    #  hgt500

level = 500 #500

anom = True

modelyear = 2022

unitscale = 1

#years = np.arange(2002,2022,1)
years = [2021]
nyear = len(years)

region_lats = [-20,80] 
region_lons = [0,360] 
#region_lats = [0,60] 
#region_lons = [130,290] 


nseed = 10 # number of seeds per initial date, except for control which only has one 
experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']
expnames = ['control','ensemble']  #['TRMM', 'control', 'ca_control']

fhrs = np.arange(0,24*47,24)
if var=='mlotst010' or var=='zos' or var=='sav300' or var=='t2m' or var=='sst':
	fhrs = np.arange(24,24*47,24)
fhrstrs = str(fhrs).zfill(3)
nfhrs = len(fhrs)

alldates = tls.get_ecmf_dates(modelyear)
#regridder = tls.get_regridder_ecmf_verif(varver,var,modelyear, regrid_method='conservative') # regrid_method='conservative' #regrid_method='bilinear'
#regridder_oras = tls.get_regridder_ecmf_oras(varver_oras,var,modelyear, regrid_method='conservative')

if anom==True:
	# read model climatology
	Clim = tls.read_ecmf_clim_smooth(var+str(level),modelyear,region_lats,region_lons)
	# read verification climatology
	Climver  = tls.read_verif_clim_smooth(varver+str(level),var+str(level))
	Climver = Climver.sel(level=level)

for yy in years:
	year = str(yy)
	print("processing year "+year)
	# choose part of the entire date set to process and save
	newdates = []
	datesclim = []
	for date in alldates:
		if date[0:4]==year:
			newdates.append(date)
		if date[0:4]==str(np.min(years)):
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
	dataver = tls.read_verif_data(varver+str(level),var+str(level),yy)
	dataver = dataver.sel(level=level)
	if anom==True:
		dataver.squeeze()
		Climver.squeeze()
		print(dataver.shape)
		print(Climver.shape)
		dataver[0:366,:,:] = dataver[0:366,:,:] - Climver.values
		dimstmp = dataver[366::,:,:].shape
		dataver[366::,:,:] = dataver[366::,:,:] - Climver[0:dimstmp[0],:,:].values
		# adjust times to match model times
		dataver = dataver.assign_coords(time=dataver['time'].dt.floor('D'))

	print('loop through dates, seeds:')

	for dd, date in enumerate(dates):
		print('====================================')
		print('date: '+date)

		print('read control forecast '+ var+':')
		data = tls.read_ecmf_control_level(var, date, level, modelyear, region_lats, region_lons)
		if anom==True:
			nlead, nlat, lon = data.shape
			try:
				data.values = data.values - Clim[:,-nlead::,:,:].sel(date=datesclim[dd])
			except KeyError:
				data.values = data.values - Clim[:,-nlead::,:,:].sel(date=doy[dd])	
		print(data.min(), data.max())

		print('read perturbed forecasts '+var+':')
		ens_data = tls.read_ecmf_ensemble_level(var, date, level, modelyear, region_lats, region_lons)
		if anom==True:
			try:
				ens_data.values = ens_data.values - Clim[:,-nlead::,:,:].sel(date=datesclim[dd]).expand_dims(dim={'number':ens_data['number']},axis=1)
			except KeyError:
				ens_data.values = ens_data.values - Clim[:,-nlead::,:,:].sel(date=doy[dd]).expand_dims(dim={'number':ens_data['number']},axis=1)	
			
		try:
			DataAll
		except NameError:
			datatmp = tls.read_ecmf_control_level(var, date, level, modelyear, [-90,90], [0,360])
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
			# DataVerAll2 = xr.DataArray(np.full([len(dates), nfhrs, nlat, nlon],np.nan), 
			# 	dims=['date', 'leadtime', 'latitude', 'longitude'], coords={'date': dates, 
			# 	'leadtime': fhrs, 'latitude': data['latitude'], 'longitude': data['longitude']})	
		print(data.shape)

		#try:
		DataAll[dd,:,0,:,:] = data.values
		DataAll[dd,:,1::,:,:] = ens_data.values	

		#vertmp = np.squeeze(regridder(dataver.sel(time=data['time'])).values)
				
		vertmp = np.squeeze(dataver.sel(time=(data['time']- np.timedelta64(1,'D'))).values)
		vertmp = xr.DataArray(vertmp,dims=['time','latitude','longitude'],
								coords={'time':data['time'],'latitude':fulllat,'longitude':fulllon})
		DataVerAll[dd,:,:,:] = vertmp.sel(latitude=data['latitude'].values,longitude=data['longitude'].values).values

			# vertmp = np.squeeze(regridder_oras(dataver_oras.sel(time=data['time'])).values)
			# vertmp = xr.DataArray(vertmp,dims=['time','latitude','longitude'],
			# 						coords={'time':data['time'],'latitude':fulllat,'longitude':fulllon})
			# DataVerAll2[dd,:,:,:] = vertmp.sel(latitude=data['latitude'].values,longitude=data['longitude'].values).values
		#except ValueError:
		#	continue	


	print(DataAll.max())
	print(DataVerAll.max())
	# save data and verification in netcdf file
	print('saving model processed output')
	fileout = 'ModelVerif_'+var+str(level)+'_'+experiment+'_'+str(modelyear)+\
				'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+\
					'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+year
	if anom==True:
		fileout = 'ModelVerif_anom_smooth_'+var+str(level)+'_'+experiment+'_'+str(modelyear)+\
				'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+\
					'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+year
	pathout = '/data/mgehne/S2S/MAPP/data/processed/'
	print('saving to file: '+pathout+fileout+'.nc')
	#ds = xr.Dataset({'Data': DataAll, 'Verif': DataVerAll, 'Verif_ORAS': DataVerAll2})
	ds = xr.Dataset({'Data': DataAll, 'Verif': DataVerAll})
	ds.to_netcdf(pathout+fileout+".nc")
	ds.close()

	bins = tls.get_bins(var)
	Dist = np.histogram(DataAll,bins=bins)
	DistVer = np.histogram(DataVerAll,bins=bins)

	print(Dist)
	print(DistVer)

	# # save spectra in netcdf file
	# print('saving distribution')
	# fileout = 'Distribution_'+var+'_'+experiment+'_'+str(modelyear)+\
	# 			'_lat'+str(region_lats[0])+'-'+str(region_lats[1])+\
	# 				'_lon'+str(region_lons[0])+'-'+str(region_lons[1])+'_'+year
	# pathout = '/data/mgehne/S2S/MAPP/data/'
	# print('saving distribution to file: '+pathout+fileout+'.nc')
	# ds = xr.Dataset({'Dist': Dist, 'DistVer': DistVer})
	# ds.to_netcdf(pathout+fileout+".nc")
	# ds.close()

	del DataAll, DataVerAll


