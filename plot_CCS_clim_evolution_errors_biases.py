import xarray as xr
import numpy as np
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.colors as colors
import pandas as pd
import tools as tls
import geopandas as gpd

# error region
print('loading shapefile:')
shpfile = gpd.read_file('./LMEs66.shp')  

ANOM=True
smoothClim = True
climstr = '_'
if smoothClim:
	climstr = '_smooth_'

path = '/data/mgehne/S2S/MAPP/data/processed/'

vars = ['sst','mlotst010','zos']
varlabels = ['SST','MLD','SSH']

fig, axs = plt.subplots(ncols=3,nrows=len(vars),figsize=(20, 15))
fig_nodiff, axs_nodiff = plt.subplots(ncols=3,nrows=len(vars),figsize=(20, 15))
fig_ddt, axs_ddt = plt.subplots(ncols=3,nrows=len(vars),figsize=(20, 15))
fig_var, axs_var = plt.subplots(ncols=3,nrows=len(vars),figsize=(20, 15))
fig_varR, axs_varR = plt.subplots(ncols=3,nrows=len(vars),figsize=(20, 15))

titles = []
titles_nodiff = []
titles_ddt = []
titles_var = []
titles_varR = []
abcs = ['a','b','c','d','e','f','g','h','i']

for vv,var in enumerate(vars):
    print('=================================================================')
    print("reading variable: "+var)
    varlabel = varlabels[vv]

    if ANOM:
        if var=='mlotst010':
            filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon120-260_2002-2018_mean.nc') 
        else:	 
            filelist = glob.glob(path+'ModelVerif_anom'+climstr+var+'_ecmf_2022_lat-20-80_lon0-360_2002-2018_mean.nc')  
    else:
        if var=='mlotst010':
            filelist = glob.glob(path+'ModelVerif_'+var+'_ecmf_2022_lat-20-80_lon120-260_2002-2018_mean.nc') 
        else:	
            filelist = glob.glob(path+'SmallDomain/ModelVerif_'+var+'_ecmf_2022_lat0-60_lon130-290_2002-2018_mean.nc')      
    ds = xr.open_mfdataset(filelist)

    if ANOM:
        model = ds['Data']
    else:    
        if var=='sst':
            model = ds['Data'] - 273.15
        else:
            model = ds['Data']
    glorys = ds['Verif']
    oras  = ds['Verif_ORAS']

    # assign time coordinates
    time = pd.to_datetime(model.date.values) 
    model  = model.assign_coords(date=time)
    glorys = glorys.assign_coords(date=time)
    oras   = oras.assign_coords(date=time)

    print(model)
    print(oras)
    print(glorys)

    lat = oras.latitude
    latweights = np.cos(lat/180*np.pi)

    # mask out CCS region using the shapefile
    Mask = tls.generate_mask_array(oras.longitude,oras.latitude,shpfile)
    print("applying mask to data arrays")
    region_model_clim = model*Mask.values
    region_glorys_clim = glorys*Mask.values
    region_oras_clim = oras*Mask.values

    # compute variance over the CCS
    tmp = region_model_clim.mean(('number'))
    var_model  = tmp.var(('latitude','longitude'))
    var_glorys = region_glorys_clim.var(('latitude','longitude'))
    var_oras   = region_oras_clim.var(('latitude','longitude'))
    print(np.min(var_oras),np.min(var_glorys),np.min(var_model))


    # compute mean over the CCS
    region_model_clim = region_model_clim.weighted(latweights).mean(('number','latitude','longitude'))
    region_glorys_clim = region_glorys_clim.weighted(latweights).mean(('latitude','longitude'))
    region_oras_clim = region_oras_clim.weighted(latweights).mean(('latitude','longitude'))
    print(np.min((region_model_clim - region_glorys_clim).values),np.max((region_model_clim - region_glorys_clim).values))

    ddt_model  = region_model_clim[:,1::] - region_model_clim[:,0:-1].values
    ddt_glorys = region_glorys_clim[:,1::] - region_glorys_clim[:,0:-1].values
    ddt_oras   = region_oras_clim[:,1::] - region_oras_clim[:,0:-1].values


    leadtime = region_model_clim['leadtime']
    date = region_model_clim['date']

    if ANOM:
        cmap = 'RdBu_r'
        cmap_diff = 'RdBu_r'
        cmap_var = 'YlOrBr'
        vRlevels = [0.1,0.3,0.5,0.7,0.9,1.1,2,3,4,5] #[0.2,0.4,0.6,0.8,1,2,3,4,5,6]#np.arange(0,3,0.2)
        if var=='sst':
            levels = np.arange(-0.22,0.23,0.04)
            difflevels = np.arange(-0.22,0.23,0.04)
            vlevels = np.arange(0.01,0.11,0.01)
        if var=='mlotst010':
            levels = np.arange(-5.5,6,1)
            difflevels = np.arange(-5.5,6,1)  
            vlevels = np.arange(2,30,2)    
        if var=='zos':
            levels = np.arange(-0.0325,0.035,0.005) 
            difflevels = [-0.02,-0.01,-0.005,-0.0025,-0.001,-0.0005,0.0005,0.001,0.0025,0.005,0.01,0.02]  
            vlevels = np.arange(0,0.00007,0.00001)
    else:        
        cmap = 'rainbow'
        cmap_diff = 'RdBu_r'
        if var=='sst':
            levels = np.arange(14.5,21.5,0.5)
            difflevels = np.arange(-0.9,0.95,0.2)
        if var=='mlotst010':
            levels = np.arange(5,60,5)
            difflevels = np.arange(-18,19,4)      
        if var=='zos':
            levels = np.arange(0.15,0.27,0.01) 
            #difflevels = np.arange(-0.0325,0.035,0.005) 
            difflevels = [-0.04,-0.03,-0.02,-0.01,-0.005,-0.0025,0.0025,0.005,0.01,0.02,0.03,0.04]          
  
    # print("plot mean:")

    # titles_nodiff.append(abcs[vv*3+0]+') ECMF '+varlabel)
    # titles_nodiff.append(abcs[vv*3+1]+') GLORYS '+varlabel)
    # titles_nodiff.append(abcs[vv*3+2]+') ORAS5 '+varlabel) 
    
    # cs = axs_nodiff[vv,0].contourf(leadtime/24,date,region_model_clim,levels=levels,cmap=cmap)
    # axs_nodiff[vv,0].set_ylabel('month-day')
    # fig_nodiff.colorbar(cs, ax=axs_nodiff[vv,0])
    
    # cs = axs_nodiff[vv,1].contourf(leadtime/24,date,region_glorys_clim,levels=levels,cmap=cmap)
    # axs_nodiff[vv,1].contour(leadtime/24,date,region_model_clim,levels=levels[::2],linewidths=1,colors='k')
    # fig_nodiff.colorbar(cs, ax=axs_nodiff[vv,1])
    
    # cs = axs_nodiff[vv,2].contourf(leadtime/24,date,region_oras_clim,levels=levels,cmap=cmap)
    # axs_nodiff[vv,2].contour(leadtime/24,date,region_model_clim,levels=levels[::2],linewidths=1,colors='k')
    # fig_nodiff.colorbar(cs, ax=axs_nodiff[vv,2])

    # print("plot mean and diff:")
       
    # titles.append(abcs[vv*3+0]+') ECMF '+varlabel)
    # titles.append(abcs[vv*3+1]+') ECMF - GLORYS '+varlabel)
    # titles.append(abcs[vv*3+2]+') ECMF - ORAS5 '+varlabel) 
    
    # cs = axs[vv,0].contourf(leadtime/24,date,region_model_clim,levels=levels,cmap=cmap)
    # axs[vv,0].set_ylabel('month-day')
    # fig.colorbar(cs, ax=axs[vv,0])
    
    # cs_diff = axs[vv,1].contourf(leadtime/24,date,region_model_clim - region_glorys_clim,levels=difflevels,cmap=cmap_diff)
    # axs[vv,1].contour(leadtime/24,date,region_model_clim,levels=levels[::2],linewidths=1,colors='k')
    # fig.colorbar(cs_diff, ax=axs[vv,1])
    
    # cs_diff = axs[vv,2].contourf(leadtime/24,date,region_model_clim - region_oras_clim,levels=difflevels,cmap=cmap_diff)
    # axs[vv,2].contour(leadtime/24,date,region_model_clim,levels=levels[::2],linewidths=1,colors='k')
    # fig.colorbar(cs_diff, ax=axs[vv,2])

    print("plot variance:")

    titles_var.append(abcs[vv*3+0]+') ECMF '+varlabel)
    titles_var.append(abcs[vv*3+1]+') GLORYS '+varlabel)
    titles_var.append(abcs[vv*3+2]+') ORAS5 '+varlabel) 
    
    cs_var = axs_var[vv,0].contourf(leadtime/24,date,var_model,levels=vlevels,cmap=cmap_var)
    axs_var[vv,0].set_ylabel('month-day')
    fig.colorbar(cs_var, ax=axs_var[vv,0])
    
    cs_var = axs_var[vv,1].contourf(leadtime/24,date,var_glorys,levels=vlevels,cmap=cmap_var)
    axs_var[vv,1].contour(leadtime/24,date,var_model,levels=vlevels[::2],linewidths=1,colors='k')
    fig.colorbar(cs_var, ax=axs_var[vv,1])
    
    cs_var = axs_var[vv,2].contourf(leadtime/24,date,var_oras,levels=vlevels,cmap=cmap_var)
    axs_var[vv,2].contour(leadtime/24,date,var_model,levels=vlevels[::2],linewidths=1,colors='k')
    fig.colorbar(cs_var, ax=axs_var[vv,2])

    print("plot variance ratio:")
    norm = colors.BoundaryNorm(boundaries=vRlevels, ncolors=256)
    titles_varR.append(abcs[vv*3+0]+') ECMF '+varlabel)
    titles_varR.append(abcs[vv*3+1]+') ECMF/GLORYS '+varlabel)
    titles_varR.append(abcs[vv*3+2]+') ECMF/ORAS5 '+varlabel) 
    
    cs_varR = axs_varR[vv,0].contourf(leadtime/24,date,var_model,levels=vlevels,cmap=cmap_var)
    axs_varR[vv,0].set_ylabel('month-day')
    fig.colorbar(cs_varR, ax=axs_varR[vv,0])
    
    cs_varR = axs_varR[vv,1].contourf(leadtime/24,date,var_model/var_glorys,levels=vRlevels,norm=norm,cmap=cmap_diff)
    axs_varR[vv,1].contour(leadtime/24,date,var_model,levels=vlevels[::2],linewidths=1,colors='k')
    fig.colorbar(cs_varR, ax=axs_varR[vv,1])
    
    cs_varR = axs_varR[vv,2].contourf(leadtime/24,date,var_model/var_oras,levels=vRlevels,norm=norm,cmap=cmap_diff)
    axs_varR[vv,2].contour(leadtime/24,date,var_model,levels=vlevels[::2],linewidths=1,colors='k')
    fig.colorbar(cs_varR, ax=axs_varR[vv,2])


    # print("plot DDT:")
    # cmap = 'RdBu_r'
    # if ANOM:
    #     if var=='sst':
    #         levels = np.arange(-0.9,0.95,0.2)
    #         difflevels = np.arange(-0.55,0.6,0.1)
    #     if var=='mlotst010':
    #         levels = np.arange(-18,19,4)
    #         difflevels = np.arange(-5.5,6,1)      
    #     if var=='zos':
    #         levels = np.arange(-0.0325,0.035,0.005) 
    #         difflevels = np.arange(-0.0055,0.0065,0.001) 
    # else: 
    #     if var=='sst':
    #         levels = np.arange(14.5,21.5,0.5)
    #         difflevels = np.arange(-0.275,0.285,0.05)
    #     if var=='mlotst010':
    #         levels = np.arange(5,60,5)
    #         difflevels = np.arange(-6.5,7,1)      
    #     if var=='zos':
    #         levels = np.arange(0.15,0.27,0.01) 
    #         difflevels = np.arange(-0.0055,0.0065,0.001) 
    #         #difflevels = [-0.04,-0.03,-0.02,-0.01,-0.005,-0.0025,0.0025,0.005,0.01,0.02,0.03,0.04]          
  
    # titles_ddt.append(abcs[vv*3+0]+') ECMF '+varlabel+' d/dt')
    # titles_ddt.append(abcs[vv*3+1]+') GLORYS '+varlabel+' d/dt')
    # titles_ddt.append(abcs[vv*3+2]+') ORAS5 '+varlabel+' d/dt') 

    # cs_ddt = axs_ddt[vv,0].contourf(leadtime[1::]/24,date,ddt_model,levels=difflevels,cmap=cmap)
    # axs_ddt[vv,0].set_ylabel('month-day')
    # fig_ddt.colorbar(cs_ddt, ax=axs_ddt[vv,0])
    
    # cs_diff = axs_ddt[vv,1].contourf(leadtime[1::]/24,date,ddt_glorys,levels=difflevels,cmap=cmap)
    # fig_ddt.colorbar(cs_diff, ax=axs_ddt[vv,1])
    
    # cs_diff = axs_ddt[vv,2].contourf(leadtime[1::]/24,date,ddt_oras,levels=difflevels,cmap=cmap)
    # fig_ddt.colorbar(cs_diff, ax=axs_ddt[vv,2])
      
