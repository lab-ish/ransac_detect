# -*- coding: utf-8 -*-
#
# Copyright (c) 2018, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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
                    default="ransac_fit_results.csv",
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
    return ap

#======================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load sound map data
    soundmap = np.loadtxt(args.infile, usecols=[1,3])

    r = ransac.Ransac(soundmap, window=args.window, trials=args.trials)

    if args.plot is not None:
        r.plot_base = args.plot

    opts = [r.ransac(s) for s in np.arange(0, r.soundmap[-1,0], args.step)]
    # 推定失敗（=推定結果がNone）を除去
    opts = [x for x in opts if x]
    opts_df = pd.DataFrame(opts, columns=["opt", "close_dist", "num_close_points", "num_targets", "start"])
    # startはindexに設定
    opts_df.index = opts_df.start
    # vとt0を分離
    opts_df['v'] = opts_df.opt.apply(lambda r: r[0])
    opts_df['t0'] = opts_df.opt.apply(lambda r: r[1])
    # 不要となった列を削除
    opts_df.drop(columns=['opt', 'start'], inplace=True)

    with open(args.outfile, "w") as f:
        f.write("#")
        opts_df.to_csv(f,
                       sep=",",
                       index=True,
                       na_rep='-',
                       )
