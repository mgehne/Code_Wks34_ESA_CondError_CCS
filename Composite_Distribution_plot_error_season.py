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

set = 'good'
verif = 'GLORYS'
posneg = 'positive'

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


## read in composites with good and bad ensemble members
#fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'\
#+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_'+season 
fileout = 'LargeArray_'+var+'_'+ccsvar+'_Negative_'+season           
ds = xr.open_dataset(pathout+fileout+'.nc')
AMnegDgood 	= ds.AMgood
AMnegDbad	= ds.AMbad
AMnegDgood2 = ds.AM2good
AMnegDbad2	= ds.AM2bad
OMnegDgood	= ds.Mgood
OMnegDbad	= ds.Mbad

AMnegAEgood = ds.AMAEgood
AMnegAEbad	= ds.AMAEbad
AMnegAEgood2 = ds.AM2AEgood
AMnegAEbad2	= ds.AM2AEbad
OMnegAEgood	= ds.MAEgood
OMnegAEbad	= ds.MAEbad

#fileout = 'Composite'+climstr+ccsvar+'_'+atmvar+'_on_'+var+'_'\
#+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar+'_Positive_'+season 
ds = xr.open_dataset(pathout+fileout+'.nc')
AMposDgood 	= ds.AMgood
AMposDbad	= ds.AMbad
AMposDgood2 = ds.AM2good
AMposDbad2	= ds.AM2bad
OMposDgood	= ds.Mgood
OMposDbad	= ds.Mbad

AMposAEgood = ds.AMAEgood
AMposAEbad	= ds.AMAEbad
AMposAEgood2 = ds.AM2AEgood
AMposAEbad2	= ds.AM2AEbad
OMposAEgood	= ds.MAEgood
OMposAEbad	= ds.MAEbad

AMposDgood = AMposDgood.rename({'lat':'latitude','lon':'longitude'})
AMposDbad = AMposDbad.rename({'lat':'latitude','lon':'longitude'})

AMnegDgood = AMnegDgood.rename({'lat':'latitude','lon':'longitude'})
AMnegDbad = AMnegDbad.rename({'lat':'latitude','lon':'longitude'})

AMposDgood2 = AMposDgood2.rename({'lat':'latitude','lon':'longitude'})
AMposDbad2 = AMposDbad2.rename({'lat':'latitude','lon':'longitude'})

AMnegDgood2 = AMnegDgood2.rename({'lat':'latitude','lon':'longitude'})
AMnegDbad2 = AMnegDbad2.rename({'lat':'latitude','lon':'longitude'})

#fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'\
#+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_negative_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar2+'_Negative_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
OMnegDgood2	= ds.Mgood
OMnegDbad2	= ds.Mbad
OMnegAEgood2 = ds.MAEgood
OMnegAEbad2	 = ds.MAEbad

#fileout = 'Composite'+climstr+ccsvar2+'_'+atmvar+'_on_'+var+'_'\
#+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+'_'+condlead+'_positive_goodbad_'+season            
fileout = 'LargeArray_'+var+'_'+ccsvar2+'_Positive_'+season
ds = xr.open_dataset(pathout+fileout+'.nc')
OMposDgood2	= ds.Mgood
OMposDbad2	= ds.Mbad
OMposAEgood2	= ds.MAEgood
OMposAEbad2	    = ds.MAEbad

AMposAEgood = AMposAEgood.rename({'lat':'latitude','lon':'longitude'})
AMposAEbad = AMposAEbad.rename({'lat':'latitude','lon':'longitude'})

AMnegAEgood = AMnegAEgood.rename({'lat':'latitude','lon':'longitude'})
AMnegAEbad = AMnegAEbad.rename({'lat':'latitude','lon':'longitude'})

AMposAEgood2 = AMposAEgood2.rename({'lat':'latitude','lon':'longitude'})
AMposAEbad2 = AMposAEbad2.rename({'lat':'latitude','lon':'longitude'})

AMnegAEgood2 = AMnegAEgood2.rename({'lat':'latitude','lon':'longitude'})
AMnegAEbad2 = AMnegAEbad2.rename({'lat':'latitude','lon':'longitude'})

## plot results
latMin = 10
latMax = 70
lonMin = 170
lonMax = 260

