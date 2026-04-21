import numpy as np
import xarray as xr
import pandas as pd
#import tools as tls

var = 'gh500' 
ccsvar = 'mlotst010'
atmvar = 'v10'

condlead = '1d4d'

# season = 'FMA'
# seasonmonths = [2,3,4]
season = 'MJJ'
seasonmonths = [5,6,7]

modelyear = 2022

anom = True # anomalies are used to compute the AE T/F - model output used are always anomalies
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

#years = [2002, 2003]
years = np.arange(modelyear-20,modelyear-2,1)
nyear = len(years)

experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'
pathout = '/data/mgehne/S2S/MAPP/data/Composite/'

if var=='gh500':
    # gh500 - sst/mld/ssh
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
NnegW = 0
NposW = 0
ND = 0
for year in years:
	print('=================')
	print(str(year)+'')
	try:
		filename = path+'ModelVerif_anom'+climstr+var+'_ecmf_'+str(modelyear)+\
			'_lat-20-80_lon0-360_'+str(year)+'.nc'
		ds = xr.open_dataset(filename)
		Averif = ds['Verif']
		Amodel = ds['Data']
		time = pd.to_datetime(Averif.date.values) 
		Averif  = Averif.assign_coords(date=time).rename({'longitude':'lon','latitude':'lat'})
		Amodel  = Amodel.assign_coords(date=time).rename({'longitude':'lon','latitude':'lat'})
		Averif = Averif.sel(date=Averif.date.dt.month.isin(seasonmonths))
		Amodel = Amodel.sel(date=Amodel.date.dt.month.isin(seasonmonths))
	except FileNotFoundError:
		print('File: '+filename+' does not exist.')
		continue
	weights = np.cos(np.deg2rad(Averif['lat'].sel(lat=slice(latMin,latMax))))
	Ats 	= Averif.sel(lat=slice(latMin,latMax),
					lon=slice(lonMin,lonMax)).weighted(weights).mean(('lat','lon'))
	AtsM 	= Amodel.sel(lat=slice(latMin,latMax),
					lon=slice(lonMin,lonMax)).weighted(weights).mean(('lat','lon'))
	try:
		filename = path+'ModelVerif_anom'+climstr+atmvar+'_ecmf_'+str(modelyear)+\
			'_lat-20-80_lon0-360_'+str(year)+'.nc'
		ds = xr.open_dataset(filename,decode_cf=False)
		Averif2 = ds['Verif'].rename({'longitude':'lon','latitude':'lat'})
		Amodel2 = ds['Data'].rename({'longitude':'lon','latitude':'lat'})
		time2 = pd.to_datetime(Averif2.date.values) 
		Averif2  = Averif2.assign_coords(date=time2)
		Amodel2  = Amodel2.assign_coords(date=time2)
		Averif2 = Averif2.sel(date=Averif2.date.dt.month.isin(seasonmonths))
		Amodel2 = Amodel2.sel(date=Amodel2.date.dt.month.isin(seasonmonths))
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
		ds = xr.open_dataset(filename)
		Overif = ds['Verif_ORAS']
		Gverif = ds['Verif']
		Omodel = ds['Data']
		time = pd.to_datetime(Overif.date.values) 
		Overif  = Overif.assign_coords(date=time)
		Gverif  = Gverif.assign_coords(date=time)
		Omodel  = Omodel.assign_coords(date=time)
		Overif = Overif.sel(date=Overif.date.dt.month.isin(seasonmonths))
		Gverif = Gverif.sel(date=Gverif.date.dt.month.isin(seasonmonths))
		Omodel = Omodel.sel(date=Omodel.date.dt.month.isin(seasonmonths))
	except FileNotFoundError:
		print('File: '+filename+' does not exist.')
		continue	

	indneg = np.where(Ats[:,0]<0)[0]
	indpos = np.where(Ats[:,0]>0)[0]
	indnegM = np.where(AtsM[:,0,:].mean('number')<0)[0]
	indposM = np.where(AtsM[:,0,:].mean('number')>0)[0]


	sortname = '/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_anom'+climstr+var+'_AE_'+\
		str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_ERA5_'+condlead+'_'+str(year)+'.nc'
	
	dsSort = xr.open_mfdataset(sortname)
	commondates = np.intersect1d(Amodel['date'],dsSort['date'])
	print(commondates)
	Nsort = dsSort['Nsort'].sel(date=commondates)
	print(Nsort)
	print(Nsort.min(), Nsort.max())

	Ngoodneg = Nsort[indneg,0:3].astype(int).load()
	Ngoodpos = Nsort[indpos,0:3].astype(int).load()
	Nbadneg  = Nsort[indneg,8::].astype(int).load()
	Nbadpos  = Nsort[indpos,8::].astype(int).load()
	Ngood = Nsort[:,0:3].astype(int).load()
	Nbad  = Nsort[:,8::].astype(int).load()

	# fileout = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative_'+str(year)            
	# ds = xr.Dataset({'indneg': indneg,'indnegM': indnegM,'time':time[indneg],'timeM':time[indnegM]})
	# ds.to_netcdf(pathout+fileout+".nc")
	# ds.close() 
	# fileout = 'Composite_Dates'+climstr+ccsvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive_'+str(year)            
	# ds = xr.Dataset({'indpos': indpos,'indposM': indposM,'time':time[indpos],'timeM':time[indposM]})
	# ds.to_netcdf(pathout+fileout+".nc")
	# ds.close() 

	Amodel.load()
	Omodel.load()
	Amodel2.load()

	try:
		AnegD 	= AnegD + np.sum(Averif[indneg,:,:,:],axis=0)
		AnegD2 	= AnegD2 + np.sum(Averif2[indneg,:,:,:],axis=0)
		OnegD 	= OnegD + np.sum(Overif[indneg,:,:,:],axis=0)
		GnegD 	= GnegD + np.sum(Gverif[indneg,:,:,:],axis=0)
		for ii, I in enumerate(indneg):
			AMnegDgood = AMnegDgood + Amodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values
		for ii, I in enumerate(indneg):
			AMnegDbad = AMnegDbad + Amodel[indneg[ii],:,Nbadneg[ii,:].values,:,:].values
		for ii, I in enumerate(indneg):
			AMnegDgood2 = AMnegDgood2 + Amodel2[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values
		for ii, I in enumerate(indneg):
			AMnegDbad2 = AMnegDbad2 + Amodel2[indneg[ii],:,Nbadneg[ii,:].values,:,:].values			
		for ii, I in enumerate(indneg):
			MnegDgood = MnegDgood + Omodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values	
		for ii, I in enumerate(indneg):
			MnegDbad = MnegDbad + Omodel[indneg[ii],:,Nbadneg[ii,:].values,:,:].values	
		for ii in range(1,len(indneg)):
			AMnegAEgood = AMnegAEgood + np.abs(Amodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Averif[indneg[ii],:,:,:]).values
		for ii in range(1,len(indneg)):
			AMnegAEbad = AMnegAEbad + np.abs(Amodel[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Averif[indneg[ii],:,:,:]).values
		for ii in range(1,len(indneg)):
			AMnegAEgood2 = AMnegAEgood2 + np.abs(Amodel2[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Averif2[indneg[ii],:,:,:]).values
		for ii in range(1,len(indneg)):
			AMnegAEbad2 = AMnegAEbad2 + np.abs(Amodel2[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Averif2[indneg[ii],:,:,:]).values
		for ii in range(1,len(indneg)):
			MnegAEgood = MnegAEgood + np.abs(Omodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Gverif[indneg[ii],:,:,:]).values
		for ii in range(1,len(indneg)):
			MnegAEbad = MnegAEbad +np.abs(Omodel[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Gverif[indneg[ii],:,:,:]).values	
	except NameError:
		AnegD 	= np.sum(Averif[indneg,:,:,:],axis=0)
		AnegD2 	= np.sum(Averif2[indneg,:,:,:],axis=0)
		OnegD 	= np.sum(Overif[indneg,:,:,:],axis=0)
		GnegD 	= np.sum(Gverif[indneg,:,:,:],axis=0)
		AMnegDgood 	= Amodel[indneg[0],:,Ngoodneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			AMnegDgood = AMnegDgood + Amodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values
		AMnegDbad 	= Amodel[indneg[0],:,Nbadneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			AMnegDbad = AMnegDbad + Amodel[indneg[ii],:,Nbadneg[ii,:].values,:,:].values
		AMnegDgood2 	= Amodel2[indneg[0],:,Ngoodneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			AMnegDgood2 = AMnegDgood2 + Amodel2[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values
		AMnegDbad2 	= Amodel2[indneg[0],:,Nbadneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			AMnegDbad2 = AMnegDbad2 + Amodel2[indneg[ii],:,Nbadneg[ii,:].values,:,:].values		
		MnegDgood 	= Omodel[indneg[0],:,Ngoodneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			MnegDgood = MnegDgood + Omodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:].values
		MnegDbad 	= Omodel[indneg[0],:,Nbadneg[0,:].values,:,:]
		for ii in range(1,len(indneg)):
			MnegDbad = MnegDbad + Omodel[indneg[ii],:,Nbadneg[ii,:].values,:,:].values	

		# error
		AMnegAEgood 	= np.abs(Amodel[indneg[0],:,Ngoodneg[0,:].values,:,:] - Averif[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			AMnegAEgood = AMnegAEgood + np.abs(Amodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Averif[indneg[ii],:,:,:]).values
		AMnegAEbad 	= np.abs(Amodel[indneg[0],:,Nbadneg[0,:].values,:,:] - Averif[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			AMnegAEbad = AMnegAEbad + np.abs(Amodel[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Averif[indneg[ii],:,:,:]).values
		AMnegAEgood2 	= np.abs(Amodel2[indneg[0],:,Ngoodneg[0,:].values,:,:] - Averif2[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			AMnegAEgood2 = AMnegAEgood2 + np.abs(Amodel2[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Averif2[indneg[ii],:,:,:]).values
		AMnegAEbad2 	= np.abs(Amodel2[indneg[0],:,Nbadneg[0,:].values,:,:] - Averif2[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			AMnegAEbad2 = AMnegAEbad2 + np.abs(Amodel2[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Averif2[indneg[ii],:,:,:]).values
		MnegAEgood 	= np.abs(Omodel[indneg[0],:,Ngoodneg[0,:].values,:,:] - Gverif[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			MnegAEgood = MnegAEgood + np.abs(Omodel[indneg[ii],:,Ngoodneg[ii,:].values,:,:] - Gverif[indneg[ii],:,:,:]).values
		MnegAEbad 	= np.abs(Omodel[indneg[0],:,Nbadneg[0,:].values,:,:] - Gverif[indneg[0],:,:,:])
		for ii in range(1,len(indneg)):
			MnegAEbad = MnegAEbad +np.abs(Omodel[indneg[ii],:,Nbadneg[ii,:].values,:,:] - Gverif[indneg[ii],:,:,:]).values
	NnegD = NnegD + len(indneg)

	try:
		AposD 	= AposD + np.sum(Averif[indpos,:,:,:],axis=0)
		AposD2 	= AposD2 + np.sum(Averif2[indpos,:,:,:],axis=0)
		OposD 	= OposD + np.sum(Overif[indpos,:,:,:],axis=0)
		GposD 	= GposD + np.sum(Gverif[indpos,:,:,:],axis=0)
		for ii, I in enumerate(indpos):
			AMposDgood = AMposDgood + Amodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values
		for ii, I in enumerate(indpos):
			AMposDbad = AMposDbad + Amodel[indpos[ii],:,Nbadpos[ii,:].values,:,:].values
		for ii, I in enumerate(indpos):
			AMposDgood2 = AMposDgood2 + Amodel2[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values
		for ii, I in enumerate(indpos):
			AMposDbad2 = AMposDbad2 + Amodel2[indpos[ii],:,Nbadpos[ii,:].values,:,:].values			
		for ii, I in enumerate(indpos):
			MposDgood = MposDgood + Omodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values	
		for ii, I in enumerate(indpos):
			MposDbad = MposDbad + Omodel[indpos[ii],:,Nbadpos[ii,:].values,:,:].values
		for ii in range(1,len(indpos)):
			AMposAEgood = AMposAEgood + np.abs(Amodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Averif[indpos[ii],:,:,:]).values
		for ii in range(1,len(indpos)):
			AMposAEbad = AMposAEbad + np.abs(Amodel[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Averif[indpos[ii],:,:,:]).values
		for ii in range(1,len(indpos)):
			AMposAEgood2 = AMposAEgood2 + np.abs(Amodel2[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Averif2[indpos[ii],:,:,:]).values
		for ii in range(1,len(indpos)):
			AMposAEbad2 = AMposAEbad2 + np.abs(Amodel2[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Averif2[indpos[ii],:,:,:]).values
		for ii in range(1,len(indpos)):
			MposAEgood = MposAEgood + np.abs(Omodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Gverif[indpos[ii],:,:,:]).values
		for ii in range(1,len(indpos)):
			MposAEbad = MposAEbad +np.abs(Omodel[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Gverif[indpos[ii],:,:,:]).values		
	except NameError:
		AposD 	= np.sum(Averif[indpos,:,:,:],axis=0)
		AposD2 	= np.sum(Averif2[indpos,:,:,:],axis=0)
		OposD 	= np.sum(Overif[indpos,:,:,:],axis=0)
		GposD 	= np.sum(Gverif[indpos,:,:,:],axis=0)
		AMposDgood = Amodel[indpos[0],:,Ngoodpos[0,:].values,:,:]
		for ii in range(1,len(indpos)):
			AMposDgood = AMposDgood + Amodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values
		AMposDbad = Amodel[indpos[0],:,Nbadpos[0,:].values,:,:]	
		for ii in range(1,len(indpos)):
			AMposDbad = AMposDbad + Amodel[indpos[ii],:,Nbadpos[ii,:].values,:,:].values
		AMposDgood2 = Amodel2[indpos[0],:,Ngoodpos[0,:].values,:,:]
		for ii in range(1,len(indpos)):
			AMposDgood2 = AMposDgood2 + Amodel2[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values
		AMposDbad2 = Amodel2[indpos[0],:,Nbadpos[0,:].values,:,:]	
		for ii in range(1,len(indpos)):
			AMposDbad2 = AMposDbad2 + Amodel2[indpos[ii],:,Nbadpos[ii,:].values,:,:].values	
		MposDgood = Omodel[indpos[0],:,Ngoodpos[0,:].values,:,:]		
		for ii in range(1,len(indpos)):
			MposDgood = MposDgood + Omodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:].values	
		MposDbad = Omodel[indpos[0],:,Nbadpos[0,:].values,:,:]		
		for ii in range(1,len(indpos)):
			MposDbad = MposDbad + Omodel[indpos[ii],:,Nbadpos[ii,:].values,:,:].values

		# error
		AMposAEgood 	= np.abs(Amodel[indpos[0],:,Ngoodpos[0,:].values,:,:] - Averif[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			AMposAEgood = AMposAEgood + np.abs(Amodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Averif[indpos[ii],:,:,:]).values
		AMposAEbad 	= np.abs(Amodel[indpos[0],:,Nbadpos[0,:].values,:,:] - Averif[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			AMposAEbad = AMposAEbad + np.abs(Amodel[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Averif[indpos[ii],:,:,:]).values
		AMposAEgood2 	= np.abs(Amodel2[indpos[0],:,Ngoodpos[0,:].values,:,:] - Averif2[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			AMposAEgood2 = AMposAEgood2 + np.abs(Amodel2[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Averif2[indpos[ii],:,:,:]).values
		AMposAEbad2 	= np.abs(Amodel2[indpos[0],:,Nbadpos[0,:].values,:,:] - Averif[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			AMposAEbad2 = AMposAEbad2 + np.abs(Amodel2[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Averif2[indpos[ii],:,:,:]).values
		MposAEgood 	= np.abs(Omodel[indpos[0],:,Ngoodpos[0,:].values,:,:] - Gverif[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			MposAEgood = MposAEgood + np.abs(Omodel[indpos[ii],:,Ngoodpos[ii,:].values,:,:] - Gverif[indpos[ii],:,:,:]).values
		MposAEbad 	= np.abs(Omodel[indpos[0],:,Nbadpos[0,:].values,:,:] - Gverif[indpos[0],:,:,:])
		for ii in range(1,len(indpos)):
			MposAEbad = MposAEbad +np.abs(Omodel[indpos[ii],:,Nbadpos[ii,:].values,:,:] - Gverif[indpos[ii],:,:,:]).values	
	NposD = NposD + len(indpos)

	try:
		AD 	= AD + np.sum(Averif,axis=0)
		AD2 = AD2 + np.sum(Averif2,axis=0)
		OD 	= OD + np.sum(Overif,axis=0)
		GD 	= GD + np.sum(Gverif,axis=0)
		ntim,nens = Ngood.shape
		for ii in range(0,ntim):
			AMDgood = AMDgood + Amodel[ii,:,Ngood[ii,:].values,:,:].values
		for ii in range(0,ntim):
			AMDbad = AMDbad + Amodel[ii,:,Nbad[ii,:].values,:,:].values
		for ii in range(0,ntim):
			AMDgood2 = AMDgood2 + Amodel2[ii,:,Ngood[ii,:].values,:,:].values
		for ii in range(0,ntim):
			AMDbad2 = AMDbad2 + Amodel2[ii,:,Nbad[ii,:].values,:,:].values			
		for ii in range(0,ntim):
			MDgood = MDgood + Omodel[ii,:,Ngood[ii,:].values,:,:].values	
		for ii in range(0,ntim):
			MDbad = MDbad + Omodel[ii,:,Nbad[ii,:].values,:,:].values
		for ii in range(1,ntim):
			AMAEgood = AMAEgood + np.abs(Amodel[ii,:,Ngood[ii,:].values,:,:] - Averif[ii,:,:,:]).values
		for ii in range(1,ntim):
			AMAEbad = AMAEbad + np.abs(Amodel[ii,:,Nbad[ii,:].values,:,:] - Averif[ii,:,:,:]).values
		for ii in range(1,ntim):
			AMAEgood2 = AMAEgood2 + np.abs(Amodel2[ii,:,Ngood[ii,:].values,:,:] - Averif2[ii,:,:,:]).values
		for ii in range(1,ntim):
			AMAEbad2 = AMAEbad2 + np.abs(Amodel2[ii,:,Nbad[ii,:].values,:,:] - Averif2[ii,:,:,:]).values
		for ii in range(1,ntim):
			MAEgood = MAEgood + np.abs(Omodel[ii,:,Ngood[ii,:].values,:,:] - Gverif[ii,:,:,:]).values
		for ii in range(1,ntim):
			MAEbad = MAEbad +np.abs(Omodel[ii,:,Nbad[ii,:].values,:,:] - Gverif[ii,:,:,:]).values	
	except NameError:
		AD 	= np.sum(Averif,axis=0)
		AD2 = np.sum(Averif2,axis=0)
		OD 	= np.sum(Overif,axis=0)
		GD 	= np.sum(Gverif,axis=0)
		ntim,nens = Ngood.shape
		AMDgood = Amodel[0,:,Ngood[0,:].values,:,:]
		for ii in range(1,ntim):
			AMDgood = AMDgood + Amodel[ii,:,Ngood[ii,:].values,:,:].values
		AMDbad = Amodel[0,:,Nbad[0,:].values,:,:]	
		for ii in range(1,ntim):
			AMDbad = AMDbad + Amodel[ii,:,Nbad[ii,:].values,:,:].values
		AMDgood2 = Amodel2[0,:,Ngood[0,:].values,:,:]
		for ii in range(1,ntim):
			AMDgood2 = AMDgood2 + Amodel2[ii,:,Ngood[ii,:].values,:,:].values
		AMDbad2 = Amodel2[0,:,Nbad[0,:].values,:,:]	
		for ii in range(1,ntim):
			AMDbad2 = AMDbad2 + Amodel2[ii,:,Nbad[ii,:].values,:,:].values	
		MDgood = Omodel[0,:,Ngood[0,:].values,:,:]		
		for ii in range(1,ntim):
			MDgood = MDgood + Omodel[ii,:,Ngood[ii,:].values,:,:].values	
		MDbad = Omodel[0,:,Nbad[0,:].values,:,:]		
		for ii in range(1,ntim):
			MDbad = MDbad + Omodel[ii,:,Nbad[ii,:].values,:,:].values

		# error
		AMAEgood 	= np.abs(Amodel[0,:,Ngood[0,:].values,:,:] - Averif[0,:,:,:])
		for ii in range(1,ntim):
			AMAEgood = AMAEgood + np.abs(Amodel[ii,:,Ngood[ii,:].values,:,:] - Averif[ii,:,:,:]).values
		AMAEbad 	= np.abs(Amodel[0,:,Nbad[0,:].values,:,:] - Averif[0,:,:,:])
		for ii in range(1,ntim):
			AMAEbad = AMAEbad + np.abs(Amodel[ii,:,Nbad[ii,:].values,:,:] - Averif[ii,:,:,:]).values
		AMAEgood2 	= np.abs(Amodel2[0,:,Ngood[0,:].values,:,:] - Averif2[0,:,:,:])
		for ii in range(1,ntim):
			AMAEgood2 = AMAEgood2 + np.abs(Amodel2[ii,:,Ngood[ii,:].values,:,:] - Averif2[ii,:,:,:]).values
		AMAEbad2 	= np.abs(Amodel2[0,:,Nbad[0,:].values,:,:] - Averif[0,:,:,:])
		for ii in range(1,ntim):
			AMAEbad2 = AMAEbad2 + np.abs(Amodel2[ii,:,Nbad[ii,:].values,:,:] - Averif2[ii,:,:,:]).values
		MAEgood 	= np.abs(Omodel[0,:,Ngood[0,:].values,:,:] - Gverif[0,:,:,:])
		for ii in range(1,ntim):
			MAEgood = MAEgood + np.abs(Omodel[ii,:,Ngood[ii,:].values,:,:] - Gverif[ii,:,:,:]).values
		MAEbad 	= np.abs(Omodel[0,:,Nbad[0,:].values,:,:] - Gverif[0,:,:,:])
		for ii in range(1,ntim):
			MAEbad = MAEbad +np.abs(Omodel[ii,:,Nbad[ii,:].values,:,:] - Gverif[ii,:,:,:]).values	
	ND = ND + ntim

print(ND) 
print(NnegD)
print(MnegDgood)

AposD 		= AposD/NposD
AMposDgood 	= AMposDgood/NposD
AMposDbad 	= AMposDbad/NposD
AposD2 		= AposD2/NposD
AMposDgood2 = AMposDgood2/NposD
AMposDbad2 	= AMposDbad2/NposD
GposD 		= GposD/NposD
OposD 		= OposD/NposD
MposDgood 	= MposDgood/NposD
MposDbad 	= MposDbad/NposD
AnegD 		= AnegD/NnegD
AMnegDgood 	= AMnegDgood/NnegD
AMnegDbad 	= AMnegDbad/NnegD
AnegD2 		= AnegD2/NnegD
AMnegDgood2 = AMnegDgood2/NnegD
AMnegDbad2 	= AMnegDbad2/NnegD
GnegD 		= GnegD/NnegD
OnegD 		= OnegD/NnegD
MnegDgood 	= MnegDgood/NnegD
MnegDbad 	= MnegDbad/NnegD

MDgood 	= MDgood/ND
MDbad 	= MDbad/ND
AD 		= AD/ND
AMDgood = AMDgood/ND
AMDbad 	= AMDbad/ND
AD2 	= AD2/ND
AMDgood2 = AMDgood2/ND
AMDbad2 = AMDbad2/ND
GD 		= GD/ND
OD 		= OD/ND
MDgood 	= MDgood/ND
MDbad 	= MDbad/ND

MnegAEgood 	= MnegAEgood/NnegD
MnegAEbad 	= MnegAEbad/NnegD
MposAEgood 	= MposAEgood/NnegD
MposAEbad 	= MposAEbad/NnegD
AMnegAEgood = AMnegAEgood/NnegD
AMnegAEbad 	= AMnegAEbad/NnegD
AMposAEgood = AMposAEgood/NnegD
AMposAEbad 	= AMposAEbad/NnegD
AMnegAEgood2 = AMnegAEgood2/NnegD
AMnegAEbad2 = AMnegAEbad2/NnegD
AMposAEgood2 = AMposAEgood2/NnegD
AMposAEbad2 = AMposAEbad2/NnegD

MAEgood = MAEgood/ND
MAEbad 	= MAEbad/ND
AMAEgood = AMAEgood/ND
AMAEbad = AMAEbad/ND
AMAEgood2 = AMAEgood2/ND
AMAEbad2 = AMAEbad2/ND

AMnegDgood = AMnegDgood.rename({'number':'numberNG'})
AMnegDbad = AMnegDbad.rename({'number':'numberNB'})
AMposDgood = AMposDgood.rename({'number':'numberPG'})
AMposDbad = AMposDbad.rename({'number':'numberPB'})
AMnegDgood2 = AMnegDgood2.rename({'number':'numberNG'})
AMnegDbad2 = AMnegDbad2.rename({'number':'numberNB'})
AMposDgood2 = AMposDgood2.rename({'number':'numberPG'})
AMposDbad2 = AMposDbad2.rename({'number':'numberPB'})
MnegDgood = MnegDgood.rename({'number':'numberNG'})
MnegDbad = MnegDbad.rename({'number':'numberNB'})
MposDgood = MposDgood.rename({'number':'numberPG'})
MposDbad = MposDbad.rename({'number':'numberPB'})

AMnegAEgood = AMnegAEgood.rename({'number':'numberNG'})
AMnegAEbad = AMnegAEbad.rename({'number':'numberNB'})
AMposAEgood = AMposAEgood.rename({'number':'numberPG'})
AMposAEbad = AMposAEbad.rename({'number':'numberPB'})
AMnegAEgood2 = AMnegAEgood2.rename({'number':'numberNG'})
AMnegAEbad2 = AMnegAEbad2.rename({'number':'numberNB'})
AMposAEgood2 = AMposAEgood2.rename({'number':'numberPG'})
AMposAEbad2 = AMposAEbad2.rename({'number':'numberPB'})
MnegAEgood = MnegAEgood.rename({'number':'numberNG'})
MnegAEbad = MnegAEbad.rename({'number':'numberNB'})
MposAEgood = MposAEgood.rename({'number':'numberPG'})
MposAEbad = MposAEbad.rename({'number':'numberPB'})

print(AMnegAEgood)

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_'+season            
ds = xr.Dataset({'AnegD': AnegD,'AMnegDgood': AMnegDgood,'AMnegDbad': AMnegDbad,\
				 'AnegD2': AnegD2,'AMnegDgood2': AMnegDgood2,'AMnegDbad2': AMnegDbad2,\
					'GnegD': GnegD,'OnegD': OnegD,'MnegDgood': MnegDgood,'MnegDbad': MnegDbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_'+season             
ds = xr.Dataset({'AposD': AposD,'AMposDgood': AMposDgood,'AMposDbad': AMposDbad,\
				 'AposD2': AposD2,'AMposDgood2': AMposDgood2,'AMposDbad2': AMposDbad2,\
				 'GposD': GposD,'OposD': OposD,'MposDgood': MposDgood,'MposDbad': MposDbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_goodbad_'+season             
ds = xr.Dataset({'AD': AD,'AMDgood': AMDgood,'AMDbad': AMDbad,\
				 'AD2': AD2,'AMDgood2': AMDgood2,'AMDbad2': AMDbad2,\
				 'GD': GD,'OD': OD,'MDgood': MDgood,'MDbad': MDbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_AE_'+season             
ds = xr.Dataset({'AMnegAEgood': AMnegAEgood,'AMnegAEbad': AMnegAEbad,\
				 'AMnegAEgood2': AMnegAEgood2,'AMnegAEbad2': AMnegAEbad2,\
				 'MnegAEgood': MnegAEgood,'MnegAEbad': MnegAEbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_AE_'+season             
ds = xr.Dataset({'AMposAEgood': AMposAEgood,'AMposAEbad': AMposAEbad,\
				 'AMposAEgood2': AMposAEgood2,'AMposAEbad2': AMposAEbad2,\
				 'MposAEgood': MposAEgood,'MposAEbad': MposAEbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_goodbad_AE_'+season             
ds = xr.Dataset({'AMAEgood': AMAEgood,'AMAEbad': AMAEbad,\
				 'AMAEgood2': AMAEgood2,'AMAEbad2': AMAEbad2,\
				 'MAEgood': MAEgood,'MAEbad': MAEbad})
ds.to_netcdf(pathout+fileout+".nc")
ds.close() 


	