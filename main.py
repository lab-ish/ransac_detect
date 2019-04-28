# -*- coding: utf-8 -*-
#
# Copyright (c) 2018-2019, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import pandas as pd

import ransac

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
                    help="Plot output filename base",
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
    ap.add_argument("-l", "--limit", action="store",
                    type=str,
                    default=None,
                    help="Limit range of analysis by time as \"[start:end]\" or \"start\"",
                    )
    return ap

#======================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load sound map data
    soundmap = np.loadtxt(args.infile, usecols=[1,3])

    r = ransac.Ransac(soundmap, window=args.window, trials=args.trials)

    start = 0.
    end = r.soundmap[-1,0]
    if args.limit is not None:
        limit = args.limit.replace("[", "").replace("]", "")
        rng = limit.split(":")
        if len(rng) <= 1:
            start = float(rng[0])
            end   = start + args.step/2
        else:
            start = float(rng[0])
            end   = float(rng[1])

    if args.plot is not None:
        r.plot_base = args.plot

    # labels for columns in opts
    labels = ['#start', 'v', 't0', 'detect', 'fit_win', 'det_win', 'in_rate', 'in_prate', 'in_num']
    opts = np.empty([int(np.ceil((end-start)/args.step)), len(labels)])
    opts[:,0] = np.arange(start, end, args.step)
    for cnt in range(opts.shape[0]):
        o = r.ransac(opts[cnt,0])
        if o is not None:
            opts[cnt,1:] = o
            #--------------------------------------------------
            # plot
            if o[2]:
                r.plotting(opts[cnt,0], o[:2], 'pos_')
            else:
                r.plotting(opts[cnt,0], o[:2], 'neg_')
        else:
            opts[cnt,1:] = np.nan

    # drop nans
    opts = opts[~np.isnan(opts[:,1]),:]

    if args.outfile is not None:
        fmt = ["%.2f"]
        fmt.extend(["%.4f"]*(len(labels)-1))
        with open(args.outfile, "w") as f:
            f.write("\t".join(labels) + "\n")
            np.savetxt(f,
                       opts,
                       delimiter="\t",
                       fmt=fmt,
                       )
