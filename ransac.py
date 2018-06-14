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
        self.model_deg  = 2                   # model degree of freedom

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
        rand_samples = target[np.random.randint(0,target.shape[0],self.trials*self.model_deg),:]
        # group every self.model_deg
        rand_samples = rand_samples.reshape(-1,self.model_deg,2)

        opts = []
        curve_points = []
        for i in range(self.trials):
            # estimate curve
            opt = self.fit(rand_samples[i,:,:], time_shift)
            # calculate points on the curve
            point = self.model(target[:,0], opt)
            opts.append(opt)
            curve_points.append(point)
        opts = np.array(opts)
        curve_points = np.array(curve_points)

        # calculate Euclidean distance between curve and data points
        diff = curve_points - np.tile(target[:,1], (self.trials,1))
        diff = np.sqrt(np.sum(diff**2, axis=1))
        # find the best one
        best = np.argmin(diff)

        if not final_fitting:
            return target, rand_samples[best], opts[best]
            # return opts[best]

        # final fitting with points near the initially estimated curve

        return target, rand_samples[best], opts[best]

    #--------------------------------------------------
    def fit(self, points, time_shift):
        # estimate soundmap model
        try:
            opt, cov = sopt.leastsq(self.residual_func,
                                    np.array([0, time_shift]),
                                        args=(points[:,0], points[:,1])
                                        )
        except:
            return [np.nan]*self.model_deg

        return opt

    #--------------------------------------------------
    def model_func(self, t, param):
        v  = param[0]
        t0 = param[1]
        return ( np.sqrt( (v*(t-t0) + self.D/2)**2 + self.L**2 )
                     - np.sqrt( (v*(t-t0) - self.D/2)**2 + self.L**2 ) ) / self.c

    #--------------------------------------------------
    def residual_func(self, param, x, y):
        return y - self.model(x, param)
