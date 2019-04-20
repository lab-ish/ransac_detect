# -*- coding: utf-8 -*-
#
# Copyright (c) 2018, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import scipy.optimize as sopt
import matplotlib.pyplot as plt

#======================================================================
class Ransac():
    def __init__(self, soundmap, window=2.0, D=0.5, L=2.0, trials=50, plot_base=None, detect_win=1.0):
        self.soundmap   = soundmap        # matrix with two columns of time and sound_delay_time
        self.window     = window          # time window for detection
        self.D          = D               # mic separation
        self.L          = L               # distance between road and the mic
        self.trials     = trials          # number of RANSAC trials
        self.plot_base  = plot_base       # plot output filename base

        self.c          = 340.0               # sound speed in air
        self.model      = self.model_func     # fitting model function
        self.num_samp   = 2                   # number of random sampling in RANSAC
        self.fit_dist   = 0.2                 # distance to data points that are used in final fitting
        self.close_dist = 0.2                 # distance to data points that are regarded as `close' in final detection process (normally should be equal to fit_dist)
        self.detect_win = detect_win          # detection window size

        # drop useless data
        max_delay = (self.D / self.c) * 1.2 * 1e3
        self.soundmap = self.soundmap[self.soundmap[:,1] > -max_delay,:]

        # calculate max time (truncate the end of data)
        self.max_start = self.soundmap[-1,0] - self.window

        # minimum time step in data
        time_step = np.diff(soundmap[:,0])
        time_step = np.min(time_step[time_step > 0])

        # typical number of data points in time-window, detection-window
        self.typical_dnum = int(self.window / time_step / 5)
        self.typical_det_num = int(self.detect_win / time_step / 10)

        # CUI for plotting
        plt.switch_backend("agg")

        return

    #--------------------------------------------------
    def __del__(self):
        return

    #--------------------------------------------------
    def ransac(self, start, final_fitting=True, use_tex=False):
        # check time range
        if start > self.max_start:
            return None

        time_shift = start + self.window/2
        target = self.soundmap[(self.soundmap[:,0] >= start) & (self.soundmap[:,0] < start+self.window),:]

        # # if the number of data points is insufficient, no need to perform estimation
        # if target.shape[0] < self.typical_dnum:
        #     return None

        # random sampling for self.trials times
        rand_idx = np.random.randint(0,target.shape[0],self.trials*self.num_samp)
        rand_samples = target[rand_idx,:]
        # group every self.num_samp
        rand_samples = rand_samples.reshape(-1,self.num_samp,2)

        opts = np.array([self.fit(rand_samples[i,:,:], time_shift) for i in range(self.trials)])
        # drop invalid data
        opts = opts[~np.isnan(opts[:,0]),:]

        # calculate points on the curve
        if len(opts) > 0:
            curve_points = self.model(target[:,0], opts) * 1e3
        else:
            return None

        # calculate Euclidean distance between curve and data points
        diff = curve_points - np.tile(target[:,1], (opts.shape[0],1))
        # find the best one
        best = np.argmin(np.sum(diff**2, axis=1))

        if final_fitting:
            # final fitting with points near the initially estimated curve
            sub_opt_points = target[(np.abs(diff[best,:]) < self.fit_dist),:]
            opt = self.fit(sub_opt_points, time_shift)
            # return when estimation failed
            if np.isnan(opt[0]):
                return None
            # count the rate of data points close to the estimated curve
            curve_points = self.model(target[:,0], opt) * 1e3
            diff = np.abs(curve_points - target[:,1])
        else:
            opt = opts[best]
            diff = diff[best,:]

        #--------------------------------------------------
        # fitting completed
        #--------------------------------------------------

        # check if t0 is in a window
        if (opt[1] < start) or (opt[1] > start+self.window):
            return None
        # extract points in a detection window
        detect_win_pt = self.soundmap[(self.soundmap[:,0] >= opt[1]-self.detect_win/2) & (self.soundmap[:,0] < opt[1]+self.detect_win/2),:]
        # check if sufficient number of points are included in a detection window
        if detect_win_pt.shape[0] < self.typical_det_num:
            return None
        # calculate points on the curve
        detect_points = self.model(detect_win_pt[:,0], opt) * 1e3
        detect_diff = detect_points - detect_win_pt[:,1]
        detect_dist = np.mean(detect_diff**2)

        # check points close to the curve
        close_points = diff[(diff < self.close_dist)]
        close_dist = np.sqrt(np.mean(close_points**2))
        # # invalid estimation if the estimated curve is too far from data points
        # if close_dist > self.close_dist:
        #     return None

        ext = "png"
        if use_tex:
            ext = "eps"
        if self.plot_base is not None:
            plotfile = self.plot_base + "_%.2f.%s" % (start, ext)
            fig = plt.figure()
            #------------------------------
            if use_tex:
                plt.rcParams['font.family'] = 'Times New Roman' # 全体のフォント
                plt.rcParams['font.size'] = 18                  # フォントサイズ
                plt.rcParams['axes.linewidth'] = 1              # 軸の太さ
                # EPS出力のためのおまじない
                plt.rcParams['ps.useafm'] = True
                plt.rcParams['pdf.use14corefonts'] = True
                plt.rcParams['text.usetex'] = True
            #------------------------------
            plt.xlabel("Time [s]")
            plt.ylabel("Sound Delay [ms]")
            plt.plot(target[:,0], target[:,1], '.')
            plt.plot(target[:,0], curve_points, '-')
            plt.xlim([start, start+self.window])
            plt.ylim([-1.55,1.55])
            plt.savefig(plotfile, bbox_inches='tight')
            plt.close()

        return opt, close_dist, len(close_points), target.shape[0], start, detect_dist, len(detect_points)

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
