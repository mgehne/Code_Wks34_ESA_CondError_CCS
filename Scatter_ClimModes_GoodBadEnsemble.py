import numpy as np
import xarray as xr
import pandas as pd
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import string

variables = ['sst','mlotst010','zos']
varlabels = ['SST','MLD','SSH']

sortvarlabels = ['gh500','v10']
#sortvarlabels = ['mld']

Indeces = ['NINO34', 'PMM', 'PNA', 'NPGO', 'RMM']
#Index = 'NINO34' # 'PMM' 'PNA' 'NINO34' 'NPGO' 'RMM'

avg_times = ['1d4d']
plot_time = '1w1w'
avg_dict = {'1d4d':24*np.arange(1,5),
           '1w1w':24*np.arange(8,15),
           '2w2w':24*np.arange(15,29)}
plot_times=['1d4d','1w1w','2w2w']
iplot = plot_times.index(plot_time)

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

anom = True
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

eType = 'AE'
# read error from files
if eType=='AE':
    path = '/data/mgehne/S2S/MAPP/data/AE/'
else:
    path = '/data/mgehne/S2S/MAPP/data/PattCorr/' 

modelyear = 2022

#years = [2002, 2003]
years = np.arange(modelyear-20,modelyear-2,1)
nyear = len(years)

seasons = ['FMA','MJJ','ASO','NDJ']
seasonmonths = [[2,3,4],[5,6,7],[8,9,10],[11,12,1]]

experiment = 'ecmf'  #['obs', 'v16highres', 'ca_v16highres']

# read model and verification data from preprocessed files
pathout = '/data/mgehne/S2S/MAPP/data/Scatter/'


##########################################
# read climate indices
ds = xr.open_dataset('/data/mgehne/S2S/MAPP/data/pmm.nc')
pmm = ds.value.sel(time=slice('2002-01-01','2022-12-31'))
ds = xr.open_dataset('/data/mgehne/S2S/MAPP/data/nino34.long.anom.nc')
nino34 = ds.value.sel(time=slice('2002-01-01','2022-12-31'))
ds = xr.open_dataset('/data/mgehne/S2S/MAPP/data/npgo.nc')
npgo = ds.value.sel(time=slice('2002-01-01','2022-12-31'))
ds = xr.open_dataset('/data/mgehne/S2S/MAPP/data/pna.nc')
pna = ds.value.sel(time=slice('2002-01-01','2022-12-31'))
data = pd.read_csv('/data/mgehne/S2S/MAPP/data/rmm.1x.txt',  header=None, delim_whitespace=True, names=['yyyy','mm','dd', 'pc1','pc2','phase','amp','source'])
DATES = data.yyyy.values*10000 + data.mm.values*100 + data.dd.values
MONTHS = data.mm.values
DAYS = data.dd.values
rmm_time = pd.to_datetime(DATES, format='%Y%m%d') 
PC1 = data.pc1.values
PC2 = data.pc2.values
rmm = xr.DataArray(np.sqrt(np.square(PC1) + np.square(PC2)),dims=('time'),coords={'time':rmm_time})
rmm = rmm.sel(time=slice('2002-01-01','2022-12-31'))

