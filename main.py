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
    ap.add_argument("-d", "--debug", action="store_true",
                    help="Debug mode",
                    )
    ap.add_argument("-o", "--outfile", action="store",
                    default="ransac_fit_results.csv",
                    help="Output filename",
                    )
    ap.add_argument("-s", "--step", action="store",
                    type=float,
                    default=0.2,
                    help="Time window shift step",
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

    r = ransac.Ransac(soundmap, window=1.5, trials=50)
    opts = [r.ransac(s) for s in np.arange(0, r.soundmap[-1,0], args.step)]
    opts_df = pd.DataFrame(opts, columns=["opt", "close_dist", "num_close_points", "num_targets"])
    # vとt0を分離
    opts_df['v'] = opts_df.opt.apply(lambda r: r[0])
    opts_df['t0'] = opts_df.opt.apply(lambda r: r[1])
    opts_df.drop(columns='opt', inplace=True)
    opts_df.index = np.arange(start, end, step)

    with open(args.outfile, "w") as f:
        f.write("#start")
        opts_df.to_csv(f,
                       sep=",",
                       index=True,
                       na_rep='-',
                       )

    # target = r.soundmap[(r.soundmap[:,0] >= start) & (r.soundmap[:,0] < end+r.window),:]
    # plt.plot(target[:,0], target[:,1], '.')
    # plt.ylim([-2,2])
    # for o in opts:
    #     if o is not None:
    #         points = r.model(target[:,0], o[0])*1e3
    #         plt.plot(target[:,0], points, '-')
    # plt.show()
