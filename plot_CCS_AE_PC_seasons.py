import xarray as xr
import numpy as np
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import tools as tls

ANOM=True

#seasons = ['DJF','MAM','JJA','SON']
seasons = ['FMA','MJJ','ASO','NDJ']
nseas = len(seasons)
years = np.arange(2002,2020,1)
nyears = len(years)
vars = ['sst','mlotst010','zos']
varlabels = ['a) SST','b) MLD','c) SSH']
varlabels2 = ['d) SST','e) MLD','f) SSH']
nvars = len(vars)

# absolute error
print('absolute error')
path = '/data/mgehne/S2S/MAPP/data/AE/' 
pcpath = '/data/mgehne/S2S/MAPP/data/PattCorr/' 
for ss, season in enumerate(seasons):
    fig, axs = plt.subplots(ncols=3,figsize=(15, 5))
    for vv,var in enumerate(vars):
        if ANOM:
            ds = xr.open_dataset(path+'AE_'+var+'_anom_ecmf_2022_CCS_'+season+'.nc')
        else:
            ds = xr.open_dataset(path+'AE_'+var+'_ecmf_2022_CCS_'+season+'.nc')

        G = ds['AEglorys'].mean('number')
        O = ds['AEoras'].mean('number')
        GO = ds['AEobs']
        leadtime = ds['leadtime']
        cs = axs[vv].plot(leadtime/24,G,color='tab:orange',label='ECMWF vs GLORYS',linewidth=2)
        axs[vv].plot(leadtime/24,O,color='tab:blue',label='ECMWF vs ORAS5',linewidth=2)
        axs[vv].plot(leadtime/24,GO,color='grey',label='GLORYS vs ORAS5',linewidth=2)
        axs[vv].set_ylabel('AE')
        axs[vv].set_xlabel('lead time (day)')
        axs[vv].set_xlim([1,45])
        axs[vv].set_title(varlabels[vv],loc='left')
        axs[vv].set_title(season,loc='right')
        
    for i, ax in enumerate(axs.ravel()): 
        ax.grid()
    if ANOM:
        axs[0].set_ylim([0.1,0.8])   
        axs[1].set_ylim([2,19]) 
        axs[2].set_ylim([0.015,0.04]) 
    else:
        axs[0].set_ylim([0.1,1.2])   
        axs[1].set_ylim([2,20]) 
        axs[2].set_ylim([0.015,0.05])    
    axs[0].legend(loc='upper left')   
    
    plt.tight_layout()
    plt.draw()
        
    if ANOM:
        fname = 'plots/CCS_AE_anom_ecmf_2022_'+season+'.png'
    else:            
        fname = 'plots/CCS_AE_ecmf_2022_'+season+'.png'
    fig.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')

# pattern correlation
print('pattern correlation')
for ss, season in enumerate(seasons):
    fig, axs = plt.subplots(ncols=3,figsize=(15, 5))
    for vv,var in enumerate(vars):
        try:
            ds = xr.open_dataset(pcpath+'PC_'+var+'_ecmf_2022_CCS_'+season+'.nc')
        except FileNotFoundError:
            continue    
        G = ds['PCglorys'].mean('number')
        O = ds['PCoras'].mean('number')
        GO = ds['PCobs']
        leadtime = ds['leadtime']
        cs = axs[vv].plot(leadtime/24,G,color='tab:orange',label='ECMWF vs GLORYS',linewidth=2)
        axs[vv].plot(leadtime/24,O,color='tab:blue',label='ECMWF vs ORAS5',linewidth=2)
        axs[vv].plot(leadtime/24,GO,color='grey',label='GLORYS vs ORAS5',linewidth=2)
        axs[vv].set_ylabel('Pattern Correlation')
        axs[vv].set_xlabel('lead time (day)')
        axs[vv].set_xlim([1,45])
        axs[vv].set_title(varlabels[vv],loc='left')
        axs[vv].set_title(season,loc='right') 
        
    for i, ax in enumerate(axs.ravel()): 
        ax.grid()
        ax.set_ylim([0,0.9])
    axs[0].legend(loc='upper right')   
    
    plt.tight_layout()
    plt.draw()
        
    fname = 'plots/CCS_PC_ecmf_2022_'+season+'.png'
    fig.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')


# pattern correlation AND absolute error
print('absolute error and pattern correlation')
for ss, season in enumerate(seasons):
    fig, axs = plt.subplots(ncols=3, nrows=2, figsize=(15, 10))
    for vv,var in enumerate(vars):
        try:
            ds = xr.open_dataset(pcpath+'PC_'+var+'_ecmf_2022_CCS_'+season+'.nc')
        except FileNotFoundError:
            continue    
        G = ds['PCglorys'].mean('number')
        O = ds['PCoras'].mean('number')
        GO = ds['PCobs']
        leadtime = ds['leadtime']
        cs = axs[1,vv].plot(leadtime/24,G,color='tab:orange',label='ECMWF vs GLORYS',linewidth=2)
        axs[1,vv].plot(leadtime/24,O,color='tab:blue',label='ECMWF vs ORAS5',linewidth=2)
        axs[1,vv].plot(leadtime/24,GO,color='grey',label='GLORYS vs ORAS5',linewidth=2)
        axs[1,vv].set_ylabel('Pattern Correlation')
        axs[1,vv].set_title(varlabels2[vv],loc='left')
        axs[1,vv].set_title(season,loc='right') 
        ds = xr.open_dataset(path+'AE_'+var+'_anom_ecmf_2022_CCS_'+season+'.nc')
        G = ds['AEglorys'].mean('number')
        O = ds['AEoras'].mean('number')
        GO = ds['AEobs']
        cs = axs[0,vv].plot(leadtime/24,G,color='tab:orange',label='ECMWF vs GLORYS',linewidth=2)
        axs[0,vv].plot(leadtime/24,O,color='tab:blue',label='ECMWF vs ORAS5',linewidth=2)
        axs[0,vv].plot(leadtime/24,GO,color='grey',label='GLORYS vs ORAS5',linewidth=2)
        axs[0,vv].set_ylabel('Absolute Error')
        axs[0,vv].set_title(varlabels[vv],loc='left')
        axs[0,vv].set_title(season,loc='right') 
        
    for i, ax in enumerate(axs.ravel()): 
        ax.grid()
        ax.set_ylim([0,0.9])
        ax.set_xlabel('lead time (day)')
        ax.set_xlim([1,45])
    axs[0,0].legend(loc='upper left')   
    if ANOM:
        axs[0,0].set_ylim([0.1,0.8])   
        axs[0,1].set_ylim([2,19]) 
        axs[0,2].set_ylim([0.01,0.04]) 
    else:
        axs[0,0].set_ylim([0.1,1.2])   
        axs[0,1].set_ylim([2,20]) 
        axs[0,2].set_ylim([0.015,0.05])     
    
    plt.tight_layout()
    plt.draw()
        
    if ANOM:   
        fname = 'plots/CCS_AE_anom_PC_ecmf_2022_'+season+'.png' 
    else:    
        fname = 'plots/CCS_AE_PC_ecmf_2022_'+season+'.png'
    fig.savefig(fname, dpi=600, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')    