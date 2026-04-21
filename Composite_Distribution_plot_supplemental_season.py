import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
#import matplotlib.dates as mdates
#from matplotlib.patches import Rectangle, Polygon
import geopandas as gpd
import pandas as pd
#from descartes import PolygonPatch
import cartopy.crs as ccrs
import cartopy.mpl.ticker as cticker
from shapely.geometry.polygon import Polygon as sPolygon
import string

abc = list(string.ascii_lowercase)

plt.rcParams.update({'font.size': 7})

season = 'MJJ'

shpfile = gpd.read_file('LMEs66.shp')
ccs_polygon = shpfile[shpfile['LME_NAME'] == 'California Current']
ccs_polygon = ccs_polygon.geometry[9]
ccs_outline = ccs_polygon.exterior

xy = ccs_outline.xy
xy = np.transpose(np.array(xy))
xy = np.where(xy<0, 360+xy, xy)
print(xy)

import tools as tls

var = 'gh500' 
ccsvar = 'sst'
ccsvar2 = 'mlotst010'
atmvar = 'v10'

varL = "Z500"
ccsvarL = "SST"
ccsvar2L = "MLD"
atmvarL ="v10"

set = 'all'
verif = 'GLORYS'
posneg = 'negative'

condlead = '1d4d'

anom = True # anomalies are used to compute the AE T/F - model output used are always anomalies
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

modelyear = 2022
years = np.arange(modelyear-20,modelyear,1)
nyear = len(years)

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


## read in composites for all dates - no selection of ensemble members
fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative_'+season            
ds = xr.open_dataset(pathout+fileout+'.nc')
AnegD 	= ds.AnegD
AMnegD	= ds.AMnegD
AnegD2 	= ds.AnegD2
AMnegD2	= ds.AMnegD2
GnegD	= ds.GnegD
OnegD	= ds.OnegD
MnegD	= ds.MnegD

print(GnegD)

fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive_'+season            
ds = xr.open_dataset(pathout+fileout+'.nc')
AposD 	= ds.AposD
AMposD	= ds.AMposD
AposD2 	= ds.AposD2
AMposD2	= ds.AMposD2
GposD	= ds.GposD
OposD	= ds.OposD
MposD	= ds.MposD

AposD = AposD.rename({'lat':'latitude','lon':'longitude'})
AMposD = AMposD.rename({'lat':'latitude','lon':'longitude'})

AnegD = AnegD.rename({'lat':'latitude','lon':'longitude'})
AMnegD = AMnegD.rename({'lat':'latitude','lon':'longitude'})

AposD2 = AposD2.rename({'lat':'latitude','lon':'longitude'})
AMposD2 = AMposD2.rename({'lat':'latitude','lon':'longitude'})

AnegD2 = AnegD2.rename({'lat':'latitude','lon':'longitude'})
AMnegD2 = AMnegD2.rename({'lat':'latitude','lon':'longitude'})

fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_negative_'+season            
ds = xr.open_dataset(pathout+fileout+'.nc')
GnegD2	= ds.GnegD
OnegD2	= ds.OnegD
MnegD2	= ds.MnegD

fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_1d1d_positive_'+season            
ds = xr.open_dataset(pathout+fileout+'.nc')
GposD2	= ds.GposD
OposD2	= ds.OposD
MposD2	= ds.MposD

## read in composites with good and bad ensemble members
#fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar+'_Negative_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
AMnegDgood 	= ds.AMgood
AMnegDbad	= ds.AMbad  
AMnegDgood2 = ds.AM2good
AMnegDbad2	= ds.AM2bad
OMnegDgood	= ds.Mgood
OMnegDbad	= ds.Mbad

#fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar+'_Positive_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
AMposDgood 	= ds.AMgood
AMposDbad	= ds.AMbad
AMposDgood2 = ds.AM2good
AMposDbad2	= ds.AM2bad
OMposDgood	= ds.Mgood
OMposDbad	= ds.Mbad

AMposDgood = AMposDgood.rename({'lat':'latitude','lon':'longitude'})
AMposDbad = AMposDbad.rename({'lat':'latitude','lon':'longitude'})