##########################################
for svv, sortvarlabel in enumerate(sortvarlabels):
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
        latMin = 10
        latMax = 60
        lonMin = 210
        lonMax = 240
    if sortvarlabel=='u10':
        # u10 - sst/mld/ssh
        latMin = 10
        latMax = 50
        lonMin = 190
        lonMax = 230
    for ss,season in enumerate(seasons):
        TSgoodSeason = {}
        TSbadSeason  = {}
        TSmeanSeason = {}
        TSpmmSeason  = {}
        TSpnaSeason  = {}
        TSensoSeason  = {}
        TSnpgoSeason  = {}
        TSrmmSeason  = {}

        # MLDgoodavgAE = {}
        # MLDbadavgAE  = {}
        # MLDavgAE     = {}
        # MLDpersAE    = {}
        # MLDpersMAE   = {}
        # MLDlagAE     = {}
        # MLDgoodRatio = {}
        # MLDbadRatio  = {}
        # MLDavgRatio  = {}
        # MLDpersRatio = {} 
        # MLDpersMRatio = {} 
        # MLDlagRatio  = {}

        fig, axs = plt.subplots(ncols=3, nrows=5, figsize=(15, 15))

        for iind, Index in enumerate(Indeces): 

            for avg_time in avg_times:
                VerVars  = ['GLORYS','ORAS']
                titlevariables = []
                titlesortvars = []
                for vervar in VerVars:
                    print('plotting lead/average '+avg_time+':')
                    if vervar=='ORAS':
                        vervarl = 'ORAS5'
                    else:
                        vervarl = vervar    
                    # read in sorted ensemble members for the given lead/average time
                    if anom==True:
                        if sortvarlabel in ['sst', 'mld', 'zos']:
                            filelist = glob.glob('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_anom'+climstr+
                                                 sortvarlabel+'_AE_'+vervarl+'_'+avg_time+'_20??.nc')
                        else:    
                            filelist = glob.glob('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort_anom'+climstr+
                                                 sortvarlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+
                                            '_ERA5_'+avg_time+'_20??.nc')
                    else:    
                        filelist = glob.glob('/data/mgehne/S2S/MAPP/data/EnsCond/Nsort'+climstr+
                                            sortvarlabel+'_AE_'+str(latMin)+'-'+str(latMax)+'_'+str(lonMin)+'-'+str(lonMax)+
                                            '_ERA5_'+avg_time+'_20??.nc')
                    dsSort = xr.open_mfdataset(filelist)


                    for vv,var in enumerate(variables):
                        varlabel = varlabels[vv]
                        filename = path+eType+climstr+var+'_ecmf_2022_CCS.nc'
                        if eType=='AE':
                            if anom:
                                filename = path+eType+climstr+var+'_anom_ecmf_2022_CCS.nc'    
                    
                        print(filename)
                        ds = xr.open_dataset(filename)

                        if eType=='AE':
                            AEglorys = ds['AEglorys']
                            AEoras = ds['AEoras']
                        else:
                            AEglorys = ds['PCglorys']
                            AEoras = ds['PCoras']

                        print('load data arrays')
                        AEglorys.load()
                        AEoras.load()

                        # average lead times - keep as DataArray
                        print('make data arrays')
                        AE_oras_leadavg = xr.DataArray(np.full((AEoras[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                        coords={'date':AEoras.date,'leadtime':AEoras.leadtime[0:len(avg_dict)],'number':AEoras.number})
                        #AE_oras_leadavg.load()
                        AE_glorys_leadavg = xr.DataArray(np.full((AEglorys[:,0:len(avg_dict),:].shape),np.nan), dims=('date','leadtime','number'),
                                                        coords={'date':AEglorys.date,'leadtime':AEglorys.leadtime[0:len(avg_dict)],'number':AEglorys.number}) 
                        #AE_glorys_leadavg.load() 

                        print('averaging in lead time')
                        for ll, label in enumerate(avg_dict.keys()):
                            print(label)
                            tmp = AEoras.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                            print('compute absolute error oras')
                            AE_oras_leadavg[:,ll,:] = tmp.values
                            tmp = AEglorys.sel(leadtime=avg_dict[label]).mean(('leadtime'))
                            print('compute absolute error glorys')
                            AE_glorys_leadavg[:,ll,:] = tmp.values

                        # use only common dates
                        commondates = np.intersect1d(AE_oras_leadavg['date'],dsSort['date'])
                        Nsort = dsSort['Nsort'].sel(date=commondates)
                        Ngood = Nsort[:,0:1].astype(int)
                        Nbad  = Nsort[:,10::].astype(int)

                        print('compute good and poor mean '+eType+' by season:')
                    
                        print('verification: '+vervar)

                        if vervar=='GLORYS':
                            AE = AE_glorys_leadavg
                            vervar2 = 'ORAS'
                            linestyle='solid'
                        elif vervar=='ORAS':
                            AE = AE_oras_leadavg   
                            vervar2 = 'GLORYS'    
                            linestyle='dashed' 

                        print('average good and poor ensemble members for lead/average '+avg_time+':')
                                
                        TS = AE.sel(date=commondates)
                        time = pd.to_datetime(TS.date.values) 
                        TS = TS.sel(date=time[time.month.isin(seasonmonths[ss])]).load()
                        timeS = pd.to_datetime(TS.date.values) 
                        TSpmm 	= TS[:,0,0].copy()
                        TSpna 	= TS[:,0,0].copy()
                        TSenso 	= TS[:,0,0].copy()
                        TSnpgo 	= TS[:,0,0].copy()
                        TSrmm 	= TS[:,0,0].copy()
                        for itime,tt in enumerate(timeS):
                            TSpmm[itime]  = pmm.sel(time=tt,method='nearest')
                            TSpna[itime]  = pna.sel(time=tt,method='nearest')
                            TSenso[itime] = nino34.sel(time=tt,method='nearest')
                            TSnpgo[itime] = npgo.sel(time=tt,method='nearest') 
                            TSrmm[itime]  = rmm.sel(time=tt,method='nearest')  

                        NG = Ngood.sel(date=time[time.month.isin(seasonmonths[ss])])
                        NB = Nbad.sel(date=time[time.month.isin(seasonmonths[ss])])

                        TSgood = TS[:,:,0].copy()
                        TSbad  = TS[:,:,10].copy()

                        for dd, date in enumerate(TS.date):
                            TSgood[dd,:] = TS[dd,:,NG[dd,:].values].mean('number') 
                            TSbad[dd,:]  = TS[dd,:,NB[dd,:].values].mean('number') 

                        TSmean = TS.mean('number')    

                        TSgoodSeason[season] = TSgood
                        TSbadSeason[season] = TSbad
                        TSmeanSeason[season] = TS.mean('number')
                        TSpmmSeason[season] = TSpmm
                        TSpnaSeason[season] = TSpna
                        TSensoSeason[season] = TSenso
                        TSnpgoSeason[season] = TSnpgo
                        TSrmmSeason[season] = TSrmm
                        if Index=='PMM':
                            TSindex = TSpmmSeason
                        if Index=='PNA':
                            TSindex = TSpnaSeason
                        if Index=='NINO34':
                            TSindex = TSensoSeason
                        if Index=='NPGO':
                            TSindex = TSnpgoSeason
                        if Index=='RMM':
                            TSindex = TSrmmSeason    
                        
                        if vervar=='GLORYS':
                            label='good '+eType
                            marker='o'
                            linestyle='-'
                        if vervar=='ORAS':
                            label='_good '+eType
                            marker='^'
                            linestyle='--'
                        axs[iind,vv].scatter(TSindex[season],(TSgood[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot],\
                                            color='tab:orange',marker=marker,label=label,facecolors='none',alpha=0.3)
                        [m, b], residuals, rank, sv, rcond = np.polyfit(TSindex[season],(TSgood[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot], 1,full=True)
                        SSR = np.sum(np.square((TSgood[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot] - (m*TSindex[season]+b)))
                        SST = np.sum(np.square((TSgood[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot] - np.mean((TSgood[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot])))
                        rsquareG = 1-SSR/SST
                        axs[iind,vv].plot(TSindex[season], m*TSindex[season]+b, linestyle=linestyle, color='tab:orange')    

                        if vervar=='GLORYS':
                            label='poor '+eType
                            marker='o'
                            linestyle='-'
                        if vervar=='ORAS':
                            label='_poor '+eType
                            marker='^'
                            linestyle='--'
                        axs[iind,vv].scatter(TSindex[season],(TSbad[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot],\
                                            color='tab:blue',marker=marker,label=label,facecolors='none',alpha=0.3)
                        [m, b], residuals, rank, sv, rcond = np.polyfit(TSindex[season],(TSbad[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot], 1,full=True)
                        SSR = np.sum(np.square((TSbad[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot] - (m*TSindex[season]+b)))
                        SST = np.sum(np.square((TSbad[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot] - np.mean((TSbad[:,iplot]-TSmean[:,iplot])/TSmean[:,iplot])))
                        rsquareB = 1-SSR/SST
                        axs[iind,vv].plot(TSindex[season], m*TSindex[season]+b, linestyle=linestyle, color='tab:blue')

                        titlevariables.append(varlabels[vv])    
                        titlesortvars.append(sortvarlabel) 
                        R2str = '%.3f' % rsquareG+', '+'%.3f' % rsquareB+' '+vervar
                        axs[iind,vv].grid(True)
                        #axs[iind,vv].text(0.05, 0.95, textstr, transform=ax.transAxes, fontsize=14,verticalalignment='top')
                        if vervar=='GLORYS':
                            axs[iind,vv].text(0.05, 0.95, R2str, transform=axs[iind,vv].transAxes,  verticalalignment='top')
                        if vervar=='ORAS':
                            axs[iind,vv].text(0.05, 0.05, R2str, transform=axs[iind,vv].transAxes, verticalalignment='bottom')    

                        axs[iind,vv].set_title(string.ascii_letters[vv + iind*len(variables)]+') '+varlabels[vv]+' conditioned on '+sortvarlabel+', lead '+avg_time+', '+season,loc='left')
                        axs[iind,vv].set_ylim([-0.4,0.4])
                        if Index=='PMM':
                            axs[iind,vv].set_xlim([-9,9])
                        if Index=='PNA':
                            axs[iind,vv].set_xlim([-2.6,2.6])
                        if Index=='NINO34':
                            axs[iind,vv].set_xlim([-2.6,2.6])
                        if Index=='NPGO':
                            axs[iind,vv].set_xlim([-3.5,3.5])    
                        if Index=='RMM':
                            axs[iind,vv].set_xlim([0,4])        
                        axs[iind,vv].set_ylabel('Error Difference Ratio')
                        axs[iind,vv].set_xlabel(Index)

        axs[0,0].legend(prop={'size': 'medium'})
        plt.tight_layout()
        plt.draw()

        if anom==True:
            #fname = './plots/Scatter/'+eType+climstr+'scatter_'+plot_time+'_sort'+sortvarlabel+'_'+avg_time+'_'+season+'.png'
            fname = './plots/Scatter/'+eType+climstr+'scatter_'+plot_time+'_sort'+sortvarlabel+'_best_'+avg_time+'_'+season+'.png'
        else:    
            fname = './plots/Scatter/'+eType+'_'+plot_time+'_sort'+sortvarlabels+'_'+avg_time+'_'+season+'.png'
        plt.savefig(fname, dpi=600, format='png', metadata=None, bbox_inches=None, pad_inches=0.1,
            facecolor='auto', edgecolor='auto', backend=None)
        plt.close(fig)

	