# -*- coding: utf-8 -*-
#
# Copyright (c) 2018-2026, Shigemi ISHIDA
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in the
#    documentation and/or other materials provided with the distribution.
# 3. Neither the name of the Institute nor the names of its contributors
#    may be used to endorse or promote products derived from this software
#    without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE INSTITUTE AND CONTRIBUTORS ``AS IS'' AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED.  IN NO EVENT SHALL THE INSTITUTE OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS
# OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
# HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
# OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
# SUCH DAMAGE.
#

import warnings
import os
import numpy as np
import scipy.optimize as sopt
import matplotlib.pyplot as plt

#======================================================================
class Detect():
    def __init__(self, soundmap, window=2.0, D=0.5, L=2.0, trials=50, win_rate=[0.85, 0.60], fit_thresh=[0.25, 0.1]):
        self.soundmap   = soundmap        # matrix with two columns of time and sound_delay_time
        self.window     = window          # time window for detection
        self.D          = D               # mic separation
        self.L          = L               # distance between road and the mic
        self.trials     = trials          # number of RANSAC trials
        self.fwin_rate  = win_rate[0]     # rate to max delay for fitting window size in second fitting
        self.dwin_rate  = win_rate[1]     # rate to max delay for detection window size to finalize detection
        self.fit_coarse = fit_thresh[0]   # distance to data points that are used in final fitting (coarse)
        self.fit_fine   = fit_thresh[1]   # distance to data points that are used in final fitting (fine)

        if self.dwin_rate > self.fwin_rate:
            warnings.warn("Detection window rate overrange. Use fitting window rate.\n")
            self.dwin_rate = self.fwin_rate

        self.c          = 340.0               # sound speed in air
        self.model      = self.model_func     # fitting model function
        self.num_samp   = 2                   # number of random sampling in RANSAC
        self.soundmap_step = 128/48e3         # time step of soundmap data

        # drop useless data
        max_delay = (self.D / self.c) * 1.2 * 1e3
        self.soundmap = self.soundmap[self.soundmap[:,1] > -max_delay,:]

        # calculate max time (truncate the end of data)
        self.max_start = self.soundmap[-1,0] - self.window

        # minimum time step in data
        time_step = np.diff(soundmap[:,0])
        time_step = np.min(time_step[time_step > 0])

        # fitting and detection window size base
        #   fitting and detection window size is dependent on vehicle speed
        self.fwin_base = np.sqrt(self.L**2/2/(1-self.fwin_rate) + self.D**2/4)
        self.dwin_base = np.sqrt(self.L**2/2/(1-self.dwin_rate) + self.D**2/4)

        # CUI for plotting
        plt.switch_backend("agg")

        return

    #--------------------------------------------------
    def __del__(self):
        return

    #--------------------------------------------------
    def detect(self, start, plotfile=None):
        # check time range
        if start > self.max_start:
            return None

        # first fitting
        opt = self.first_fitting(start)
        if opt is None:
            return None
        # final fitting
        opt = self.final_fitting(opt)
        if opt is None:
            return None

        # skip when t0 is out of first-step detection window
        if (opt[1] < start) or (opt[1] > start+self.window):
            return None

        #--------------------------------------------------
        # fitting completed, finalize detection
        #--------------------------------------------------

        # extract points close to an estimated curve
        fit_win, det_win, pt_in, pt_out, target_in = self.extract_close_pts(opt)[:5]

        # typical number of points
        typnum_in  = 2*det_win / self.soundmap_step
        typnum_out = 2*(fit_win-det_win) / self.soundmap_step

        # calculate rate of close points
        in_rate  = len(pt_in)  / typnum_in
        if len(target_in) > 0:
            in_prate  = len(pt_in) / len(target_in)
        else:
            return None

        # final decision
        detect = False
        if (pt_in.shape[0] > 30) and (in_prate >= 40e-2):
            detect = True

        # plot
        if plotfile is not None:
            self.plotting(plotfile, start, opt, np.concatenate((pt_in, pt_out)), detect)

        return {'v':        opt[0],
                't0':       opt[1],
                'detect':   detect,
                'fit_win':  fit_win,
                'det_win':  det_win,
                'in_rate':  in_rate,
                'in_prate': in_prate,
                'pt_in':    pt_in,
                'pt_out':   pt_out,
                }

    #--------------------------------------------------
    def first_fitting(self, start):
        # extract points in a window
        target = self.soundmap[(self.soundmap[:,0] >= start) & (self.soundmap[:,0] < start+self.window),:]

        # insufficient point extraction is fitting failure
        if target.shape[0] < self.num_samp:
            return None

        # random sampling for self.trials times
        rand_idx = np.random.randint(0,target.shape[0],self.trials*self.num_samp)
        rand_samples = target[rand_idx,:]
        # group every self.num_samp
        rand_samples = rand_samples.reshape(-1,self.num_samp,2)

        opts = np.array([self.fit(rand_samples[i,:,:], start+self.window/2) for i in range(self.trials)])
        # drop invalid data
        opts = opts[~np.isnan(opts[:,0]),:]
        if len(opts) == 0:
            return None

        # calculate points on the curve
        curve_points = self.model(target[:,0], opts) * 1e3

        # calculate Euclidean distance between curve and data points
        diff = curve_points - np.tile(target[:,1], (opts.shape[0],1))
        # find the best one
        best = np.argmin(np.sum(diff**2, axis=1))

        return opts[best]

    #--------------------------------------------------
    def final_fitting(self, opt):
        # window size is calculated based on vehicle speed
        fit_win = self.fwin_base / np.abs(opt[0])
        # extract points in a window centered at t0
        target = self.soundmap[(self.soundmap[:,0] >= opt[1] - fit_win) & (self.soundmap[:,0] < opt[1] + fit_win),:]

        # calculate points on the estimated curve
        curve_points = self.model(target[:,0], opt) * 1e3
        # calculate distance between the points and the curve
        diff = curve_points - target[:,1]

        # final fitting with points near the initially estimated curve
        sub_opt_points = target[(np.abs(diff) < self.fit_coarse),:]
        opt = self.fit(sub_opt_points, opt[1])

        return opt

    #--------------------------------------------------
    def extract_close_pts(self, opt, soundmap=None):
        if soundmap is None:
            soundmap = self.soundmap

        # detection window
        fit_win = self.fwin_base / np.abs(opt[0])
        det_win = self.dwin_base / np.abs(opt[0])
        # extract in-window and out-window data points
        target = (soundmap[:,0] >= opt[1] - fit_win) & (soundmap[:,0] < opt[1] + fit_win)
        target_in  = (soundmap[:,0] >= opt[1] - det_win) & (soundmap[:,0] <= opt[1] + det_win)
        target_out = target ^ target_in

        target = np.nonzero(target)[0]
        target_in = np.nonzero(target_in)[0]
        target_out = np.nonzero(target_out)[0]

        # calculate points on the estimated curve
        curve_in  = self.model(soundmap[target_in,0], opt) * 1e3
        curve_out = self.model(soundmap[target_out,0], opt) * 1e3

        # calculate distance
        dist_in  = np.abs(curve_in  - soundmap[target_in,1])
        dist_out = np.abs(curve_out - soundmap[target_out,1])
        pt_in  = target_in[dist_in < self.fit_coarse]
        pt_out = target_out[dist_out < self.fit_fine]

        return fit_win, det_win, pt_in, pt_out, target_in, target_out, target

    #--------------------------------------------------
    def plotting(self, plotfile, start, opt, close_pts, detect=True, orig_soundmap=None):
        if orig_soundmap is None:
            orig_soundmap = self.soundmap

        # plot xrange
        fit_win = self.fwin_base / np.abs(opt[0])
        det_win = self.dwin_base / np.abs(opt[0])
        xlim = [np.min([start, opt[1]-fit_win]), np.max([start+2, opt[1]+fit_win])]

        target = (orig_soundmap[:,0] >= xlim[0]) & (orig_soundmap[:,0] < xlim[1])
        curve_points = self.model(orig_soundmap[target,0], opt) * 1e3

        fig = plt.figure()
        #------------------------------
        if os.path.splitext(plotfile)[1] == ".eps":
            plt.rcParams['font.family'] = 'Times New Roman' # 全体のフォント
            plt.rcParams['font.size'] = 18                  # フォントサイズ
            plt.rcParams['axes.linewidth'] = 1              # 軸の太さ
            # EPS出力のためのおまじない
            plt.rcParams['ps.useafm'] = True
            plt.rcParams['pdf.use14corefonts'] = True
            plt.rcParams['text.usetex'] = True
        #------------------------------
        plt.xlim(xlim)
        plt.ylim([-1.55,1.55])
        plt.xlabel("Time [s]")
        plt.ylabel("Sound Delay [ms]")
        plt.plot(orig_soundmap[target,0], orig_soundmap[target,1], 'o')
        if detect:
            plt.plot(self.soundmap[close_pts,0], self.soundmap[close_pts,1], 'r.')
        else:
            plt.plot(self.soundmap[close_pts,0], self.soundmap[close_pts,1], 'y.')
        plt.plot(orig_soundmap[target,0], curve_points, '-')
        if os.path.splitext(plotfile)[1] != ".eps":
            plt.vlines(opt[1] - det_win, -1.55, 1.55, colors='k', linestyles='dashed')
            plt.vlines(opt[1] + det_win, -1.55, 1.55, colors='k', linestyles='dashed')
        plt.savefig(plotfile, bbox_inches='tight')
        plt.close()

        return True

    #--------------------------------------------------
    def fit(self, points, time_shift):
        # estimate soundmap model
        try:
            # when an identical point is sampled for multiple times in RANSAC,
            # exception occurs
            opt, ier = sopt.leastsq(self.residual_func,
                                    np.array([0.1, time_shift]),
                                    args=(points[:,0], points[:,1])
                                    )
        except:
            return np.array([np.nan]*2)

        if not ier in [1,2,3,4]:
            return np.array([np.nan]*2)

        return opt

    #--------------------------------------------------
    def model_func(self, t, param):
        if len(param.shape) == 1:
            v  = param[0]
            t0 = param[1]
            return ( np.sqrt( (v*(t-t0) + self.D/2)**2 + self.L**2 )
                        - np.sqrt( (v*(t-t0) - self.D/2)**2 + self.L**2 ) ) / self.c

        v  = param[:,0]
        t0 = param[:,1]
        vt = (np.tile(t, [len(v), 1]) - np.tile(t0, [len(t), 1]).T) * np.tile(v, [len(t), 1]).T
        return ( np.sqrt((vt+self.D/2)**2 + self.L**2)
                - np.sqrt((vt-self.D/2)**2 + self.L**2) ) / self.c

    #--------------------------------------------------
    def residual_func(self, param, x, y):
        return y - self.model(x, param)*1e3