AMnegDgood = AMnegDgood.rename({'lat':'latitude','lon':'longitude'})
AMnegDbad = AMnegDbad.rename({'lat':'latitude','lon':'longitude'})

AMposDgood2 = AMposDgood2.rename({'lat':'latitude','lon':'longitude'})
AMposDbad2 = AMposDbad2.rename({'lat':'latitude','lon':'longitude'})

AMnegDgood2 = AMnegDgood2.rename({'lat':'latitude','lon':'longitude'})
AMnegDbad2 = AMnegDbad2.rename({'lat':'latitude','lon':'longitude'})

##fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar2+'_Negative_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
OMnegDgood2	= ds.Mgood
OMnegDbad2	= ds.Mbad

#fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar2+'_Positive_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
OMposDgood2	= ds.Mgood
OMposDbad2	= ds.Mbad


## plot results
latMin = 10
latMax = 70
lonMin = 170
lonMax = 260

if posneg=='negative':
    ADreg   = AnegD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    ADreg2  = AnegD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    if set=='all':
        AMDreg  = AMnegD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
        AMDreg2  = AMnegD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
    elif set=='good':    
        AMDreg  = AMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNG',skipna=True)
        AMDreg2  = AMnegDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNG',skipna=True)
    elif set=='bad':    
        AMDreg   = AMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNB',skipna=True)
        AMDreg2   = AMnegDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNB',skipna=True)
    if verif=='GLORYS':
        GDreg   = GnegD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
        GDreg2   = GnegD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    elif verif=='ORAS':    
        GDreg   = OnegD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
        GDreg2  = OnegD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))

    print('compute distribution of means differences for good vs bad ensemble members:')
    nBS = 500

    print('-- stack arrays to create a single "sample" dimension for bootstrap --')
    tmpAMgood = AMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAM2good = AMnegDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOMgood = OMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOM2good = OMnegDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAMbad = AMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAM2bad = AMnegDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOMbad = OMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOM2bad = OMnegDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})

    nsample = tmpAMgood.sample.size
    # 1. Pre-generate all bootstrap indices at once
    # This creates a matrix of shape (nBS, n_subsample)
    n_subsample = round(nsample * 0.9)
    indices = np.random.randint(0, nsample, size=(nBS, n_subsample))
    indices_xr = xr.DataArray(indices, dims=['bootstrap', 'sample'])

    print('-- perform vectorized bootstrap sampling --')
    def fast_bootstrap(good, bad, indices_xr):
        """
        Computes the mean difference across all bootstrap iterations 
        using vectorized indexing.
        """
        # Use 'isel' with the 'sample' dimension to grab all bootstrap iterations
        # We rename the new dimension to 'bootstrap' to avoid conflicts
        diff = good.isel(sample=indices_xr).mean(dim='sample') - bad.isel(sample=indices_xr).mean(dim='sample')
        return diff

    # 2. Execute calculations (much faster than a loop)
    MedDistA  = fast_bootstrap(tmpAMgood, tmpAMbad, indices_xr)
    MedDistA2 = fast_bootstrap(tmpAM2good, tmpAM2bad, indices_xr)
    MedDistO  = fast_bootstrap(tmpOMgood, tmpOMbad, indices_xr)
    MedDistO2 = fast_bootstrap(tmpOM2good, tmpOM2bad, indices_xr)

    print('-- compute significance mask based on bootstrap distribution --')
    # 3. Vectorized Significance Masking
    def get_sig_mask(dist):
        # xarray's .quantile is highly optimized
        qs = dist.quantile([0.1, 0.5, 0.9], dim='bootstrap')
        q10, q50, q90 = qs.sel(quantile=0.1), qs.sel(quantile=0.5), qs.sel(quantile=0.9)
        
        # Mask where the interval crosses zero
        is_insignificant = (q10 < 0) & (q90 > 0)
        return q50.where(~is_insignificant, np.nan)

    GBdiffA = get_sig_mask(MedDistA)
    GBdiffO = get_sig_mask(MedDistO)
    GBdiffA2 = get_sig_mask(MedDistA2)
    GBdiffO2 = get_sig_mask(MedDistO2)

    if set=='all':
        MDreg   = MnegD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
        MDreg2   = MnegD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
    elif set=='good':    
        MDreg  = OMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNG',skipna=True)
    elif set=='bad':     
        MDreg   = OMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberNB',skipna=True)

