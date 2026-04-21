import xarray as xr
import numpy as np
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import tools as tls

#var = 'v10'
#varlabel = 'v10'

var = 'v10'
varlabel = var

anom = True
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

if var=='gh500':
    # # gh500 - sst/mld/ssh
    latMin = 20
    latMax = 60
    lonMin = 190
    lonMax = 230
if var=='v200':
    # v200 - sst/mld
    latMin = 30
    latMax = 60
    lonMin = 200
    lonMax = 240
if var=='u200':
    # u200 - sst/mld/ssh
    latMin = 20
    latMax = 60
    lonMin = 190
    lonMax = 230
if var=='t2m':    
    # t2m - sst/mld/ssh
    latMin = 20
    latMax = 40
    lonMin = 210
    lonMax = 240
if var=='ustarsfc':
    # ustarsfc - sst/mld/ssh
    latMin = 10
    latMax = 50
    lonMin = 190
    lonMax = 240
if var=='v10':
    # v10 - sst/mld/ssh
    # latMin = 10
    # latMax = 60
    # lonMin = 210
    # lonMax = 240
    latMin = 30
    latMax = 60
    lonMin = 220
    lonMax = 240
if var=='u10':
    # u10 - sst/mld/ssh
    latMin = 10
    latMax = 50
    lonMin = 190
    lonMax = 230


years = np.arange(2002,2020,1)
#years = [2002,2006,2007,2014,2015]

#if var=='v10' and anom==True:
#    years = np.append(np.arange(2002,2008),np.arange(2010,2022))

# avg_dict = {'1d1d':24*np.arange(1,2),'2d2d':24*np.arange(2,4),'3d3d':24*np.arange(3,6),'4d4d':24*np.arange(4,8),
#            '1w1w':24*np.arange(8,15),
#            '2w2w':24*np.arange(15,29),'3w3w':24*np.arange(22,43)}
# avg_dict = {'week1':24*np.arange(1,8),'week2':24*np.arange(8,15),'week3':24*np.arange(15,22),'week4':24*np.arange(22,29),
#             'week5':24*np.arange(29,36),
#             'week6':24*np.arange(36,43)}
# avg_dict = {'1d4d':24*np.arange(1,5)}
avg_dict = {'4d4d':24*np.arange(4,8)}

# read model and verification data from preprocessed files
path = '/data/mgehne/S2S/MAPP/data/processed/'

if anom==True:
    filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon0-360_????.nc')
else:
    filelist = glob.glob(path+'ModelVerif_'+var+'_ecmf_2022_lat0-60_lon130-290_????.nc')    
ds = xr.open_mfdataset(filelist)

model = ds['Data'].sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
verif = ds['Verif'].sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
weights = np.cos(np.deg2rad(verif['latitude']))

# attach time coordinate
time = pd.to_datetime(model.date.values) 
model  = model.assign_coords(date=time)
verif = verif.assign_coords(date=time)

print(model)

# compute difference between model forecast and verification
diff_verif = model - verif

# time series averaged over the NE Pacific
TS = diff_verif#.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)) #.mean(('latitude','longitude'))
print(TS)
#TS.load()

# Average lead times - output is a dictionary with length len(dict_avg) and each entry corresponding to lead/averaging time
# and the entry is a DataArray containing the absolute value of the averaged difference

print('average the lead times:')
TSavg = {}
for label in avg_dict.keys():
    print(label)
    tmp = np.abs(TS.sel(leadtime=avg_dict[label])).mean('leadtime')
    TSavg[label] = tmp.weighted(weights).mean(('latitude','longitude'))

#%% Compute sorted ensemble members conditioned on variable state for AE or PattCorr at a certain lead/average time
print('loop through dates to find sorted AE ensemble:')

for year in years:
    print("=====================================")
    print(year)
    for avg_time in avg_dict.keys():
        print("*************")
        print(avg_time)
        tmpO = TSavg[avg_time].sel(date=TS['date.year']==year)
        print(tmpO)
        
        Nsort = xr.DataArray(np.full([len(tmpO.date),len(tmpO.number)],np.nan), dims=('date','number'), 
                        coords={'date':tmpO['date'],'number':tmpO['number']})                
        print(Nsort.shape)
        
        for dd, date in enumerate(tmpO.date):
            print(date.values)
            aetmp = tmpO[dd,:]
            Nsort[dd,:] = aetmp.sortby(aetmp).number.values
            
        pathout = '/data/mgehne/S2S/MAPP/data/EnsCond/'
        if anom==True:
            fileout = 'Nsort_anom'+climstr+varlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_ERA5_'+avg_time+'_'+str(year)
        else:
            fileout = 'Nsort_'+varlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_ERA5_'+avg_time+'_'+str(year)    
    
        
        ds = xr.Dataset({'Nsort': Nsort})
        ds.to_netcdf(pathout+fileout+".nc")
        ds.close()  