print('compute distribution of means differences for good vs bad ensemble members:')
nBS = 500
def fast_bootstrap(good, bad, indices_xr):
    """
    Computes the mean difference across all bootstrap iterations 
    using vectorized indexing.
    """
    # Use 'isel' with the 'sample' dimension to grab all bootstrap iterations
    # We rename the new dimension to 'bootstrap' to avoid conflicts
    diff = good.isel(sample=indices_xr).mean(dim='sample') - bad.isel(sample=indices_xr).mean(dim='sample')
    return diff
def get_sig_mask(dist):
    # xarray's .quantile is highly optimized
    qs = dist.quantile([0.1, 0.5, 0.9], dim='bootstrap')
    q10, q50, q90 = qs.sel(quantile=0.1), qs.sel(quantile=0.5), qs.sel(quantile=0.9)
    
    # Mask where the interval crosses zero
    is_insignificant = (q10 < 0) & (q90 > 0)
    return q50.where(~is_insignificant, np.nan)

if posneg=='negative':
    AMDreggood  = AMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'))
    AMDregbad   = AMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'))
    AMDreggood2 = AMnegDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'))
    AMDregbad2  = AMnegDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'))
    OMDreggood  = OMnegDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'))
    OMDregbad   = OMnegDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'))
    OMDreggood2  = OMnegDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'))
    OMDregbad2   = OMnegDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax   )).mean(('date','numberNB'))

    print('-- stack arrays to create a single "sample" dimension for bootstrap --')
    tmpAEgood = AMnegAEgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAE2good = AMnegAEgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOEgood = OMnegAEgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOE2good = OMnegAEgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAEbad = AMnegAEbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAE2bad = AMnegAEbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOEbad = OMnegAEbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOE2bad = OMnegAEbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})

if posneg=='positive':
    AMDreggood  = AMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'), skipna=True)
    AMDregbad   = AMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'), skipna=True)
    AMDreggood2  = AMposDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'), skipna=True)
    AMDregbad2   = AMposDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'), skipna=True)
    OMDreggood  = OMposDgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'), skipna=True)
    OMDregbad   = OMposDbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'), skipna=True)
    OMDreggood2  = OMposDgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNG'), skipna=True)
    OMDregbad2   = OMposDbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).mean(('date','numberNB'), skipna=True)

    print('-- stack arrays to create a single "sample" dimension for bootstrap --')
    tmpAEgood = AMposAEgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAE2good = AMposAEgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOEgood = OMposAEgood.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOE2good = OMposAEgood2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNG')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAEbad = AMposAEbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpAE2bad = AMposAEbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOEbad = OMposAEbad.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    tmpOE2bad = OMposAEbad2.sel(latitude=slice(latMin,latMax),longitude=slice(lonMin,lonMax)).stack(sample=('date','numberNB')).chunk({'sample': -1, 'leadtime':1,'latitude': -1, 'longitude': -1})
    

nsample = tmpAEgood.sample.size
# 1. Pre-generate all bootstrap indices at once
# This creates a matrix of shape (nBS, n_subsample)
n_subsample = round(nsample * 0.9)
indices = np.random.randint(0, nsample, size=(nBS, n_subsample))
indices_xr = xr.DataArray(indices, dims=['bootstrap', 'sample'])

print('-- perform vectorized bootstrap sampling --')
# 2. Execute calculations (much faster than a loop)
MedDistAE  = fast_bootstrap(tmpAEgood, tmpAEbad, indices_xr)
MedDistAE2 = fast_bootstrap(tmpAE2good, tmpAE2bad, indices_xr)
MedDistOE  = fast_bootstrap(tmpOEgood, tmpOEbad, indices_xr)
MedDistOE2 = fast_bootstrap(tmpOE2good, tmpOE2bad, indices_xr)

print('-- compute significance mask based on bootstrap distribution --')
# 3. Vectorized Significance Masking
GBdiffA = get_sig_mask(MedDistAE)
GBdiffO = get_sig_mask(MedDistOE)
GBdiffA2 = get_sig_mask(MedDistAE2)
GBdiffO2 = get_sig_mask(MedDistOE2)

print('plotting...')

#leadtimes = (24,(96,168),(168,336),(504,672))
leadtimes = (24,(24,96),(168,336),(504,672))
print(leadtimes)
leadlabels = ['day '+str(int(leadtimes[0]/24)),str(int(leadtimes[1][0]/24))+'d'+str(int(leadtimes[1][1]/24)-int(leadtimes[1][0]/24)+1)+'d','week '+str(int(leadtimes[2][1]/24/7)),'week '+str(int(leadtimes[3][1]/24/7))]


