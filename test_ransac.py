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

import numpy as np
import pandas as pd

import det_ransac

#======================================================================
# 引数処理
def arg_parser():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("infile", type=str, action="store",
                    help="infile",
                    )
    ap.add_argument("-o", "--outfile", action="store",
                    default=None,
                    help="Output filename",
                    )
    ap.add_argument("-p", "--plot", action="store",
                    type=str,
                    default=None,
                    help="Plot output filename",
                    )
    ap.add_argument("-s", "--step", action="store",
                    type=float,
                    default=0.2,
                    help="Time window shift step",
                    )
    ap.add_argument("-t", "--trials", action="store",
                    type=int,
                    default=50,
                    help="Number of trials in RANSAC",
                    )
    ap.add_argument("-w", "--window", action="store",
                    type=float,
                    default=2.0,
                    help="Detection time window",
                    )
    ap.add_argument("-a", "--at", action="store",
                    type=str,
                    default=None,
                    help="analysis start time",
                    )
    return ap

#======================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load sound map data
    soundmap = np.loadtxt(args.infile, usecols=[1,3])

    r = det_ransac.Detect(soundmap, window=args.window, trials=args.trials)

    start = 0.
    if args.at is not None:
        start = float(args.at)

    # labels for columns in opts
    labels = ['v', 't0', 'detect',
              'fit_win',
              'det_win',
              'in_rate',
              'in_prate',
              'in_num',
              ]
    df = pd.DataFrame(columns=labels)
    df.index.name = 'start'
    o = r.detect(start, args.plot)
    if o is not None:
        result = {k:v for k,v in o.items() if k in labels}
        result['in_num'] = o['pt_in'].shape[0]
        df = df.append(pd.Series(result, name=start))

    if args.outfile is not None:
        with open(args.outfile, "w") as f:
            f.write("#")
            df.to_csv(f,
                      sep="\t",
                      index=True,
                      na_rep='-',
                      mode='a',
                      float_format='%.4f',
                      )
