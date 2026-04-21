import numpy as np
import xarray as xr


years = np.arange(2000,2023,1)

Md = 0.0289652
Mv = 0.018016
R  = 8.31446
T0 = 273.15
L  = 2500000
Rw = 461.52
ps = 6.11

for year in years:
    ds = xr.open_dataset('/data/mgehne/era5/1p5/air.2m.1p5.1x.'+str(year)+'.nc')
    T = ds['air']
    ds = xr.open_dataset('/data/mgehne/era5/1p5/pres.sfc.1p5.1x.'+str(year)+'.nc')
    p = ds['pres']
    ds = xr.open_dataset('/data/mgehne/era5/1p5/tdp.2m.1p5.1x.'+str(year)+'.nc')
    Td = ds['tdp']
    
    print('pressure min/max:'+str(p.min())+', '+str( p.max())) # pascals
    print('T min/max:'+str(T.min())+', '+str( T.max())) # Kelvin
    print('Td min/max:'+str(Td.min())+', '+str( Td.max())) # Kelvin

    pv = ps*np.exp(L/Rw*(1/T0 - 1/T))
    rho = (p*Md + pv*(Mv-Md))/(R*T)

    print('density min/max:'+str(rho.min())+', '+str( rho.max())) # kg/m**3

    # read wind stress components, tau units are N/m**2
    ds = xr.open_dataset('/data/mgehne/era5/1p5/upstr.sfc.1p5.1x.'+str(year)+'.nc')
    taue = ds['upstr']
    ds = xr.open_dataset('/data/mgehne/era5/1p5/vpstr.sfc.1p5.1x.'+str(year)+'.nc')
    taun = ds['vpstr']
    
    ustar =  np.sqrt( np.sqrt(np.square(taue)+np.square(taun))/rho) 
    
    print('ustar min/max:'+str(ustar.min())+', '+str( ustar.max())) # m/s

    ustar.attrs['units'] = 'm/s'
    ustar.attrs['long_name'] = 'friction velocity'
    ustar.attrs['standard_name'] = ''
    ds = xr.Dataset({'ustar':ustar})
    ds.to_netcdf('/data/mgehne/era5/1p5/ustar.sfc.1p5.1x.'+str(year)+'.nc')