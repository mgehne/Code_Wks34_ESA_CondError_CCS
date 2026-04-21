import numpy as np
import xarray as xr
import pandas as pd

# --- Configuration ---
var = 'gh500' 
ccsvar = 'sst' #sst or mlotst010
atmvar = 'v10'
condlead = '1d4d'
season = 'MJJ'
seasonmonths = [5, 6, 7]
modelyear = 2022
smoothClim = True
climstr = '_smooth_' if smoothClim else '_'

years = np.arange(modelyear-20, modelyear-2, 1)
path = '/data/mgehne/S2S/MAPP/data/processed/'
sortpath = '/data/mgehne/S2S/MAPP/data/EnsCond/'
pathout = '/data/mgehne/S2S/MAPP/data/Composite/'

if var == 'gh500':
    latMin, latMax, lonMin, lonMax = 20, 60, 190, 230
elif var == 'v10':
    latMin, latMax, lonMin, lonMax = 10, 60, 210, 240

# --- 1. Data Collection (Lazy Loading) ---
lists = {
    'Averif': [], 'Amodel': [], 
    'Averif2': [], 'Amodel2': [], 
    'Overif': [], 'Gverif': [], 'Omodel': [], 
    'Nsort': []
}

print("Scanning files and building Dask graph...")

for year in years:
    try:
        # File paths
        fn_main = f"{path}ModelVerif_anom{climstr}{var}_ecmf_{modelyear}_lat-20-80_lon0-360_{year}.nc"
        fn_atm  = f"{path}ModelVerif_anom{climstr}{atmvar}_ecmf_{modelyear}_lat-20-80_lon0-360_{year}.nc"
        
        lon_ccs = 'lon120-260' if ccsvar == 'mlotst010' else 'lon0-360'
        fn_ccs  = f"{path}ModelVerif_anom{climstr}{ccsvar}_ecmf_{modelyear}_lat-20-80_{lon_ccs}_{year}.nc"
        
        fn_sort = f"{sortpath}Nsort_anom{climstr}{var}_AE_{latMin}-{latMax}_{lonMin}-{lonMax}_ERA5_{condlead}_{year}.nc"

        # Open lazily
        ds_main = xr.open_dataset(fn_main, chunks={'date': 10}).rename({'longitude':'lon','latitude':'lat'})
        ds_atm  = xr.open_dataset(fn_atm, decode_cf=False, chunks={'date': 10}).rename({'longitude':'lon','latitude':'lat'})
        ds_ccs  = xr.open_dataset(fn_ccs, chunks={'date': 10})
        ds_sort = xr.open_dataset(fn_sort, chunks={'date': 10})

        # Standardize time and filter season
        for d in [ds_main, ds_atm, ds_ccs, ds_sort]:
            d['date'] = pd.to_datetime(d.date.values)
        
        m_mask = ds_main.date.dt.month.isin(seasonmonths)
        
        lists['Averif'].append(ds_main['Verif'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Amodel'].append(ds_main['Data'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Averif2'].append(ds_atm['Verif'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Amodel2'].append(ds_atm['Data'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Overif'].append(ds_ccs['Verif_ORAS'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Gverif'].append(ds_ccs['Verif'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Omodel'].append(ds_ccs['Data'].sel(date=m_mask,leadtime=slice(24,1104)))
        lists['Nsort'].append(ds_sort['Nsort'].sel(date=m_mask))

    except FileNotFoundError:
        print(f"File not found for year {year}. Skipping.")
        continue

# Concatenate all years into single Master Arrays
full = {k: xr.concat(v, dim='date') for k, v in lists.items()}
full['Nsort'] = full['Nsort'].astype(int)

# --- 2. Indexing Logic ---
# Calculate Ats for masking
weights = np.cos(np.deg2rad(full['Averif']['lat'].sel(lat=slice(latMin, latMax))))
ats_all = full['Averif'].sel(lat=slice(latMin, latMax), lon=slice(lonMin, lonMax)).weighted(weights).mean(('lat', 'lon'))

is_neg = ats_all.isel(leadtime=0) < 0
is_pos = ats_all.isel(leadtime=0) > 0

# Define subset indices for Good/Bad members
# We use 'rank' as the dimension to select the 3 members per date
good_idx = full['Nsort'].isel(number=slice(0, 3)).rename({'number': 'member_subset'})
bad_idx  = full['Nsort'].isel(number=slice(8, 11)).rename({'number': 'member_subset'})

# --- 3. Vectorized Processing Function ---
print("Processing model variables for Good/Bad ensembles...")
def process_model_vars(model_key, verif_key, suffix_good, suffix_bad):
    model_da = full[model_key]
    verif_da = full[verif_key]
    
    # Selection (Advanced Indexing)
    m_good = model_da.sel(number=good_idx).rename({'member_subset': suffix_good, 'number': 'numberG'})
    m_bad  = model_da.sel(number=bad_idx).rename({'member_subset': suffix_bad, 'number': 'numberB'})
    
    # AE Calculation (Lazy broadcasting)
    ae_good = np.abs(m_good - verif_da)
    ae_bad  = np.abs(m_bad - verif_da)
    
    return m_good, m_bad, ae_good, ae_bad

# Run processing for all three variable suites
AM_good, AM_bad, AM_AE_g, AM_AE_b = process_model_vars('Amodel', 'Averif', 'numberNG', 'numberNB')
AM2_good, AM2_bad, AM2_AE_g, AM2_AE_b = process_model_vars('Amodel2', 'Averif2', 'numberNG', 'numberNB')
M_good, M_bad, M_AE_g, M_AE_b = process_model_vars('Omodel', 'Gverif', 'numberNG', 'numberNB')

print(AM_good)
print(AM_bad)
# --- 4. Export "Large Arrays" ---
print("Exporting large arrays to NetCDF...")
def save_dataset(mask, file_label):
    # Only keep the dates where mask is True
    ds = xr.Dataset({
        # Verifications
        'Averif': full['Averif'].where(mask, drop=True),
        'Averif2': full['Averif2'].where(mask, drop=True),
        'Overif': full['Overif'].where(mask, drop=True),
        'Gverif': full['Gverif'].where(mask, drop=True),
        
        # Model Data
        'AMgood': AM_good.where(mask, drop=True),
        'AMbad': AM_bad.where(mask, drop=True),
        'AM2good': AM2_good.where(mask, drop=True),
        'AM2bad': AM2_bad.where(mask, drop=True),
        'Mgood': M_good.where(mask, drop=True),
        'Mbad': M_bad.where(mask, drop=True),
        
        # Absolute Errors
        'AMAEgood': AM_AE_g.where(mask, drop=True),
        'AMAEbad': AM_AE_b.where(mask, drop=True),
        'AM2AEgood': AM2_AE_g.where(mask, drop=True),
        'AM2AEbad': AM2_AE_b.where(mask, drop=True),
        'MAEgood': M_AE_g.where(mask, drop=True),
        'MAEbad': M_AE_b.where(mask, drop=True)
    })
    
    out_name = f"LargeArray_{var}_{ccsvar}_{file_label}_{season}.nc"
    print(f"Computing and saving {out_name}...")
    ds.to_netcdf(pathout + out_name)

# 1. Save Negative dates
save_dataset(is_neg, "Negative")

# 2. Save Positive dates
save_dataset(is_pos, "Positive")

# 3. Save All dates
save_dataset(xr.DataArray([True]*len(full['Averif'].date), dims='date'), "All")

print("All large arrays saved successfully.")