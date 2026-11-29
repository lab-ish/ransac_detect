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

import re
import numpy as np
import pandas as pd

import eval

#==========================================================================
class Eval():
    def __init__(self, truth, est, time_thresh=0.6):
        # strip comment mark in column name
        self.truth = self.strip_colname_comment(truth).rename(columns={'time': 't0'})
        self.est = self.strip_colname_comment(est)
        self.time_thresh = time_thresh

        # drop useless rows
        self.est = self.est[self.est.detect]
        # drop unused columns
        self.est = self.est.drop([
            'start',
            'fit_win',
            'det_win',
            'in_rate',
            'in_prate',
            'in_num',
            ], axis=1)

        return

    #----------------------------------------------------------------------
    def strip_colname_comment(self, df):
        # カラム名の最初を補正
        first_col = df.columns[0]
        return df.rename(columns={first_col: re.sub('#[ ]*', '', first_col)})

    #----------------------------------------------------------------------
    def summarize(self):
        self.eval_detection()
        tp = self.est.loc[self.est.detect & self.est.correct]
        fn = self.truth.loc[~self.truth.detect]
        fp = self.est.loc[self.est.detect & ~self.est.correct]
        self.merged = pd.concat([tp, fn, fp], join='inner').sort_values('t0').reset_index(drop=True)
        return self.merged

    #----------------------------------------------------------------------
    def tp(self):
        if self.merged is None:
            return None
        return self.merged.loc[self.merged.detect & self.merged.correct]

    #--------------------------------------------------
    def fn(self):
        if self.merged is None:
            return None
        return self.merged.loc[~self.merged.detect]

    #--------------------------------------------------
    def fp(self):
        if self.merged is None:
            return None
        return self.merged.loc[self.merged.detect & ~self.merged.correct]

    #----------------------------------------------------------------------
    def eval_detection(self):
        # add columns for detection mark, correct detection mark, and vehicle speed in truth data
        self.truth['detect'] = False
        self.truth['correct'] = True
        self.truth['v'] = None
        # add columns for correct detection mark in estimation data
        self.est['correct'] = False

        # add column for direction
        self.est['dir'] = self.est.apply(lambda x: 'L2R' if x.v >= 0 else 'R2L', axis=1)
        # retrieve vehicle type for correct detections
        self.est['type'] = self.est.apply(self.single_eval, axis=1)

        # check if detection is correct based on whether type is available
        self.est.loc[~pd.isnull(self.est.type), 'correct'] = True

        return True

    #----------------------------------------------------------------------
    def single_eval(self, s):
        # calculate time difference
        timediff = (np.abs(self.truth[(self.truth.dir == s.dir) & ~self.truth.detect].t0 - s.t0)).sort_values()
        if len(timediff) == 0:
            return None

        # cannot find estimated vehicle in a truth data set
        if timediff.iloc[0] > self.time_thresh:
            return None

        # found
        self.truth.loc[timediff.index[0], 'detect'] = True
        return self.truth.loc[timediff.index[0], 'type']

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
    truth = pd.read_csv(args.truth_file, delimiter='\t')
    # load estimated detection results
    est = pd.read_csv(args.est_file, delimiter='\t')

    e = eval.Eval(truth, est, args.time_thresh)
    e.summarize()

    if args.output is not None:
        with open(args.output, 'w') as f:
            f.write('#')
            e.merged.to_csv(f,
                            sep='\t',
                            na_rep='-',
                            )
