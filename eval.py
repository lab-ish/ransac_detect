# -*- coding: utf-8 -*-
#
# Copyright (c) 2019, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import pandas as pd

#==========================================================================
class Eval():
    def __init__(self, truth, est, time_thresh=0.6):
        self.truth = truth
        self.est = est
        self.time_thresh = time_thresh

        # add column for detection mark in truth data
        self.truth['detected'] = False

        return

    #----------------------------------------------------------------------
    def summarize(self):
        if not 'detected' in self.est.columns:
            return None

        # true positive
        tp = self.est[self.est.detect & self.est.detected]
        # false negative
        fn = self.truth[~self.truth.detected]
        # false positive
        fp = self.est[self.est.detect & ~self.est.detected]

        return tp, fn, fp

    #----------------------------------------------------------------------
    def eval_detection(self):
        # check if execution is first time
        if 'dir' in self.est.columns:
            return True

        # drop unused columns
        self.est = self.est.drop([
            'start',
            'fit_win',
            'det_win',
            'in_rate',
            'in_prate',
            'in_num',
            ], axis=1)

        # add column for direction
        self.est['dir'] = self.est.apply(lambda x: 'L2R' if x.v >= 0 else 'R2L', axis=1)

        self.est['detected'] = self.est.apply(self.single_eval, axis=1)
        return True

    #----------------------------------------------------------------------
    def single_eval(self, s):
        if not s.detect:
            return False

        # calculate time difference
        timediff = (np.abs(self.truth[(self.truth.dir == s.dir) & ~self.truth.detected].time - s.t0)).sort_values()
        if len(timediff) == 0:
            return False

        # cannot find estimated vehicle in a truth data set
        if timediff.iloc[0] > self.time_thresh:
            return False

        # found
        self.truth.loc[timediff.index[0], 'detected'] = True
        return True

#==========================================================================
# handle arguments
def arg_parser():
    DEF_time_thresh = 0.6
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("truth_file", type=str, action="store",
                    help="ground truth filename",
                    )
    ap.add_argument("est_file", type=str, action="store",
                    help="estimated detection result filename",
                    )
    ap.add_argument("-o", "--output", type=str, action="store",
                    help="output filename",
                    )
    ap.add_argument("-t", "--time_thresh", type=float, action="store",
                    default=DEF_time_thresh,
                    help="max time difference between detected and actual time of an identical vehicle passage (default=%.2f)" % DEF_time_thresh,
                    )
    return ap

#==========================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load ground truth data
    truth = pd.read_csv(args.truth_file, delimiter='\t').rename({'#time': 'time'}, axis=1)
    # load estimated detection results
    est = pd.read_csv(args.est_file, delimiter='\t').rename({'#start': 'start'}, axis=1)

    e = Eval(truth, est, args.time_thresh)
    e.eval_detection()

    evals = e.summarize()
    if evals is not None:
        tp, fn, fp = evals
