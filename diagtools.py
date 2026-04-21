import numpy as np
import xarray as xr
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from kaleido.scopes.plotly import PlotlyScope

from tropical_diagnostics import CCEWactivity as ccew


def calculate_saturation_specific_humidity(pressure, temperature):
    """
    Calculate Relative Humidity Based on Outdated WMO 1987 adaptation of Goff and Gratch Saturation Vapor Pressure (SVP)
    Units of pressure are [Pa], temperature are [K]
    :param pressure:
    :param temperature:
    :return: saturation_specific_humidity
    """

    t_0 = 273.16
    log10svp = 10.79574 * (1 - t_0 / temperature) - 5.028 * xr.ufuncs.log10(temperature / t_0) + 1.50475 * (
                10 ** -4) * (1 - 10 ** (-8.2969 * (temperature / (t_0 - 1)))) + 0.42873 * (10 ** -3) * (
                           10 ** (4.76955 * ((1 - t_0) / temperature))) + 0.78614 + 2.0

    svp = 10 ** log10svp
    eta = 0.62198  # Ratios of molecular weights of water and dry air
    saturation_specific_humidity = eta * svp / pressure

    return saturation_specific_humidity


def plot_skill_panel(skill, wavenames, labels, plotpath):
    """
    Plot pattern correlation curves as a function of lead time.
    :param skill:
    :type skill:
    :param labels:
    :type labels:
    :return:
    :rtype:
    """

    plttype = "png"
    plotname = plotpath  + "CCEWskill." + plttype

    nwave, nfchr, nlines = skill.shape

    colors = ['black', 'dodgerblue', 'orange', 'orange', 'orange', 'orange', 'orange', 
        'orange', 'orange', 'orange', 'orange', 'orange']
    #colors = ['dodgerblue', 'orange']

    scope = PlotlyScope()
    fig = make_subplots(rows=2, cols=2, shared_yaxes=True, shared_xaxes=True, 
        horizontal_spacing=0.04, vertical_spacing=0.07,
        subplot_titles=('a)    '+wavenames[0], 'b)    '+wavenames[1], 'c)    '+wavenames[2], 'd)    '+wavenames[3]))

    for ll in np.arange(0,nlines):
        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[0,:, ll],
                                 mode='lines',
                                 name=labels[ll], line=dict(color=colors[ll], width=2)),
                      row=1, col=1)
        
        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[1,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=2)),
                      row=1, col=2)

        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[2,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=2)),
                      row=2, col=1)

        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[3,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=2)),
                      row=2, col=2)

    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24,  row=1, col=1)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24,  row=1, col=2)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, title_text='lead time (h)', row=2, col=1)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, title_text='lead time (h)', row=2, col=2)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, title_text='skill correlation', row=1, col=1)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, row=1, col=2)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, title_text='skill correlation', row=2, col=1)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, row=2, col=2)

    #fig.update_layout(title=titlestr + ' ' + latstring, width=900, height=600,
    #                  legend=dict(yanchor="bottom", y=0.01, xanchor="right", x=0.48)
    #                  )
    fig.update_layout(width=1200, height=600, legend=dict(yanchor="bottom", y=0.34, xanchor="right", x=0.99))
    fig.layout.annotations[0].update(x=0.05)
    fig.layout.annotations[2].update(x=0.05)
    fig.layout.annotations[1].update(x=0.55)
    fig.layout.annotations[3].update(x=0.56)

    with open(plotname, "wb") as f:
        f.write(scope.transform(fig, format=plttype))