# for i, ax in enumerate(axs.ravel()): 
#     ax.set_title(titles[i])
#     ax.set_xlim([0,45])
#     ax.set_xticks(np.arange(0,46,5))
#     #ax.set_xlim([0,5])
#     #ax.set_xticks(np.arange(0,6,1))
#     ax.yaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
#     ax.set_xlabel('lead time (days)')
# for i, ax in enumerate(axs_nodiff.ravel()): 
#     ax.set_title(titles_nodiff[i])
#     ax.set_xlim([0,45])
#     ax.set_xticks(np.arange(0,46,5))
#     #ax.set_xlim([0,5])
#     #ax.set_xticks(np.arange(0,6,1))
#     ax.yaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
#     ax.set_xlabel('lead time (days)')   
for i, ax in enumerate(axs_var.ravel()): 
    ax.set_title(titles_var[i])
    ax.set_xlim([0,45])
    ax.set_xticks(np.arange(0,46,5))
    #ax.set_xlim([0,5])
    #ax.set_xticks(np.arange(0,6,1))
    ax.yaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    ax.set_xlabel('lead time (days)') 
for i, ax in enumerate(axs_varR.ravel()): 
    ax.set_title(titles_varR[i])
    ax.set_xlim([0,45])
    ax.set_xticks(np.arange(0,46,5))
    #ax.set_xlim([0,5])
    #ax.set_xticks(np.arange(0,6,1))
    ax.yaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    ax.set_xlabel('lead time (days)')          
