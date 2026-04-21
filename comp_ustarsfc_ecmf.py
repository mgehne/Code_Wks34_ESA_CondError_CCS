import xarray as xr
import numpy as np
import tools as tls


modelyear =2022
alldates = tls.get_ecmf_dates(modelyear)

Md = 0.0289652
Mv = 0.018016
R  = 8.31446
T0 = 273.15
L  = 2500000
Rw = 461.52
ps = 6.11

for date in alldates:
    print(date)
    T = tls.read_ecmf_control('t2m', date, modelyear)
    T_ens = tls.read_ecmf_ensemble('t2m', date, modelyear)
    p = tls.read_ecmf_control('msl', date, modelyear)
    p_ens = tls.read_ecmf_ensemble('msl', date, modelyear)
    q = tls.read_ecmf_control_level('q', date, 1000, modelyear)
    q_ens = tls.read_ecmf_ensemble_level('q', date, 1000, modelyear)

#     print('msl pressure min/max:')
#     print(p.min(),p.max()) # in pascals
#     print('T2m min/max:')
#     print(T.min(),T.max()) # in K

    # compute vapor pressure and density
    pv = q*p/(Mv/Md + 0.378*q)
    rho = (p*Md + pv*(Mv-Md))/(R*T)
    
#     try:
#         rho.values = (p*Md + pv*(Mv-Md))/(R*T)
#     except ValueError:
#         rho.values = np.full(rho.shape,np.nan)  
    rho.attrs['units'] = 'kg/m**3'
    rho.attrs['long_name'] = 'air density'
    rho.attrs['standard_name'] = ''

#     print('air density min/max:')
#     print(rho.min(),rho.max()) # in kg/m**3
    
    # read wind stress from file
    taue = tls.read_ecmf_control('ewss', date, modelyear)  # in N s /m**2 
    taue[1::,:,:] = taue[1::,:,:].values - taue[0:-1,:,:].values
    taun = tls.read_ecmf_control('nsss', date, modelyear)
    taun[1::,:,:] = taun[1::,:,:].values - taun[0:-1,:,:].values

    # compute ustar
    ustar =  np.sqrt( np.sqrt(np.square(taue/(24*3600))+np.square(taun/(24*3600)))/rho) # convert tau units to N/m**2
#     print('ustar min/max:')
#     print(ustar.min(),ustar.max()) # in m/s   
        
    ustar.attrs['units'] = 'm/s'
    ustar.attrs['long_name'] = 'friction velocity'
    ustar.attrs['standard_name'] = ''
    ds = xr.Dataset({'ustar':ustar})
    ds.to_netcdf('/data/mgehne/S2S/MAPP/data/ecmf/2022/ustarsfc_daily_ecmf_cf_'+str(date)+'.nc')
    
    # ensemble
    # read wind stress from file
    taue_ens = tls.read_ecmf_ensemble('ewss', date, modelyear)
    taue_ens[1::,:,:,:] = taue_ens[1::,:,:,:].values - taue_ens[0:-1,:,:,:].values
    taun_ens = tls.read_ecmf_ensemble('nsss', date, modelyear)
    taun_ens[1::,:,:,:] = taun_ens[1::,:,:,:].values - taun_ens[0:-1,:,:,:].values
    
    # compute vapor pressure and density
    pv_ens = q_ens*p_ens/(Mv/Md + 0.378*q)
    rho_ens = (p_ens*Md + pv_ens*(Mv-Md))/(R*T_ens)
    # compute ustar
    ustar =  np.sqrt( np.sqrt(np.square(taue_ens/(24*3600))+np.square(taun_ens/(24*3600)))/rho_ens)
#     print('ustar min/max:')
#     print(ustar.min(),ustar.max()) # in m/s   
        
    ustar.attrs['units'] = 'm/s'
    ustar.attrs['long_name'] = 'friction velocity'
    ustar.attrs['standard_name'] = ''
    ds = xr.Dataset({'ustar':ustar})
    ds.to_netcdf('/data/mgehne/S2S/MAPP/data/ecmf/2022/ustarsfc_daily_ecmf_pf_'+str(date)+'.nc')
    
    