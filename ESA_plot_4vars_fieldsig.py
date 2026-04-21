import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import matplotlib as mpl
#import matplotlib.dates as mdates
#from matplotlib.patches import Rectangle, Polygon
import geopandas as gpd
import pandas as pd
#from descartes import PolygonPatch
import cartopy.crs as ccrs
import cartopy.mpl.ticker as cticker
from shapely.geometry.polygon import Polygon as sPolygon
import string

mpl.rcParams['hatch.linewidth'] = 0.4 

SMALL_SIZE = 12
MEDIUM_SIZE = 14
BIGGER_SIZE = 16

plt.rc('font', size=MEDIUM_SIZE)          # controls default text sizes
plt.rc('axes', titlesize=MEDIUM_SIZE)     # fontsize of the axes title
plt.rc('axes', labelsize=MEDIUM_SIZE)    # fontsize of the x and y labels
plt.rc('xtick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('ytick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('legend', fontsize=SMALL_SIZE)    # legend fontsize
plt.rc('figure', titlesize=BIGGER_SIZE)  # fontsize of the figure title

seasons = ['FMA','MJJ','ASO','NDJ']
seasonmonths = [[2,3,4],[5,6,7],[8,9,10],[11,12,1]]

shpfile = gpd.read_file('LMEs66.shp')
ccs_polygon = shpfile[shpfile['LME_NAME'] == 'California Current']
ccs_polygon = ccs_polygon.geometry[9]
ccs_outline = ccs_polygon.exterior

xy = ccs_outline.xy
xy = np.transpose(np.array(xy))
xy = np.where(xy<0, 360+xy, xy)
print(xy)

var1 = 'gh500' #'gh500' #'u200'
vars = ['v10'] #['v10'] #['ustarsfc']

errvar = 'sst'
errvar2 = 'mlotst010'
errlabels = ['SST', 'MLD']

modelyear = '2022'
anom = True
error = 'AE' # 'PC', 'AE'

smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

ESApath = '/data/mgehne/S2S/MAPP/data/EnsSensCorr/'

for var in vars:
    print('================================')

    if anom:
        filebase = 'EnsSensCorr_anom'+climstr+var+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
        filebase1 = 'EnsSensCorr_anom'+climstr+var1+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
        filebase2 = 'EnsSensCorr_anom'+climstr+var+'_ecmf_'+modelyear+'_'+errvar2+'_CCS_'
        filebase3 = 'EnsSensCorr_anom'+climstr+var1+'_ecmf_'+modelyear+'_'+errvar2+'_CCS_'
        randbase = 'EnsSensCorr_anom'+climstr+var+'_ecmf_'+str(modelyear)+'_random_CCS_'
        randbase1 = 'EnsSensCorr_anom'+climstr+var1+'_ecmf_'+str(modelyear)+'_random_CCS_'
    else:    
        filebase = 'EnsSensCorr_'+var+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
        filebase1 = 'EnsSensCorr_'+var1+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
    if error=='PC':
        filebase = 'EnsSensCorr_PC_'+var+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
        filebase1 = 'EnsSensCorr_PC_'+var1+'_ecmf_'+modelyear+'_'+errvar+'_CCS_'
        filebase2 = 'EnsSensCorr_PC_'+var+'_ecmf_'+modelyear+'_'+errvar2+'_CCS_'
        filebase3 = 'EnsSensCorr_PC_'+var1+'_ecmf_'+modelyear+'_'+errvar2+'_CCS_'
    fileESA     = filebase+'2002-2019'
    fileESA1    = filebase1+'2002-2019'
    fileESA2    = filebase2+'2002-2019'
    fileESA3    = filebase3+'2002-2019'
    fileRand    = randbase+'2002-2019'
    fileRand1    = randbase1+'2002-2019'

    # read first file to get array size and coordinates for average
    print(var+' - '+errvar)
    ds = xr.open_dataset(ESApath+fileESA+'.nc')
    CO = ds['CO']#*ds['stdG']
    COO = ds['COO']#*ds['stdO']
    ds.close()
    time = pd.to_datetime(CO.date.values) 
    CO      = CO.assign_coords(date=time)
    COO     = COO.assign_coords(date=time)
    #####
    print(var1+' - '+errvar)
    ds1 = xr.open_dataset(ESApath+fileESA1+'.nc')
    CO1 = ds1['CO']#*ds['stdG']
    COO1 = ds1['COO']#*ds['stdO']
    ds1.close()
    time = pd.to_datetime(CO1.date.values) 
    CO1      = CO1.assign_coords(date=time)
    COO1     = COO1.assign_coords(date=time)
    #####
    print(var+' - '+errvar2)
    ds2 = xr.open_dataset(ESApath+fileESA2+'.nc')
    CO2 = ds2['CO']#*ds['stdG']
    COO2 = ds2['COO']#*ds['stdO']
    ds2.close()
    time = pd.to_datetime(CO2.date.values) 
    CO2      = CO2.assign_coords(date=time)
    COO2     = COO2.assign_coords(date=time)
    #####
    print(var1+' - '+errvar2)
    ds3 = xr.open_dataset(ESApath+fileESA3+'.nc')
    CO3 = ds3['CO']#*ds['stdG']
    COO3 = ds3['COO']#*ds['stdO']
    ds3.close()
    time = pd.to_datetime(CO3.date.values) 
    CO3      = CO3.assign_coords(date=time)
    COO3     = COO3.assign_coords(date=time)
    #####
    print(var+' - random')
    ds = xr.open_dataset(ESApath+fileRand+'.nc')
    COrand = ds['COrand']
    ds.close()
    COrand  = COrand.assign_coords(date=time)
    #####
    print(var1+' - random')
    ds = xr.open_dataset(ESApath+fileRand1+'.nc')
    COrand1 = ds['COrand']
    ds.close()
    COrand1  = COrand1.assign_coords(date=time)

    time = pd.to_datetime(CO.date.values) 

    print('loop through months...')
    for verif in ['GLORYS','ORAS5']:
        for ss,monstr in enumerate(seasons):
            print(monstr+':')
            if verif=='GLORYS':
                COtmp = CO.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp1 = CO1.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp2 = CO2.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp3 = CO3.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
            else:    
                COtmp = COO.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp1 = COO1.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp2 = COO2.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                COtmp3 = COO3.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
                #COseas = COO.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300)).mean('date')
                #COseas1 = COO1.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300)).mean('date')
            
            # random correlations for significance testing
            COrandS = COrand.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
            COrandS1 = COrand1.sel(date=time[time.month.isin(seasonmonths[ss])],longitude=slice(120,300))
            # setting invalid correlations to NaN (those with absolute value >1, which can occur due to small sample size and/or strong autocorrelation)
            print('setting invalid correlations to NaN')
            COrandS.values = np.where(np.abs(COrandS.values)>1, np.nan, COrandS.values)
            COrandS1.values = np.where(np.abs(COrandS1.values)>1, np.nan, COrandS1.values)

            print('plotting...')
            titles = []
            rtitles = []
            for lag in np.arange(0,2):
                for lead in np.arange(2,5,1):
                    titles.append('lead week '+str(lead)+' - lag week '+str(lag))
                    rtitles.append(errlabels[0])
            for lag in np.arange(0,2):
                for lead in np.arange(2,5,1):
                    titles.append('lead week '+str(lead)+' - lag week '+str(lag))    
                    rtitles.append(errlabels[1])    
            levels = [-0.25,-0.2,-0.15,-0.1,-0.05,0.05,0.1,0.15,0.2,0.25]
            
            ytickF = []
            it = 0
            fig, axs = plt.subplots(ncols=3,nrows=4,figsize=(15, 13),subplot_kw=dict(projection=ccrs.PlateCarree(central_longitude=180)))
            for lag in np.arange(0,2):
                for lead in np.arange(2,5,1):
                    if lag<lead:
                        COseas = COtmp.sel(leadweek=lead,lag=lag)
                        COseas1 = COtmp1.sel(leadweek=lead,lag=lag)
                        COseas2 = COtmp2.sel(leadweek=lead,lag=lag)
                        COseas3 = COtmp3.sel(leadweek=lead,lag=lag)
                        COrandSsel = COrandS.sel(leadweek=lead,lag=lag)
                        COrandSsel1 = COrandS1.sel(leadweek=lead,lag=lag)
                        nyear, ndate, nlat, nlon = COseas.shape

                        print('calculating significance...')
                        nBS = 500
                        RandMedDist  = xr.DataArray(np.full((nBS,nlat,nlon),np.nan),dims=('index','latitude','longitude'))
                        RandMedDist1  = xr.DataArray(np.full((nBS,nlat,nlon),np.nan),dims=('index','latitude','longitude'))
                        COrandSsel3D = COrandSsel.stack(time=('record','date'))
                        COrandSsel3D1 = COrandSsel1.stack(time=('record','date'))
                        for ns in np.arange(0,nBS,1):
                            index = np.random.choice(ndate*nyear, round(ndate*nyear*0.9), replace=False)
                            RandMedDist[ns,:,:] = COrandSsel3D[:,:,index].median(dim=('time')).values
                            RandMedDist1[ns,:,:] = COrandSsel3D1[:,:,index].median(dim=('time')).values
                          
                        COseasSig = COseas.quantile(0.5,dim=('record','date'))
                        COseas95 = RandMedDist.quantile(0.9,dim=('index'))
                        COseas05 = RandMedDist.quantile(0.1,dim=('index'))
                        COseasSig.values = np.where(((COseasSig>COseas95) | (COseasSig<COseas05)),COseasSig.values,np.nan)
                        
                        COseas1Sig = COseas1.quantile(0.5,dim=('record','date'))
                        COseas195 = RandMedDist1.quantile(0.9,dim=('index'))
                        COseas105 = RandMedDist1.quantile(0.1,dim=('index'))
                        COseas1Sig.values = np.where(((COseas1Sig>COseas195) | (COseas1Sig<COseas105)),COseas1Sig.values,np.nan)
                        
                        COseas2Sig = COseas2.quantile(0.5,dim=('record','date'))
                        COseas295 = RandMedDist.quantile(0.9,dim=('index'))
                        COseas205 = RandMedDist.quantile(0.1,dim=('index'))
                        COseas2Sig.values = np.where(((COseas2Sig>COseas295) | (COseas2Sig<COseas205)),COseas2Sig.values,np.nan)
                        
                        COseas3Sig = COseas3.quantile(0.5,dim=('record','date'))
                        COseas395 = RandMedDist1.quantile(0.9,dim=('index'))
                        COseas305 = RandMedDist1.quantile(0.1,dim=('index'))
                        COseas3Sig.values = np.where(((COseas3Sig>COseas395) | (COseas3Sig<COseas305)),COseas3Sig.values,np.nan)

                        cs=axs[lag,lead-2].contourf(COseas1['longitude'],COseas1['latitude'],COseas1Sig,\
                                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels,cmap='RdBu_r',extend='both') 
                        cs2=axs[lag,lead-2].contour(COseas['longitude'],COseas['latitude'],COseas.quantile(0.5,dim=('record','date')),\
                                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels,colors='darkolivegreen',linewidth=1) 
                        cssig=axs[lag,lead-2].contourf(COseas['longitude'],COseas['latitude'], COseasSig, transform=ccrs.PlateCarree(central_longitude=0), \
                                                    levels=[-1,-0.25,-0.05,0.05,0.25,1], hatches=['...','...',None,'...','...'], colors='none')
                        cs3=axs[lag+2,lead-2].contourf(COseas3['longitude'],COseas3['latitude'],COseas3Sig,\
                                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels,cmap='RdBu_r',extend='both') 
                        cs3=axs[lag+2,lead-2].contour(COseas2['longitude'],COseas2['latitude'],COseas2.quantile(0.5,dim=('record','date')),\
                                                    transform=ccrs.PlateCarree(central_longitude=0),levels=levels,colors='darkolivegreen',linewidth=1)
                        cssig3=axs[lag+2,lead-2].contourf(COseas2['longitude'],COseas2['latitude'], COseas2Sig, transform=ccrs.PlateCarree(central_longitude=0), \
                                                    levels=[-1,-0.25,-0.05,0.05,0.25,1], hatches=['...','...',None,'...','...'], colors='none') 
                    else:
                        axs[lag,lead-2].set_visible(False)
                    if (lead-lag)>1:  
                        ytickF.append(it)
                    it = it + 1    

            for i, ax in enumerate(axs.ravel()): 
                ax.coastlines(zorder=3,linewidth=0.5)
                ax.set_title(string.ascii_lowercase[i]+') '+titles[i],pad=4,fontweight=540,loc='left')
                ax.set_title(rtitles[i],fontweight=540,loc='right')
                ax.set_ylabel(None)
                ax.set_xlabel(None)
                # if i<30:
                #     ax.set_xticklabels('')
                ax.set_xticks(np.arange(130,310,30), crs=ccrs.PlateCarree())
                lon_formatter = cticker.LongitudeFormatter()
                ax.xaxis.set_major_formatter(lon_formatter)
                # Latitude labels
                ax.set_yticks(np.arange(-20,90,20), crs=ccrs.PlateCarree())
                lat_formatter = cticker.LatitudeFormatter()
                ax.yaxis.set_major_formatter(lat_formatter)
                if np.mod(i,3) in [1,2]: 
                    ax.set_yticklabels('') 
                ax.tick_params(left = False, bottom = False) 
                ax.add_geometries([ccs_polygon], crs=ccrs.PlateCarree(), \
                                facecolor='none', edgecolor='black', alpha=0.8, zorder=3, linewidth=0.5)
                ax.grid()

            # Adjust the location of the subplots on the page to make room for the colorbar
            fig.subplots_adjust(bottom=0.05, top=0.95, left=0.05, right=0.95, wspace=0.12, hspace=0.05)          
            # Add a colorbar axis at the bottom of the graph
            cbar_ax = fig.add_axes([0.33, 0.02, 0.33, 0.02])
            # Draw the colorbar
            cbar=fig.colorbar(cs, cax=cbar_ax, orientation='horizontal')
            cbar.set_label('correlation')

            #plt.redraw_in_frame()
            if anom:
                fname = 'plots/ESA/ESA_FS_week24'+climstr+var1+'_'+var+'_ecmf_'+modelyear+'_'+errvar+'_'+errvar2+'_anom_'+verif+'_CCS_'+monstr+'.png'
            else:
                fname = 'plots/ESA/ESA_FS_week24_'+var1+'_'+var+'_ecmf_'+modelyear+'_'+errvar+'_'+errvar2+'_'+verif+'_CCS_'+monstr+'.png'    
            if error=='PC':
                fname = 'plots/ESA/ESA_FS_week24_PC_'+var1+'_'+var+'_ecmf_'+modelyear+'_'+errvar+'_'+errvar2+'_'+verif+'_CCS_'+monstr+'.png' 
            plt.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')