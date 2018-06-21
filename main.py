# -*- coding: utf-8 -*-
#
# Copyright (c) 2018, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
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
    ap.add_argument("-o", "--output-prefix", action="store",
                    default="ransac_fit",
                    help="Output file prefix",
                    )
    ap.add_argument("offset", type=int, action="store", nargs="*",
                    default=[0],
                    help="Set of offset values for plotting (default: 0)",
                    )
    return ap

#======================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load sound map data
    soundmap = np.loadtxt(args.infile, usecols=[1,3])
    r = ransac.Ransac(soundmap)
    r.trials = 50

    opts = []
    for offset in range(384, 440):
        opts.append(r.ransac(offset))

    target = r.soundmap[(r.soundmap[:,0] >= r.shift*384) & (r.soundmap[:,0] < r.shift*440+r.window),:]
    plt.plot(target[:,0], target[:,1], '.')
    plt.ylim([-2,2])
    for o in opts:
        if o is not None:
            print o[5], o[6]
            if o[5] < 0.1 and o[6] > r.typical_datanum:
                points = r.model(target[:,0], o[0])*1e3
                plt.plot(target[:,0], points, '-')
    plt.show()