ytickF = []
it = 0
titles = []
if ccsvar=='sst':   
    #levels  = np.arange(-0.33,0.34,0.06)
    #levelsD = np.arange(-0.033,0.034,0.006)
    levels  = np.arange(-0.52,0.53,0.08)
    levelsD = np.arange(-0.11,0.12,0.02)
if ccsvar2=='mlotst010':   
    levels2  = np.arange(-6.5,7,1)
    levelsD2 = np.arange(-1.1,1.2,0.2)   
if var=='gh500':
    levelsZ = np.arange(-110,120,20)
    levelsZD = np.arange(-11,12,2)
if atmvar=='v10':
    levelsZ2 = np.arange(-1.75,2,0.5)
    levelsZD2 = np.arange(-0.9,1,0.2) 

varL = "Z500"
if ccsvar=='sst':
    ccsvarL = "SST"
if ccsvar2=='mlotst010':
    ccsvar2L = "MLD"
if atmvar=='v10':    
    atmvarL ="v10"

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
        ics=axs[3,lead-2].contourf(GBdiffO['longitude'],GBdiffO['latitude'],\
                                    GBdiffO.sel(leadtime=leadtimes[lead-1]),\
                                        transform=ccrs.PlateCarree(central_longitude=0),\
                                    levels=levelsD,cmap='PRGn_r',extend='both')
        icsD=axs[2,lead-2].contourf(OMDreggood['longitude'],OMDreggood['latitude'],OMDreggood.sel(leadtime=leadtimes[lead-1]),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levels,cmap='RdBu_r',extend='both') 
        icsA=axs[1,lead-2].contourf(GBdiffA['longitude'],GBdiffA['latitude'],\
                                     GBdiffA.sel(leadtime=leadtimes[lead-1]),\
                                        transform=ccrs.PlateCarree(central_longitude=0),\
                                        levels=levelsZD,cmap='PRGn_r',extend='both') 
        icsAD=axs[0,lead-2].contourf(AMDreggood['longitude'],AMDreggood['latitude'],AMDreggood.sel(leadtime=leadtimes[lead-1]),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZ,cmap='RdBu_r',extend='both')
        ics2=axs[3,lead-2+2].contourf(GBdiffO2['longitude'],GBdiffO2['latitude'],\
                                    GBdiffO2.sel(leadtime=leadtimes[lead-1]),\
                                        transform=ccrs.PlateCarree(central_longitude=0),\
                                    levels=levelsD2,cmap='PRGn_r',extend='both')
        icsD2=axs[2,lead-2+2].contourf(OMDreggood2['longitude'],OMDreggood2['latitude'],OMDreggood2.sel(leadtime=leadtimes[lead-1]),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levels2,cmap='RdBu_r',extend='both') 
        icsA2=axs[1,lead-2+2].contourf(GBdiffA2['longitude'],GBdiffA2['latitude'],\
                                     GBdiffA2.sel(leadtime=leadtimes[lead-1]),\
                                        transform=ccrs.PlateCarree(central_longitude=0),\
                                        levels=levelsZD2,cmap='PRGn_r',extend='both') 
        icsAD2=axs[0,lead-2+2].contourf(AMDreggood2['longitude'],AMDreggood2['latitude'],AMDreggood2.sel(leadtime=leadtimes[lead-1]),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZ2,cmap='RdBu_r',extend='both')
    else:
        leadtt = leadtimes[lead-1]

        ics=axs[3,lead-2].contourf(GBdiffO['longitude'],GBdiffO['latitude'],\
                                    GBdiffO.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsD,cmap='PRGn_r', extend="both")
        icsD=axs[2,lead-2].contourf(OMDreggood['longitude'],OMDreggood['latitude'],\
                                   OMDreggood.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels,cmap='RdBu_r', extend="both") 
        icsA=axs[1,lead-2].contourf(GBdiffA['longitude'],GBdiffA['latitude'],\
                                     GBdiffA.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD,cmap='PRGn_r', extend="both") 
        icsAD=axs[0,lead-2].contourf(AMDreggood['longitude'],AMDreggood['latitude'],\
                                    AMDreggood.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                     transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZ,cmap='RdBu_r', extend="both") 
        ics2=axs[3,lead-2+2].contourf(GBdiffO2['longitude'],GBdiffO2['latitude'],\
                                    GBdiffO2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                   transform=ccrs.PlateCarree(central_longitude=0),levels=levelsD2,cmap='PRGn_r', extend="both")
        icsD2=axs[2,lead-2+2].contourf(OMDreggood2['longitude'],OMDreggood2['latitude'],\
                                   OMDreggood2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels2,cmap='RdBu_r', extend="both") 
        icsA2=axs[1,lead-2+2].contourf(GBdiffA2['longitude'],GBdiffA2['latitude'],\
                                     GBdiffA2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime', skipna=True),\
                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZD2,cmap='PRGn_r', extend="both") 
        icsAD2=axs[0,lead-2+2].contourf(AMDreggood2['longitude'],AMDreggood2['latitude'],\
                                    AMDreggood2.sel(leadtime=slice(leadtt[0],leadtt[1])).mean('leadtime'),\
                                     transform=ccrs.PlateCarree(central_longitude=0),levels=levelsZ2,cmap='RdBu_r', extend="both")  
    titles.append(leadlabels[lead-1])  
    if (lead)>2:  
        ytickF.append(it)
    it = it + 1 
     
print(titles)     

for i, ax in enumerate(axs.ravel()): 
    ax.coastlines(zorder=3,linewidth=0.5)         
    # Longitude labels
    ax.set_xticks(np.arange(lonMin,lonMax+10,20), crs=ccrs.PlateCarree())
    lon_formatter = cticker.LongitudeFormatter()
    ax.xaxis.set_major_formatter(lon_formatter)
    # Latitude labels
    ax.set_yticks(np.arange(latMin,latMax+10,10), crs=ccrs.PlateCarree())
    lat_formatter = cticker.LatitudeFormatter()
    ax.yaxis.set_major_formatter(lat_formatter)
    if i in [0,1]:
        ax.set_title(abc[i]+') Model good members '+varL+' '+titles[i], loc='left')
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if i in ytickF:
            ax.set_yticklabels('') 
    elif i in [2,3]:
        ax.set_title(abc[i]+') Model good members '+atmvarL+' '+titles[i-2], loc='left')
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')         
    elif i in [4,5]:
        ax.set_title(abc[i]+') Model error good - poor '+varL+' '+titles[i-4], loc='left')  
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if (i-ncols) in ytickF:
            ax.set_yticklabels('') 
    elif i in [6,7]:
        ax.set_title(abc[i]+') Model error good - poor '+atmvarL+' '+titles[i-6], loc='left')  
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')         
    elif i in [8,9]:
        ax.set_title(abc[i]+') Model good members '+ccsvarL+' '+titles[i-8], loc='left') 
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        if (i-ncols*2) in ytickF:
            ax.set_yticklabels('')
    elif i in [10,11]:
        ax.set_title(abc[i]+') Model good members '+ccsvar2L+' '+titles[i-10], loc='left') 
        ax.set_xticklabels('')
        ax.set_xlabel(None)
        ax.set_yticklabels('')        
    elif i in [12,13]:
        ax.set_title(abc[i]+') Model error good - poor '+ccsvarL+' '+titles[i-12], loc='left') 
        if (i-ncols*3) in ytickF:
            ax.set_yticklabels('')
    elif i in [14,15]:
        ax.set_title(abc[i]+') Model error good - poor '+ccsvar2L+' '+titles[i-14], loc='left') 
        ax.set_yticklabels('')        

    ax.add_geometries([ccs_polygon], crs=ccrs.PlateCarree(), facecolor='none', edgecolor='black', alpha=0.8, zorder=3, linewidth=0.5)
    ax.grid()

    # Adjust the location of the subplots on the page to make room for the colorbar
    fig.subplots_adjust(bottom=0.05, top=0.95, left=0.05, right=0.9, wspace=0.26, hspace=0.05)          
    # Add a colorbar axis to the right of the graph
    cbar_ax = fig.add_axes([0.458, 0.31, 0.01, 0.15])
    cbar    =fig.colorbar(icsD, cax=cbar_ax, orientation='vertical')
    cbar.ax.tick_params(labelsize=colorbarsize) 
    cbar.ax.set_title('K')
    cbar_ax = fig.add_axes([0.458, 0.08, 0.01, 0.15])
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
    cbar_ax = fig.add_axes([0.908, 0.08, 0.01, 0.15])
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
    fname = 'plots/Composites/Composite_SigDiff'+climstr+'on_'+var+'_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+\
        '_'+condlead+'_'+posneg+'_goodbad_errordiff_avglast_'+season+'.png'    
    plt.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')