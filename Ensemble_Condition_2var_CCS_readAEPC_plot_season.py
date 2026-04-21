import xarray as xr
import numpy as np
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import geopandas as gpd
import tools as tls
import string

SMALL_SIZE = 14
MEDIUM_SIZE = 16
BIGGER_SIZE = 18

plt.rc('font', size=MEDIUM_SIZE)          # controls default text sizes
plt.rc('axes', titlesize=MEDIUM_SIZE)     # fontsize of the axes title
plt.rc('axes', labelsize=MEDIUM_SIZE)    # fontsize of the x and y labels
plt.rc('xtick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('ytick', labelsize=SMALL_SIZE)    # fontsize of the tick labels
plt.rc('legend', fontsize=6)    # legend fontsize
plt.rc('figure', titlesize=BIGGER_SIZE)  # fontsize of the figure title


variables = ['sst','mlotst010']
varlabels = ['SST','MLD']
nvars = len(variables)

sortvars = ['gh500','v10']
sortvarlabels = ['Z500','v10']


#avg_times = ['4d4d','1w1w']

avg_times = ['1d4d']

avg_type ='leadvarying'  # '1d', '3d', '1w', 'leadvarying'

if avg_type=='leadvarying':
    avg_dict = {'1d1d':24*np.arange(1,2),'2d2d':24*np.arange(2,4),'3d3d':24*np.arange(3,6),'4d4d':24*np.arange(4,8),
           '1w1w':24*np.arange(8,15), '2w2w':24*np.arange(15,29),'3w3w':24*np.arange(22,43)}
    avg_dict_lag = {'1d4d':24*np.arange(1,5),'4d1w':24*np.arange(5,12),'11d2w':24*np.arange(12,26),'25d3w':24*np.arange(26,47)}

if avg_type=='1d':
    avg_dict = {}
    avg_dict_lag = {}
    for leadday in np.arange(1,45):
        avg_dict[str(leadday)+'d'+avg_type] = 24*np.arange(leadday,leadday+1)
        if leadday>=5:
            avg_dict_lag[str(leadday)+'d'+avg_type] = 24*np.arange(leadday-5,leadday-5+1)
    
if avg_type=='3d':
    avg_dict = {}
    avg_dict_lag = {}
    for leadday in np.arange(1,42,3):
        avg_dict[str(leadday)+'d'+avg_type] = 24*np.arange(leadday,leadday+3)
        if leadday>=5:
            avg_dict_lag[str(leadday)+'d'+avg_type] = 24*np.arange(leadday-5,leadday-5+3)
     
if avg_type=='1w':
    avg_dict = {}
    avg_dict_lag = {}
    for leadday in np.arange(1,38,7):
        avg_dict[str(leadday)+'d'+avg_type] = 24*np.arange(leadday,leadday+7)
        if leadday>=5:
            avg_dict_lag[str(leadday)+'d'+avg_type] = 24*np.arange(leadday-5,leadday-5+7)
     
ndictdiff = len(avg_dict) - len(avg_dict_lag)

nsample = 1000

anom = True
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

eType1 = 'AE'
eType2 = 'PC'

#seasons = ['DJF','MAM','JJA','SON']
seasons = ['FMA','MJJ','ASO','NDJ']
seasonmonths = [[2,3,4],[5,6,7],[8,9,10],[11,12,1]]


# error region
print('loading shapefile:')
shpfile = gpd.read_file('./LMEs66.shp')  

# read error from files
if eType1=='AE':
    path1 = '/data/mgehne/S2S/MAPP/data/AE/'
else:
    path1 = '/data/mgehne/S2S/MAPP/data/PattCorr/'   
if eType2=='AE':
    path2 = '/data/mgehne/S2S/MAPP/data/AE/'
else:
    path2 = '/data/mgehne/S2S/MAPP/data/PattCorr/'      


for ss,season in enumerate(seasons):
    TSgoodSeason = {}
    TSbadSeason  = {}
    TSmeanSeason = {}
    TSpersSeason = {}
    #TSlagSeason  = {}
    TSPCgoodSeason = {}
    TSPCbadSeason  = {}
    TSPCmeanSeason = {}
    TSPCpersSeason = {}
    #TSPClagSeason  = {}

    MLDgoodavgAE = {}
    MLDbadavgAE  = {}
    MLDavgAE     = {}
    MLDpersAE    = {}
    #MLDlagAE     = {}
    MLDgoodRatio = {}
    MLDbadRatio  = {}
    MLDavgRatio  = {}
    MLDpersRatio = {} 
    #MLDlagRatio  = {}
    MLDgoodavgPC = {}
    MLDbadavgPC  = {}
    MLDavgPC     = {}
    MLDpersPC    = {}
    #MLDlagPC     = {}
    PCgoodRatio = {}
    PCbadRatio  = {}
    PCavgRatio  = {}
    PCpersRatio = {} 
    #PClagRatio  = {}
    

    for avg_time in avg_times:
        VerVars  = ['GLORYS']

        figB, axsB = plt.subplots(ncols=nvars, nrows=3*2, figsize=(14, 20))
 
        titlevariables = []
        titlesortvars = []
        for vervar in VerVars:
            # open figure handle
            for svv, sortvarlabel in enumerate(sortvars):
                if sortvarlabel=='gh500':
                    # # gh500 - sst/mld/ssh
                    latMin = 20
                    latMax = 60
                    lonMin = 190
                    lonMax = 230
                if sortvarlabel=='v200':
                    # v200 - sst/mld
                    latMin = 30
                    latMax = 60
                    lonMin = 200
                    lonMax = 240
                if sortvarlabel=='u200':
                    # u200 - sst/mld/ssh
                    latMin = 20
                    latMax = 60
                    lonMin = 190
                    lonMax = 230
                if sortvarlabel=='t2m':    
                    # t2m - sst/mld/ssh
                    latMin = 20
                    latMax = 40
                    lonMin = 210
                    lonMax = 240
                if sortvarlabel=='ustarsfc':
                    # ustarsfc - sst/mld/ssh
                    latMin = 10
                    latMax = 50
                    lonMin = 190
                    lonMax = 240
                if sortvarlabel=='v10':
                    # v10 - sst/mld/ssh
                    # latMin = 10
                    # latMax = 60
                    # lonMin = 210
                    # lonMax = 240
                    latMin = 30
                    latMax = 60
                    lonMin = 220
                    lonMax = 240
                if sortvarlabel=='u10':
                    # u10 - sst/mld/ssh
                    latMin = 10
                    latMax = 50
                    lonMin = 190
                    lonMax = 230
                print('plotting lead/average '+avg_time+':')
                # read in sorted ensemble members for the given lead/average time
                if anom==True:
                    filelist = glob.glob('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_anom'+climstr+
                                        sortvarlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+
                                        '_ERA5_'+avg_time+'_20??.nc')
                else:    
                    filelist = glob.glob('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_'+
                                        sortvarlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+
                                        '_ERA5_'+avg_time+'_20??.nc')
                print('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_anom'+climstr+
                                        sortvarlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+
                                        '_ERA5_'+avg_time+'_2002.nc')    
                print(filelist)
                dsSort = xr.open_mfdataset(filelist)


                for vv,var in enumerate(variables):
                    varlabel = varlabels[vv]
                    filename1 = path1+eType1+climstr+var+'_ecmf_2022_CCS.nc'
                    if eType1=='AE':
                        if anom:
                            filename1 = path1+eType1+climstr+var+'_anom_ecmf_2022_CCS.nc'    
                    filename2 = path2+eType2+climstr+var+'_ecmf_2022_CCS.nc'
                    if eType2=='AE':
                        if anom:
                            filename2 = path2+eType2+climstr+var+'_anom_ecmf_2022_CCS.nc'         
                
                    print(filename1, filename2)
                    dsAE = xr.open_dataset(filename1)
                    dsPC = xr.open_dataset(filename2)

                    if eType1=='AE':
                        AEglorys = dsAE['AEglorys']
                        AEoras = dsAE['AEoras']
                        AEgP = dsAE['AEgPersist']
                        AEoP = dsAE['AEoPersist']
                    else:
                        AEglorys = dsAE['PCglorys']
                        AEoras = dsAE['PCoras']
                        AEgP = dsAE['PCglorysP']
                        AEoP = dsAE['PCorasP']   
                    if eType2=='AE':
                        PCglorys = dsPC['AEglorys']
                        PCoras = dsPC['AEoras']
                        PCgP = dsPC['AEgPersist']
                        PCoP = dsPC['AEoPersist']
                    else:
                        PCglorys = dsPC['PCglorys']
                        PCoras = dsPC['PCoras']
                        PCgP = dsPC['PCglorysP']
                        PCoP = dsPC['PCorasP']      

                    print('load data arrays')
                    AEglorys.load()
                    AEoras.load()
                    AEgP.load()
                    AEoP.load()
                    PCglorys.load()
                    PCoras.load()
                    PCgP.load()
                    PCoP.load()

                    # average lead times - keep as DataArray
                    print('make data arrays')
                    AE_oras_leadavg = xr.DataArray(np.full((AEoras[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                    coords={'date':AEoras.date,'leadtime':AEoras.leadtime[0:len(avg_dict)],'number':AEoras.number})
                    
                    AE_glorys_leadavg = xr.DataArray(np.full((AEglorys[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                    coords={'date':AEglorys.date,'leadtime':AEglorys.leadtime[0:len(avg_dict)],'number':AEglorys.number}) 
                    
                    AE_oP_leadavg = xr.DataArray(np.full((AEoP[:,0:len(avg_dict)].shape),np.nan), dims=('date','leadtime'),
                                                    coords={'date':AEoP.date,'leadtime':AEoP.leadtime[0:len(avg_dict)]})

                    AE_gP_leadavg = xr.DataArray(np.full((AEgP[:,0:len(avg_dict)].shape),np.nan), dims=('date','leadtime'),
                                                    coords={'date':AEgP.date,'leadtime':AEgP.leadtime[0:len(avg_dict)]})
                    #AE_oras_leadavg_lag = xr.DataArray(np.full((AEoras[:,0:len(avg_dict_lag),:].shape),np.nan), dims=('date','leadtime','number'),
                    #                                coords={'date':AEoras.date,'leadtime':AEoras.leadtime[0:len(avg_dict_lag)],'number':AEoras.number})
                    #AE_glorys_leadavg_lag = xr.DataArray(np.full((AEglorys[:,0:len(avg_dict_lag),:].shape),np.nan), dims=('date','leadtime','number'),
                    #                                coords={'date':AEglorys.date,'leadtime':AEglorys.leadtime[0:len(avg_dict_lag)],'number':AEglorys.number}) 
                    PC_oras_leadavg = xr.DataArray(np.full((PCoras[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                    coords={'date':PCoras.date,'leadtime':PCoras.leadtime[0:len(avg_dict)],'number':PCoras.number})
                    
                    PC_glorys_leadavg = xr.DataArray(np.full((PCglorys[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                    coords={'date':PCglorys.date,'leadtime':PCglorys.leadtime[0:len(avg_dict)],'number':PCglorys.number}) 
                    
                    PC_oP_leadavg = xr.DataArray(np.full((PCoP[:,0:len(avg_dict)].shape),np.nan), dims=('date','leadtime'),
                                                    coords={'date':PCoP.date,'leadtime':PCoP.leadtime[0:len(avg_dict)]})

                    PC_gP_leadavg = xr.DataArray(np.full((PCgP[:,0:len(avg_dict)].shape),np.nan), dims=('date','leadtime'),
                                                    coords={'date':PCgP.date,'leadtime':PCgP.leadtime[0:len(avg_dict)]})

                    print('averaging in lead time')
                    for ll, label in enumerate(avg_dict.keys()):
                        print(label)
                        print('compute absolute error oras')
                        tmp = AEoras.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        AE_oras_leadavg[:,ll,:] = tmp.values
                        print('compute absolute error glorys')
                        tmp = AEglorys.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        AE_glorys_leadavg[:,ll,:] = tmp.values
                        print('compute absolute error oras persistence')
                        tmp = AEoP.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        AE_oP_leadavg[:,ll] = tmp.values
                        print('compute absolute error glorys persistence')
                        tmp = AEgP.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        AE_gP_leadavg[:,ll] = tmp.values
                        print('compute PC oras')
                        tmp = PCoras.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        PC_oras_leadavg[:,ll,:] = tmp.values
                        print('compute PC glorys')
                        tmp = PCglorys.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        PC_glorys_leadavg[:,ll,:] = tmp.values
                        print('compute PC oras persistence')
                        tmp = PCoP.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        PC_oP_leadavg[:,ll] = tmp.values
                        print('compute PC glorys persistence')
                        tmp = PCgP.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                        PC_gP_leadavg[:,ll] = tmp.values


                    print(AE_oras_leadavg)
                    # for ll, label in enumerate(avg_dict_lag.keys()):
                    #     print(label)
                    #     tmp = AEoras.sel(leadtime=avg_dict_lag[label]).mean(('leadtime'))
                    #     print('compute absolute error oras')
                    #     AE_oras_leadavg_lag[:,ll,:] = tmp.values
                    #     tmp = AEglorys.sel(leadtime=avg_dict_lag[label]).mean(('leadtime'))
                    #     print('compute absolute error glorys')
                    #     AE_glorys_leadavg_lag[:,ll,:] = tmp.values

                    # use only common dates
                    commondates = np.intersect1d(AE_oras_leadavg['date'],dsSort['date'])
                    Nsort = dsSort['Nsort'].sel(date=commondates)
                    Ngood = Nsort[:,0:3].astype(int)
                    Nbad  = Nsort[:,8::].astype(int)

                    print('compute good and poor mean '+eType1+' and '+eType2+' by season:')
                
                    print('verification: '+vervar)

                    if vervar=='GLORYS':
                        AE = AE_glorys_leadavg
                        #AE_lag = AE_glorys_leadavg_lag
                        AE_persistence = AE_gP_leadavg
                        PC = PC_glorys_leadavg
                        #PC_lag = PC_glorys_leadavg_lag
                        PC_persistence = PC_gP_leadavg
                        vervar2 = 'ORAS'
                        linestyle='solid'
                    elif vervar=='ORAS':
                        AE = AE_oras_leadavg   
                        #AE_lag = AE_oras_leadavg_lag
                        AE_persistence = AE_oP_leadavg
                        PC = PC_oras_leadavg   
                        #PC_lag = PC_oras_leadavg_lag
                        PC_persistence = PC_oP_leadavg
                        vervar2 = 'GLORYS'    
                        linestyle='dashed' 

                    print('average good and poor ensemble members for lead/average '+avg_time+':')
                
                    
                    TS = AE.sel(date=commondates)
                    time = pd.to_datetime(TS.date.values) 
                    TS = TS.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                    TSpers = AE_persistence.sel(date=commondates)
                    TSpers = TSpers.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                    #TSlag = AE_lag.sel(date=commondates)
                    #TSlag = TSlag.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                    TSPC = PC.sel(date=commondates)
                    time = pd.to_datetime(TSPC.date.values) 
                    TSPC = TSPC.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                    TSPCpers = PC_persistence.sel(date=commondates)
                    TSPCpers = TSPCpers.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                    #TSPClag = PC_lag.sel(date=commondates)
                    #TSPClag = TSPClag.sel(date=time[time.month.isin(seasonmonths[ss])]).load()

                    NG = Ngood.sel(date=time[time.month.isin(seasonmonths[ss])])
                    NB = Nbad.sel(date=time[time.month.isin(seasonmonths[ss])])

                    TSgood = TS[:,:,0].copy()
                    TSbad  = TS[:,:,10].copy()
                    TSPCgood = TSPC[:,:,0].copy()
                    TSPCbad  = TSPC[:,:,10].copy()

                    for dd, date in enumerate(TS.date):
                        TSgood[dd,:] = TS[dd,:,NG[dd,:].values].mean('number') 
                        TSbad[dd,:]  = TS[dd,:,NB[dd,:].values].mean('number') 
                        TSPCgood[dd,:] = TSPC[dd,:,NG[dd,:].values].mean('number') 
                        TSPCbad[dd,:]  = TSPC[dd,:,NB[dd,:].values].mean('number') 
                        
                    TSgoodSeason[season] = TSgood
                    TSbadSeason[season] = TSbad
                    TSmeanSeason[season] = TS.mean('number')
                    TSpersSeason[season] = TSpers
                    #TSlagSeason[season] = TSlag.mean('number')
                    TSPCgoodSeason[season] = TSPCgood
                    TSPCbadSeason[season] = TSPCbad
                    TSPCmeanSeason[season] = TSPC.mean('number')
                    TSPCpersSeason[season] = TSPCpers
                    #TSPClagSeason[season] = TSPClag.mean('number')

                    print('average over all dates in season:')    
                    
                    MLDgoodavgAE[season] = TSgoodSeason[season].mean('date')
                    MLDavgAE[season]     = TSmeanSeason[season].mean(('date'))
                    MLDbadavgAE[season]  = TSbadSeason[season].mean('date')
                    MLDpersAE[season]    = TSpersSeason[season].mean(('date'))
                    #MLDlagAE[season]     = TSlagSeason[season].mean(('date'))
                    MLDgoodavgPC[season] = TSPCgoodSeason[season].mean('date')
                    MLDavgPC[season]     = TSPCmeanSeason[season].mean(('date'))
                    MLDbadavgPC[season]  = TSPCbadSeason[season].mean('date')
                    MLDpersPC[season]    = TSPCpersSeason[season].mean(('date'))
                    #MLDlagPC[season]     = TSPClagSeason[season].mean(('date'))

                    MLDgoodRatio[season] = (MLDgoodavgAE[season]-MLDavgAE[season])/MLDavgAE[season] + 1
                    MLDbadRatio[season]  = (MLDbadavgAE[season]-MLDavgAE[season])/MLDavgAE[season] + 1
                    MLDavgRatio[season]  = (MLDavgAE[season]-MLDavgAE[season])/MLDavgAE[season] + 1
                    MLDpersRatio[season] = (MLDpersAE[season]-MLDavgAE[season])/MLDavgAE[season] + 1
                    #MLDlagRatio[season]  = (MLDlagAE[season]-MLDavgAE[season][ndictdiff::].values)/MLDavgAE[season][ndictdiff::].values + 1
                    PCgoodRatio[season] = (MLDgoodavgPC[season]-MLDavgPC[season])/MLDavgPC[season] + 1
                    PCbadRatio[season]  = (MLDbadavgPC[season]-MLDavgPC[season])/MLDavgPC[season] + 1
                    PCavgRatio[season]  = (MLDavgPC[season]-MLDavgPC[season])/MLDavgPC[season] + 1
                    PCpersRatio[season] = (MLDpersPC[season]-MLDavgPC[season])/MLDavgPC[season] + 1

                    print('estimate error for mean good/ poor '+eType1+' and '+eType2+':')
                    # Generate a distribution of mean AE values by leaving out 10% of the dates for each season 1000 times. 
                    # Pick the top and bottom 5% of that distribution for the error bars for the mean good and bad dates.
                    MLDgoodQ95AE = {}
                    MLDgoodQ05AE = {}
                    MLDbadQ95AE  = {}
                    MLDbadQ05AE  = {}
                    MLDmeanQ95AE  = {}
                    MLDmeanQ05AE  = {}
                    MLDpersQ95AE  = {}
                    MLDpersQ05AE  = {}
                    # MLDlagQ95AE  = {}
                    # MLDlagQ05AE  = {}
                    MLDgoodQ95PC = {}
                    MLDgoodQ05PC = {}
                    MLDbadQ95PC  = {}
                    MLDbadQ05PC  = {}
                    MLDmeanQ95PC  = {}
                    MLDmeanQ05PC  = {}
                    MLDpersQ95PC = {}
                    MLDpersQ05PC  = {}
                    # MLDlagQ95PC  = {}
                    # MLDlagQ05PC  = {}
                    MLDgoodavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDbadavgRandSamp  = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDmeanavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDpersavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    # MLDlagavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict_lag)),np.nan), dims=('date','leadtime'))
                    MLDPCgoodavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDPCbadavgRandSamp  = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDPCmeanavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))
                    MLDPCpersavgRandSamp = xr.DataArray(np.full((nsample,len(avg_dict)),np.nan), dims=('date','leadtime'))

                    tmpG = TSgoodSeason[season]
                    tmpB = TSbadSeason[season]
                    tmpM = TSmeanSeason[season]
                    tmpP = TSpersSeason[season]
                    #tmpL = TSlagSeason[season]
                    tmpGPC = TSPCgoodSeason[season]
                    tmpBPC = TSPCbadSeason[season]
                    tmpMPC = TSPCmeanSeason[season]
                    tmpPPC = TSPCpersSeason[season]
                    #tmpLPC = TSPClagSeason[season]
                    ntim, nlead = tmpG.shape
                    
                    for ns in np.arange(0,nsample,1):
                        index = np.random.choice(ntim, round(ntim*0.9), replace=False)
                        MLDgoodavgRandSamp[ns,:] = tmpG[index,:].mean('date') 
                        MLDbadavgRandSamp[ns,:]  = tmpB[index,:].mean('date')
                        MLDmeanavgRandSamp[ns,:] = tmpM[index,:].mean('date')
                        MLDpersavgRandSamp[ns,:] = tmpP[index,:].mean('date')
                        #MLDlagavgRandSamp[ns,:]  = tmpL[index,:].mean('date')
                        MLDPCgoodavgRandSamp[ns,:] = tmpGPC[index,:].mean('date') 
                        MLDPCbadavgRandSamp[ns,:]  = tmpBPC[index,:].mean('date')
                        MLDPCmeanavgRandSamp[ns,:] = tmpMPC[index,:].mean('date')
                        MLDPCpersavgRandSamp[ns,:] = tmpPPC[index,:].mean('date')
                        #MLDPCagavgRandSamp[ns,:]  = tmpLPC[index,:].mean('date')
                    
                    MLDgoodQ95AE[season] = MLDgoodavgRandSamp.quantile(0.95,dim='date')
                    MLDgoodQ05AE[season] = MLDgoodavgRandSamp.quantile(0.05,dim='date')
                    MLDbadQ95AE[season]  = MLDbadavgRandSamp.quantile(0.95,dim='date')
                    MLDbadQ05AE[season]  = MLDbadavgRandSamp.quantile(0.05,dim='date')
                    MLDmeanQ95AE[season]  = MLDmeanavgRandSamp.quantile(0.95,dim='date')
                    MLDmeanQ05AE[season]  = MLDmeanavgRandSamp.quantile(0.05,dim='date')
                    MLDpersQ95AE[season]  = MLDpersavgRandSamp.quantile(0.95,dim='date')
                    MLDpersQ05AE[season]  = MLDpersavgRandSamp.quantile(0.05,dim='date')
                    # MLDlagQ95AE[season]  = MLDlagavgRandSamp.quantile(0.95,dim='date')
                    # MLDlagQ05AE[season]  = MLDlagavgRandSamp.quantile(0.05,dim='date')
                    MLDgoodQ95PC[season] = MLDPCgoodavgRandSamp.quantile(0.95,dim='date')
                    MLDgoodQ05PC[season] = MLDPCgoodavgRandSamp.quantile(0.05,dim='date')
                    MLDbadQ95PC[season]  = MLDPCbadavgRandSamp.quantile(0.95,dim='date')
                    MLDbadQ05PC[season]  = MLDPCbadavgRandSamp.quantile(0.05,dim='date')
                    MLDmeanQ95PC[season]  = MLDPCmeanavgRandSamp.quantile(0.95,dim='date')
                    MLDmeanQ05PC[season]  = MLDPCmeanavgRandSamp.quantile(0.05,dim='date')
                    MLDpersQ95PC[season]  = MLDPCpersavgRandSamp.quantile(0.95,dim='date')
                    MLDpersQ05PC[season]  = MLDPCpersavgRandSamp.quantile(0.05,dim='date')
                    # MLDlagQ95PC[season]  = MLDPClagavgRandSamp.quantile(0.95,dim='date')
                    # MLDlagQ05PC[season]  = MLDPClagavgRandSamp.quantile(0.05,dim='date')

                    xvals = MLDavgRatio[season]['leadtime']
                    if vervar=='GLORYS':
                        label1='mean '+eType1
                        label2='mean '+eType2
                    if vervar=='ORAS':
                        label1='_mean '+eType1 
                        label2='_mean '+eType2    
                    yerrup = (MLDmeanQ95AE[season]- MLDavgAE[season])/MLDavgAE[season] 
                    yerrlo = (-MLDmeanQ05AE[season] + MLDavgAE[season])/MLDavgAE[season] 
                    yerr = [yerrlo,yerrup] 
                    axsB[1+svv,vv].errorbar(xvals,MLDavgRatio[season],yerr=yerr,color='black',linestyle=linestyle,lw=2)
                    yerrup = (MLDmeanQ95PC[season]- MLDavgPC[season])/MLDavgPC[season] 
                    yerrlo = (-MLDmeanQ05PC[season] + MLDavgPC[season])/MLDavgPC[season] 
                    yerr = [yerrlo,yerrup] 
                    axsB[1+svv+3,vv].errorbar(xvals,PCavgRatio[season],yerr=yerr,color='black',linestyle=linestyle,lw=2)
                    if svv==0:
                        yerrup = (MLDmeanQ95AE[season]- MLDavgAE[season])
                        yerrlo = (-MLDmeanQ05AE[season] + MLDavgAE[season])
                        yerr = [yerrlo,yerrup] 
                        axsB[0,vv].errorbar(xvals,MLDavgAE[season],yerr=yerr,color='black',linestyle=linestyle,lw=2,label=label1)
                        yerrup = (MLDmeanQ95PC[season]- MLDavgPC[season])
                        yerrlo = (-MLDmeanQ05PC[season] + MLDavgPC[season])
                        yerr = [yerrlo,yerrup] 
                        axsB[3,vv].errorbar(xvals,MLDavgPC[season],yerr=yerr,color='black',linestyle=linestyle,lw=2,label=label2)

                    if vervar=='GLORYS':
                        label1='persistence '+eType1
                        label2='persistence '+eType2
                    if vervar=='ORAS':
                        label1='_persistence '+eType1 
                        label2='_persistence '+eType2 

                    if svv==0:
                        yerrup = (MLDpersQ95AE[season]- MLDpersAE[season]) 
                        yerrlo = (-MLDpersQ05AE[season] + MLDpersAE[season]) 
                        yerr = [yerrlo,yerrup] 
                        axsB[0,vv].errorbar(xvals,MLDpersAE[season],yerr=yerr,color='tab:green',\
                                         linestyle=linestyle,lw=2,label=label1)
                        yerrup = (MLDpersQ95PC[season]- MLDpersPC[season]) 
                        yerrlo = (-MLDpersQ05PC[season] + MLDpersPC[season]) 
                        yerr = [yerrlo,yerrup] 
                        axsB[3,vv].errorbar(xvals,MLDpersPC[season],yerr=yerr,color='tab:green',\
                                         linestyle=linestyle,lw=2,label=label2)

                    print(MLDpersAE[season].min(),MLDpersAE[season].max())
                    
                    if vervar=='GLORYS':
                        label1='good '+eType1
                        label2='good '+eType2
                    if vervar=='ORAS':
                        label1='_good '+eType1
                        label2='_good '+eType2

                    yerrup = (MLDgoodQ95AE[season]- MLDgoodavgAE[season])/MLDavgAE[season] 
                    yerrlo = (-MLDgoodQ05AE[season]+ MLDgoodavgAE[season])/MLDavgAE[season]
                    yerr = [yerrlo,yerrup]
                    axsB[1+svv,vv].errorbar(xvals,MLDgoodRatio[season],yerr=yerr,color='tab:orange',\
                                         linestyle=linestyle,lw=2,label='_'+label1)
                    yerrup = (MLDgoodQ95PC[season]- MLDgoodavgPC[season])/MLDavgPC[season] 
                    yerrlo = (-MLDgoodQ05PC[season]+ MLDgoodavgPC[season])/MLDavgPC[season]
                    yerr = [yerrlo,yerrup]
                    axsB[1+svv+3,vv].errorbar(xvals,PCgoodRatio[season],yerr=yerr,color='tab:orange',\
                                         linestyle=linestyle,lw=2,label='_'+label2)    

                    if svv==0:
                        yerrup = (MLDgoodQ95AE[season]- MLDgoodavgAE[season])
                        yerrlo = (-MLDgoodQ05AE[season]+ MLDgoodavgAE[season])
                        yerr = [yerrlo,yerrup] 
                        axsB[0,vv].errorbar(xvals,MLDgoodavgAE[season],yerr=yerr,color='tab:orange',\
                                         linestyle=linestyle,lw=2,label=label1)
                        yerrup = (MLDgoodQ95PC[season]- MLDgoodavgPC[season])
                        yerrlo = (-MLDgoodQ05PC[season]+ MLDgoodavgPC[season])
                        yerr = [yerrlo,yerrup] 
                        axsB[3,vv].errorbar(xvals,MLDgoodavgPC[season],yerr=yerr,color='tab:orange',\
                                         linestyle=linestyle,lw=2,label=label2)
                    
                    if vervar=='GLORYS':
                        label1='poor '+eType1
                        label2='poor '+eType2
                    if vervar=='ORAS':
                        label1='_poor '+eType1 
                        label2='_poor '+eType2
                    yerrup = (MLDbadQ95AE[season]- MLDbadavgAE[season])/MLDavgAE[season] 
                    yerrlo = (-MLDbadQ05AE[season]+ MLDbadavgAE[season])/MLDavgAE[season]
                    yerr = [yerrlo,yerrup]
                    axsB[1+svv,vv].errorbar(xvals,MLDbadRatio[season],yerr=yerr,color='tab:blue',\
                                         linestyle=linestyle,lw=2,label='_'+label1)
                    yerrup = (MLDbadQ95PC[season]- MLDbadavgPC[season])/MLDavgPC[season] 
                    yerrlo = (-MLDbadQ05PC[season]+ MLDbadavgPC[season])/MLDavgPC[season]
                    yerr = [yerrlo,yerrup]
                    axsB[1+svv+3,vv].errorbar(xvals,PCbadRatio[season],yerr=yerr,color='tab:blue',\
                                         linestyle=linestyle,lw=2,label='_'+label2)
                    if svv==0:
                        yerrup = (MLDbadQ95AE[season]- MLDbadavgAE[season])
                        yerrlo = (-MLDbadQ05AE[season]+ MLDbadavgAE[season])
                        yerr = [yerrlo,yerrup]
                        axsB[0,vv].errorbar(xvals,MLDbadavgAE[season],yerr=yerr,color='tab:blue',\
                                         linestyle=linestyle,lw=2,label=label1)
                        yerrup = (MLDbadQ95PC[season]- MLDbadavgPC[season])
                        yerrlo = (-MLDbadQ05PC[season]+ MLDbadavgPC[season])
                        yerr = [yerrlo,yerrup]
                        axsB[3,vv].errorbar(xvals,MLDbadavgPC[season],yerr=yerr,color='tab:blue',\
                                         linestyle=linestyle,lw=2,label=label2)

                    # if vervar=='GLORYS':
                    #     label='lag forecast '+eType
                    # if vervar=='ORAS':
                    #     label='_lag forecast '+eType
                    # yerrup = (MLDlagQ95AE[season]- MLDlagAE[season])/MLDavgAE[season][ndictdiff::].values
                    # yerrlo = (-MLDlagQ05AE[season]+ MLDlagAE[season])/MLDavgAE[season][ndictdiff::].values
                    # yerr = [yerrlo,yerrup]
                    # axs[svv,vv].errorbar(xvals[ndictdiff::],MLDlagRatio[season],yerr=yerr,color='tab:grey',\
                    #                      linestyle=linestyle,lw=2,label=label)
                    # yerrup = (MLDlagQ95AE[season]- MLDlagAE[season])
                    # yerrlo = (-MLDlagQ05AE[season]+ MLDlagAE[season])
                    # yerr = [yerrlo,yerrup]
                    # axsF[svv,vv].errorbar(xvals[ndictdiff::],MLDlagAE[season],yerr=yerr,color='tab:grey',\
                    #                      linestyle=linestyle,lw=2,label=label)
                    # if svv==0:
                    #     axsB[0,vv].errorbar(xvals[ndictdiff::],MLDlagAE[season],yerr=yerr,color='tab:grey',\
                    #                      linestyle=linestyle,lw=2,label=label)
                        
                    titlevariables.append(varlabels[vv])    
                    titlesortvars.append(sortvarlabels[svv]) 

        if avg_type=='leadvarying':
            xticks = MLDavgRatio[season]['leadtime']
            xticklabels = avg_dict.keys()
        elif avg_type=='1d':
            xticks = MLDavgRatio[season]['leadtime'][::7]
            xticklabels = [*avg_dict.keys()]
            xticklabels = xticklabels[::7] 
        elif avg_type=='3d':
            xticks = MLDavgRatio[season]['leadtime'][::2]
            xticklabels = [*avg_dict.keys()]
            xticklabels = xticklabels[::2] 
        elif avg_type=='1w':
            xticks = MLDavgRatio[season]['leadtime'][::7]
            xticklabels = [*avg_dict.keys()]
            xticklabels = xticklabels[::7]         


        axsB[svv,vv].grid(True)
        for i, ax in enumerate(axsB.ravel()):
            ax.set_xticks(xticks)
            ax.set_xticklabels(xticklabels)  
            ax.grid(True)
            #j = np.mod(i,6)
            #ax.set_title(string.ascii_letters[i]+') '+titlevariables[j]+' conditioned on '+titlesortvars[j]+', lead '+avg_time+', '+season)
            if i<2:  
                ax.set_title(string.ascii_letters[i]+') '+titlevariables[i]+' conditioned on '+titlesortvars[i]+', lead '+avg_time+', '+season,loc='left')
                if titlevariables[i]=='SST':
                    ax.set_ylim([0,0.8])
                if titlevariables[i]=='MLD':
                    ax.set_ylim([0,18])
                if titlevariables[i]=='SSH':
                    ax.set_ylim([0,0.035])
                ax.set_ylabel('Absolute Error')
            elif i in [6,7]:
                ax.set_title(string.ascii_letters[i]+') '+titlevariables[i-6]+' conditioned on '+titlesortvars[i-6]+', lead '+avg_time+', '+season,loc='left')
                ax.set_ylim([0,1])
                ax.set_ylabel('Pattern Correlation')
            elif i in [2,3,4,5]:
                ax.set_title(string.ascii_letters[i]+') '+titlevariables[i-nvars]+' conditioned on '+titlesortvars[i-nvars]+', lead '+avg_time+', '+season,loc='left')
                ax.set_ylim([0.95,1.05])
                if avg_type=='leadvarying':
                    ax.set_ylim([0.95,1.05])
                ax.set_ylabel('Error Ratio') 
            elif i in [8,9,10,11]:  
                ax.set_title(string.ascii_letters[i]+') '+titlevariables[i-nvars-6]+' conditioned on '+titlesortvars[i-nvars-6]+', lead '+avg_time+', '+season,loc='left')  
                ax.set_ylabel('PC Ratio') 
                ax.set_ylim([0.9,1.1])
                if titlevariables[i-nvars-6]=='MLD':
                    ax.set_ylim([0.7,1.3])
                if avg_type=='leadvarying':
                    ax.set_ylim([0.95,1.05])
                    if titlevariables[i-nvars-6]=='MLD':
                        ax.set_ylim([0.85,1.15])
                  
        axsB[0,1].legend(prop={'size': 12})
        figB.tight_layout()
        plt.draw()

        if anom==True:
            fname = './plots/EnsCond/'+eType1+eType2+'_condskill_CCS'+climstr+avg_time+'_sort'+sortvarlabels[0]+sortvarlabels[1]+'_AVG'+avg_type+'_'+season+'.png'
        else:    
            fname = './plots/EnsCond/'+eType1+eType2+'_condskill_CCS_'+avg_time+'_sort'+sortvarlabels[0]+sortvarlabels[1]+'_AVG'+avg_type+'_'+season+'.png'
        figB.savefig(fname, dpi=600, format='png', metadata=None, bbox_inches=None, pad_inches=0.1,
            facecolor='auto', edgecolor='auto', backend=None)
        plt.close(figB)