if posneg=='positive':
    ADreg   = AposD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    ADreg2  = AposD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    if set=='all':
        AMDreg  = AMposD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
        AMDreg2 = AMposD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
    elif set=='good':    
        AMDreg  = AMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPG',skipna=True)
        AMDreg2 = AMposDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPG',skipna=True)
    elif set=='bad':    
        AMDreg   = AMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPB',skipna=True)
        AMDreg2  = AMposDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPB',skipna=True)
    if verif=='GLORYS':
        GDreg   = GposD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
        GDreg2  = GposD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
    elif verif=='ORAS':    
        GDreg   = OposD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))
        GDreg2  = OposD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax))

    print('compute distribution of means differences for good vs bad ensemble members:')
    nBS = 500

    tmpAMgood = AMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAM2good = AMposDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOMgood = OMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOM2good = OMposDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAMbad = AMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAM2bad = AMposDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOMbad = OMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOM2bad = OMposDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})

    nsample = tmpAMgood.sample.size

    # 1. Pre-generate all bootstrap indices at once
    # This creates a matrix of shape (nBS, n_subsample)
    n_subsample = round(nsample * 0.9)
    indices = np.random.randint(0, nsample, size=(nBS, n_subsample))
    indices_xr = xr.DataArray(indices, dims=['bootstrap', 'sample'])

    print('-- perform vectorized bootstrap sampling --')
    def fast_bootstrap(good, bad, indices_xr):
        """
        Computes the mean difference across all bootstrap iterations 
        using vectorized indexing.
        """
        # Use 'isel' with the 'sample' dimension to grab all bootstrap iterations
        # We rename the new dimension to 'bootstrap' to avoid conflicts
        diff = good.isel(sample=indices_xr).mean(dim='sample') - bad.isel(sample=indices_xr).mean(dim='sample')
        return diff

    # 2. Execute calculations (much faster than a loop)
    MedDistA  = fast_bootstrap(tmpAMgood, tmpAMbad, indices_xr)
    MedDistA2 = fast_bootstrap(tmpAM2good, tmpAM2bad, indices_xr)
    MedDistO  = fast_bootstrap(tmpOMgood, tmpOMbad, indices_xr)
    MedDistO2 = fast_bootstrap(tmpOM2good, tmpOM2bad, indices_xr)

    # 3. Vectorized Significance Masking
    def get_sig_mask(dist):
        # xarray's .quantile is highly optimized
        qs = dist.quantile([0.1, 0.5, 0.9], dim='bootstrap')
        q10, q50, q90 = qs.sel(quantile=0.1), qs.sel(quantile=0.5), qs.sel(quantile=0.9)
        
        # Mask where the interval crosses zero
        is_insignificant = (q10 < 0) & (q90 > 0)
        return q50.where(~is_insignificant, np.nan)

    GBdiffA = get_sig_mask(MedDistA)
    GBdiffO = get_sig_mask(MedDistO)
    GBdiffA2 = get_sig_mask(MedDistA2)
    GBdiffO2 = get_sig_mask(MedDistO2)

    if set=='all':
        MDreg   = MposD.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
        MDreg2  = MposD2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('number')
    elif set=='good':    
        MDreg  = OMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPG',skipna=True)
    elif set=='bad':     
        MDreg   = OMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean('numberPB',skipna=True)        

print(GDreg)

ADreg.values = np.where(ADreg<-100000,np.nan,ADreg)
ADreg2.values = np.where(ADreg2<-100000,np.nan,ADreg2)

#leadtimes = (24,(96,168),(168,336),(504,672))
leadtimes = (24,(24,96),(168,336),(504,672))
print(leadtimes)
#leadlabels = ['day '+str(int(leadtimes[0]/24)),str(int(leadtimes[1][0]/24))+'d'+str(int(leadtimes[1][1]/24)-int(leadtimes[1][0]/24)+1)+'d','week '+str(int(leadtimes[2][1]/24/7)),'week '+str(int(leadtimes[3][1]/24/7))]
leadlabels = ['day '+str(int(leadtimes[0]/24)),str(int(leadtimes[1][0]/24))+'d'+str(int(leadtimes[1][1]/24)-int(leadtimes[1][0]/24)+1)+'d','week '+str(int(leadtimes[2][1]/24/7)),'week '+str(int(leadtimes[3][1]/24/7))]