# for i, ax in enumerate(axs_ddt.ravel()): 
#     ax.set_title(titles_ddt[i])
#     ax.set_xlim([1,45])
#     ax.set_xticks(np.arange(0,46,5))
#     #ax.set_xlim([0,5])
#     #ax.set_xticks(np.arange(0,6,1))
#     ax.yaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
#     ax.set_xlabel('lead time (days)')    

if ANOM:
    ##fname = 'plots/CCS_ecmf_2022_anom_obs_clim_lead0-5.png'
    # fname = 'plots/CCS_ecmf_2022_anom'+climstr+'obs_clim.png'
    # fig.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    # fname = 'plots/CCS_ecmf_2022_anom'+climstr+'obs_clim_nodiff.png'
    # fig_nodiff.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    # fname = 'plots/CCS_ecmf_2022_anom'+climstr+'DDT_clim.png'
    # fig_ddt.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    fname = 'plots/CCS_ecmf_2022_anom'+climstr+'obs_variance.png'
    fig_var.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    fname = 'plots/CCS_ecmf_2022_anom'+climstr+'obs_varianceRatio.png'
    fig_varR.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
else:
    #fname = 'plots/CCS_ecmf_2022_obs_clim_lead0-5.png'
    fname = 'plots/CCS_ecmf_2022_obs_clim.png'
    fig.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    fname = 'plots/CCS_ecmf_2022_obs_clim_nodiff.png'
    fig_nodiff.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')
    fname = 'plots/CCS_ecmf_2022_DDT_clim.png'
    fig_ddt.savefig(fname, dpi=300, format='png',facecolor='white', edgecolor='auto', bbox_inches='tight')