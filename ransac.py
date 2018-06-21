# -*- coding: utf-8 -*-
#
# Copyright (c) 2018, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import scipy.optimize as sopt

#======================================================================
class Ransac():
    def __init__(self, soundmap, window=2.0, shift=0.1, D=0.5, L=2.0, trials=100):
        self.soundmap   = soundmap        # matrix with two columns of time and sound_delay_time
        self.window     = window          # time window for detection
        self.shift      = shift           # time shift for detection
        self.D          = D               # mic separation
        self.L          = L               # distance between road and the mic
        self.trials     = trials          # number of RANSAC trials

        self.c          = 340.0               # sound speed in air
        self.model      = self.model_func     # fitting model function
        self.num_samp   = 2                   # number of random sampling in RANSAC
        self.fit_dist   = 0.2                 # distance to data points that are used in final fitting
        self.close_dist = 0.2                 # distance to data points that are regarded as `close' in final detection process (normally should be equal to fit_dist)

        # drop useless data
        max_delay = (self.D / self.c) * 1.2 * 1e3
        self.soundmap = self.soundmap[self.soundmap[:,1] > -max_delay,:]

        # calculate max offset (truncate the end of data)
        self.max_offset = int((self.soundmap[-1,0] - self.window) / self.shift)

        # minimum time step in data
        self.time_step = np.diff(soundmap[:,0])
        self.time_step = np.min(self.time_step[self.time_step > 0])

        # typical number of data points in time-window
        self.typical_datanum = int(self.window / self.time_step) / 5

        return

    #--------------------------------------------------
    def __del__(self):
        return

    #--------------------------------------------------
    def ransac(self, offset, final_fitting=True):
        # check offset range
        if offset >= self.max_offset:
            return None
        target = self.soundmap[(self.soundmap[:,0] >= self.shift*offset) & (self.soundmap[:,0] < self.shift*offset+self.window),:]
        time_shift = (target[0,0]+target[-1,0])/2

        # if the number of data points is insufficient, no need to perform estimation
        if target.shape[0] < self.typical_datanum:
            return None

        # random sampling for self.trials times
        rand_idx = np.random.randint(0,target.shape[0],self.trials*self.num_samp)
        rand_samples = target[rand_idx,:]
        # group every self.num_samp
        rand_samples = rand_samples.reshape(-1,self.num_samp,2)

        opts = np.array([self.fit(rand_samples[i,:,:], time_shift) for i in range(self.trials)])
        # calculate points on the curve
        curve_points = self.model(target[:,0], opts) * 1e3

        # calculate Euclidean distance between curve and data points
        diff = curve_points - np.tile(target[:,1], (self.trials,1))
        # find the best one
        best = np.argmin(np.sum(diff**2, axis=1))

        if final_fitting:
            # final fitting with points near the initially estimated curve
            sub_opt_points = target[(np.abs(diff[best,:]) < self.fit_dist),:]
            opt = self.fit(sub_opt_points, time_shift)
            # count the rate of data points close to the estimated curve
            curve_points = self.model(target[:,0], opt) * 1e3
            diff = np.abs(curve_points - target[:,1])
        else:
            sub_opt_points = np.array([[None, None]])
            opt = opts[best]
            diff = diff[best,:]

        close_points = diff[(diff < self.close_dist)]
        if len(close_points) < self.typical_datanum:
            return None

        close_dist = np.sqrt(np.mean(close_points**2))
        if close_dist > self.close_dist /2:
            return None

        return opt, target, rand_samples[best], diff, sub_opt_points, close_dist, len(close_points), target.shape[0]

    #--------------------------------------------------
    def fit(self, points, time_shift):
        # estimate soundmap model
        try:
            opt, cov = sopt.leastsq(self.residual_func,
                                    np.array([0.1, time_shift]),
                                        args=(points[:,0], points[:,1])
                                        )
        except:
            return [np.nan]*self.num_samp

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
        vt = (np.tile(t, [self.trials, 1]) - np.tile(t0, [len(t), 1]).T) * np.tile(v, [len(t), 1]).T
        return ( np.sqrt((vt+self.D/2)**2 + self.L**2)
                - np.sqrt((vt-self.D/2)**2 + self.L**2) ) / self.c

    #--------------------------------------------------
    def residual_func(self, param, x, y):
        return y - self.model(x, param)*1e3