ytickF = []
it = 0
titles = []
if ccsvar=='sst':   
    levels  = np.arange(-0.45,0.5,0.1)
    levelsD = np.arange(-0.22,0.23,0.04)
    levelsDgb = np.arange(-0.11,0.12,0.02) #np.arange(-0.022,0.023,0.004)
if ccsvar2=='mlotst010':   
    levels2  = np.arange(-9,10,2)
    levelsD2 = np.arange(-4.5,5,1)
    levelsDgb2 = np.arange(-2.2,2.3,0.4)  #np.arange(-0.45,0.5,0.1)    
if var=='gh500':
    levelsZ = np.arange(-95,100,10)
    levelsZD = np.arange(-13,14,2)
if atmvar=='v10':
    levelsZ2 = np.arange(-2.25,2.5,0.5)
    levelsZD2 = np.arange(-0.65,0.7,0.1) 

lw = 1

ncols = 4

SMALL_SIZE = 12
MEDIUM_SIZE = 14
BIGGER_SIZE = 16
colorbarsize = 8

plt.rc('font', size=SMALL_SIZE)          # controls default text sizes
plt.rc('axes', titlesize=SMALL_SIZE)     # fontsize of the axes title
plt.rc('axes', labelsize=MEDIUM_SIZE)    # fontsize of the x and y labels
plt.rc('xtick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('ytick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('legend', fontsize=SMALL_SIZE)    # legend fontsize
plt.rc('figure', titlesize=BIGGER_SIZE)  # fontsize of the figure title

fig, axs = plt.subplots(ncols=ncols,nrows=4,figsize=(19, 11),subplot_kw=dict(projection=ccrs.PlateCarree(central_longitude=180)))
for lead in np.arange(2,4,1):
    print(lead)
    if type(leadtimes[lead-1]) is int:
        MDpercent = MDreg.sel(leadtime=leadtimes[lead-1]) - GDreg.sel(leadtime=leadtimes[lead-1])
        AMDpercent = AMDreg.sel(leadtime=leadtimes[lead-1]) - ADreg.sel(leadtime=leadtimes[lead-1])
        MDpercent2 = MDreg2.sel(leadtime=leadtimes[lead-1]) - GDreg2.sel(leadtime=leadtimes[lead-1])
        AMDpercent2 = AMDreg2.sel(leadtime=leadtimes[lead-1]) - ADreg2.sel(leadtime=leadtimes[lead-1])
        ics=axs[3,lead-2].contourf(GBdiffO['longitude'],GBdiffO['latitude'],GBdiffO.sel(leadtime=leadtimes[lead-1]),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsDgb,cmap='RdBu_r', extend="both")
        icsD=axs[2,lead-2].contourf(MDreg['longitude'],MDreg['latitude'],MDpercent,transform=ccrs.PlateCarree(central_longitude=0),\
                                    levels=levelsD,cmap='RdBu_r', extend="both") 
        icsA=axs[1,lead-2].contourf(GBdiffA['longitude'],GBdiffA['latitude'],GBdiffA.sel(leadtime=leadtimes[lead-1]),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD,cmap='RdBu_r', extend="both") 
        icsAD=axs[0,lead-2].contourf(AMDreg['longitude'],AMDreg['latitude'],AMDpercent,transform=ccrs.PlateCarree(central_longitude=0),\
                                     levels=levelsZD,cmap='RdBu_r', extend="both")
        ics2=axs[3,lead-2+2].contourf(GBdiffO2['longitude'],GBdiffO2['latitude'],GBdiffO2.sel(leadtime=leadtimes[lead-1]),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsDgb2,cmap='RdBu_r', extend="both")
        icsD2=axs[2,lead-2+2].contourf(MDreg2['longitude'],MDreg2['latitude'],MDpercent2,transform=ccrs.PlateCarree(central_longitude=0),\
                                    levels=levelsD2,cmap='RdBu_r', extend="both") 
        icsA2=axs[1,lead-2+2].contourf(GBdiffA2['longitude'],GBdiffA2['latitude'],GBdiffA2.sel(leadtime=leadtimes[lead-1]),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD2,cmap='RdBu_r', extend="both") 
        icsAD2=axs[0,lead-2+2].contourf(AMDreg['longitude'],AMDreg['latitude'],AMDpercent2,transform=ccrs.PlateCarree(central_longitude=0),\
                                     levels=levelsZD2,cmap='RdBu_r', extend="both")
    else:
        leadtt = leadtimes[lead-1]
        MDpercent = MDreg.sel(leadtime=slice(leadtt[0],leadtt[1])) - GDreg.sel(leadtime=slice(leadtt[0],leadtt[1]))
        AMDpercent = AMDreg.sel(leadtime=slice(leadtt[0],leadtt[1])) - ADreg.sel(leadtime=slice(leadtt[0],leadtt[1]))
        MDpercent2 = MDreg2.sel(leadtime=slice(leadtt[0],leadtt[1])) - GDreg2.sel(leadtime=slice(leadtt[0],leadtt[1]))
        AMDpercent2 = AMDreg2.sel(leadtime=slice(leadtt[0],leadtt[1])) - ADreg2.sel(leadtime=slice(leadtt[0],leadtt[1]))
        ics=axs[3,lead-2].contourf(GBdiffO['longitude'],GBdiffO['latitude'],GBdiffO.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsDgb,cmap='RdBu_r', extend="both")
        icsD=axs[2,lead-2].contourf(MDreg['longitude'],MDreg['latitude'],MDpercent.mean('leadtime'),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsD,cmap='RdBu_r', extend="both") 
        icsA=axs[1,lead-2].contourf(GBdiffA['longitude'],GBdiffA['latitude'],GBdiffA.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD,cmap='RdBu_r', extend="both") 
        icsAD=axs[0,lead-2].contourf(AMDreg['longitude'],AMDreg['latitude'],AMDpercent.mean('leadtime'),\
                                     transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD,cmap='RdBu_r', extend="both") 
        ics2=axs[3,lead-2+2].contourf(GBdiffO2['longitude'],GBdiffO2['latitude'],GBdiffO2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsDgb2,cmap='RdBu_r', extend="both")
        icsD2=axs[2,lead-2+2].contourf(MDreg2['longitude'],MDreg2['latitude'],MDpercent2.mean('leadtime'),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsD2,cmap='RdBu_r', extend="both") 
        icsA2=axs[1,lead-2+2].contourf(GBdiffA2['longitude'],GBdiffA2['latitude'],GBdiffA2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD2,cmap='RdBu_r', extend="both") 
        icsAD2=axs[0,lead-2+2].contourf(AMDreg2['longitude'],AMDreg2['latitude'],AMDpercent2.mean('leadtime'),\
                                     transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD2,cmap='RdBu_r', extend="both")  
    titles.append(leadlabels[lead-1])  
    if (lead)>2:  
        ytickF.append(it)
    it = it + 1 
     
print(titles)     

for i, ax in enumerate(axs.ravel()): 
    ax.coastlines(zorder=3,linewidth=0.5)         
    # Longitude labels
    ax.set_xticks(np.arange(lonMin,lonMax,20), crs=ccrs.PlateCarree())
    lon_formatter = cticker.LongitudeFormatter()
    ax.xaxis.set_major_formatter(lon_formatter)
    # Latitude labels
    ax.set_yticks(np.arange(latMin,latMax,10), crs=ccrs.PlateCarree())
    lat_formatter = cticker.LatitudeFormatter()
    ax.yaxis.set_major_formatter(lat_formatter)
    if i in [0,1]:
        ax.set_title(abc[i]+') Model - ERA55 '+varL+' '+titles[i], loc='left')
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if i in ytickF:
            ax.set_yticklabels('') 
    elif i in [2,3]:
        ax.set_title(abc[i]+') Model - ERA55 '+atmvarL+' '+titles[i-2], loc='left')
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')         
    elif i in [4,5]:
        ax.set_title(abc[i]+') good - poor '+varL+' '+titles[i-4], loc='left')  
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if (i-ncols) in ytickF:
            ax.set_yticklabels('') 
    elif i in [6,7]:
        ax.set_title(abc[i]+') good - poor '+atmvarL+' '+titles[i-6], loc='left')  
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')         
    elif i in [8,9]:
        ax.set_title(abc[i]+') Model - '+verif+' '+ccsvarL+' '+titles[i-8], loc='left') 
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if (i-ncols*2) in ytickF:
            ax.set_yticklabels('')
    elif i in [10,11]:
        ax.set_title(abc[i]+') Model - '+verif+' '+ccsvar2L+' '+titles[i-10], loc='left') 
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')        
    elif i in [12,13]:
        ax.set_title(abc[i]+') good - poor '+ccsvarL+' '+titles[i-12], loc='left') 
        if (i-ncols*3) in ytickF:
            ax.set_yticklabels('')
    elif i in [14,15]:
        ax.set_title(abc[i]+') good - poor '+ccsvar2L+' '+titles[i-14], loc='left') 
        ax.set_yticklabels('')        

    ax.add_geometries([ccs_polygon], crs=ccrs.PlateCarree(), facecolor='none', edgecolor='black', alpha=0.8, zorder=3, linewidth=0.5)
    ax.grid()

    # Adjust the location of the subplots on the page to make room for the colorbar
    fig.subplots_adjust(bottom=0.05, top=0.95, left=0.05, right=0.9, wspace=0.25, hspace=0.05)          
    # Add a colorbar axis to the right of the graph

    cbar_ax = fig.add_axes([0.458, 0.31, 0.01, 0.15])
    cbar    =fig.colorbar(icsD, cax=cbar_ax, orientation='vertical')
    cbar.ax.tick_params(labelsize=colorbarsize) 
    cbar.ax.set_title('K')
    cbar_ax = fig.add_axes([0.458, 0.07, 0.01, 0.15])
    cbarD   =fig.colorbar(ics, cax=cbar_ax, orientation='vertical')
    cbarD.ax.tick_params(labelsize=colorbarsize) 
    cbarD.ax.set_title('K')
    cbar_axA = fig.add_axes([0.458, 0.75, 0.01, 0.15])
    cbarA   =fig.colorbar(icsAD, cax=cbar_axA, orientation='vertical')
    cbarA.ax.tick_params(labelsize=colorbarsize) 
    cbarA.ax.set_title('m')
    cbar_axA = fig.add_axes([0.458, 0.54, 0.01, 0.15])
    cbarAD  =fig.colorbar(icsA, cax=cbar_axA, orientation='vertical')
    cbarAD.ax.tick_params(labelsize=colorbarsize) 
    cbarAD.ax.set_title('m')

    cbar_ax = fig.add_axes([0.908, 0.31, 0.01, 0.15])
    cbar2    =fig.colorbar(icsD2, cax=cbar_ax, orientation='vertical')
    cbar2.ax.tick_params(labelsize=colorbarsize) 
    cbar2.ax.set_title('m')
    cbar_ax = fig.add_axes([0.908, 0.07, 0.01, 0.15])
    cbarD2   =fig.colorbar(ics2, cax=cbar_ax, orientation='vertical')
    cbarD2.ax.tick_params(labelsize=colorbarsize) 
    cbarD2.ax.set_title('m')
    cbar_axA = fig.add_axes([0.908, 0.75, 0.01, 0.15])
    cbarA2   =fig.colorbar(icsAD2, cax=cbar_axA, orientation='vertical')
    cbarA2.ax.tick_params(labelsize=colorbarsize) 
    cbarA2.ax.set_title('m s-1')
    cbar_axA = fig.add_axes([0.908, 0.54, 0.01, 0.15])
    cbarAD2  =fig.colorbar(icsA2, cax=cbar_axA, orientation='vertical')
    cbarAD2.ax.tick_params(labelsize=colorbarsize) 
    cbarAD2.ax.set_title('m s-1')

    #plt.redraw_in_frame()
    fname = 'plots/Composites/S5_SigDiff_Composite'+climstr+'on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+\
        '_'+condlead+'_'+posneg+'_bias_'+verif+'_'+season+'.png'    
    plt.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')