def plot_skill_act_panel(skill, skill_ci, act, wavenames, labels, plotpath):
    """
    Plot pattern correlation curves as a function of lead time.
    :param skill:
    :type skill:
    :param act: wave activity for a single forecast leadtime
    :param waves: wave names
    :param labels: array of data labels (i.e. era5, imerg, v15, v16)
    :type labels:
    :return:
    :rtype:
    """

    leadtime = act.attrs['leadtime']

    plttype = "png"
    plotname = plotpath  + "CCEW_skill_activity_fh"+str(leadtime)+"." + plttype

    scope = PlotlyScope()
    fig = make_subplots(rows=3, cols=2, row_heights =[0.45, 0.275, 0.275], shared_yaxes=False, shared_xaxes=False, 
        horizontal_spacing=0.04, vertical_spacing=0.09,
        subplot_titles=('a)    '+wavenames[0]+' FH'+str(leadtime), 'b)    '+wavenames[1]+' FH'+str(leadtime), 'c)    '+wavenames[0], 'd)    '+wavenames[1], 'e)    '+wavenames[2], 'f)    '+wavenames[3]))

    linewidth = 4

    # plot activity panels for Kelvin and ER
    nwave, nlines, ntim = act.shape
    timestr = ccew.get_timestr(act['time'])
    x = np.arange(0,ntim,1)

    colors = ['black', 'black', 'dodgerblue', 'orange', 'orange', 'orange', 'orange', 'orange',
        'orange','orange','orange','orange','orange']
    linestyles = ['dash', 'solid', 'solid', 'solid', 'solid', 'solid', 'solid', 'solid', 'solid', 
        'solid', 'solid', 'solid', 'solid']
    
    for ll in np.arange(nlines):
        fig.add_trace(go.Scatter(x=timestr, y=act[0, ll, :].values,
                                mode='lines',
                                name=labels[ll],
                                line=dict(color=colors[ll], dash=linestyles[ll], width=linewidth)),
                                row=1,col=1)

    for ll in np.arange(nlines):
        fig.add_trace(go.Scatter(x=timestr, y=act[1, ll, :].values,
                                mode='lines',
                                showlegend=False,
                                line=dict(color=colors[ll], dash=linestyles[ll], width=linewidth)),
                                row=1,col=2)                            

    fig.update_xaxes(row=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0,30], tick0=0, dtick=5., title_text='activity', row=1, col=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0,30], tick0=0, dtick=5., row=1, col=2, gridcolor='gray', linecolor='black', mirror=True)

    # plot skill panels
    nwave, nfchr, nlines = skill.shape
    colors = ['black', 'dodgerblue', 'orange']
    rgbcolors = ['rgba(0,0,0,0.2)', 'rgba(30,144,255,0.2)', 'rgba(255,165,0,0.2)']


    for ll in np.arange(0,nlines):
        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[0,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=linewidth)),
                      row=2, col=1)
        fig.add_trace(go.Scatter(x=np.append(skill['fchrs'],skill['fchrs'][::-1]), # x, then x reversed
                             y=np.append(skill_ci[0,:, ll, 1],skill_ci[0,::-1, ll, 0]), # upper, then lower reversed
                             fill='toself',
                             fillcolor=rgbcolors[ll],
                             line=dict(color='rgba(255,255,255,0)'),
                             showlegend=False), row=2,col=1)               
        
        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[1,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=linewidth)),
                      row=2, col=2)
        fig.add_trace(go.Scatter(x=np.append(skill['fchrs'],skill['fchrs'][::-1]), # x, then x reversed
                             y=np.append(skill_ci[1,:, ll, 1],skill_ci[1,::-1, ll, 0]), # upper, then lower reversed
                             fill='toself',
                             fillcolor=rgbcolors[ll],
                             line=dict(color='rgba(255,255,255,0)'),
                             showlegend=False), row=2,col=2)              

        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[2,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=linewidth)),
                      row=3, col=1)
        fig.add_trace(go.Scatter(x=np.append(skill['fchrs'],skill['fchrs'][::-1]), # x, then x reversed
                             y=np.append(skill_ci[2,:, ll, 1],skill_ci[2,::-1, ll, 0]), # upper, then lower reversed
                             fill='toself',
                             fillcolor=rgbcolors[ll],
                             line=dict(color='rgba(255,255,255,0)'),
                             showlegend=False), row=3,col=1)              

        fig.add_trace(go.Scatter(x=skill['fchrs'], y=skill[3,:, ll],
                                 mode='lines',
                                 showlegend=False, line=dict(color=colors[ll], width=linewidth)),
                      row=3, col=2)
        fig.add_trace(go.Scatter(x=np.append(skill['fchrs'],skill['fchrs'][::-1]), # x, then x reversed
                             y=np.append(skill_ci[3,:, ll, 1],skill_ci[3,::-1, ll, 0]), # upper, then lower reversed
                             fill='toself',
                             fillcolor=rgbcolors[ll],
                             line=dict(color='rgba(255,255,255,0)'),
                             showlegend=False), row=3,col=2)              

    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, row=2, col=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, row=2, col=2, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, title_text='lead time (h)', row=3, col=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_xaxes(range=[0, np.max(skill['fchrs'])], tick0=0, dtick=24, title_text='lead time (h)', row=3, col=2, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, title_text='skill correlation', row=2, col=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, row=2, col=2, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, title_text='skill correlation', row=3, col=1, gridcolor='gray', linecolor='black', mirror=True)
    fig.update_yaxes(range=[0, 1], tick0=0, dtick=0.1, row=3, col=2, gridcolor='gray', linecolor='black', mirror=True)

    fig.update_layout(plot_bgcolor='white', width=2000, height=1600, 
        legend=dict(yanchor="bottom", y=0.84, xanchor="right", x=0.47), 
        font=dict(size=24, color="black"))
    fig.layout.annotations[0].update(x=0.06)
    fig.layout.annotations[2].update(x=0.04)
    fig.layout.annotations[4].update(x=0.04)
    fig.layout.annotations[1].update(x=0.57)
    fig.layout.annotations[3].update(x=0.55)
    fig.layout.annotations[5].update(x=0.55)

    for i in fig['layout']['annotations']:
        i['font'] = dict(size=24)

    with open(plotname, "wb") as f:
        f.write(scope.transform(fig, format=plttype))



        