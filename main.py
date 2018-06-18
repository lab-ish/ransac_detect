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

    opts = r.ransac(382)
    if opts is not None:
        opt, best, target, rand_sample, diff, sub_opt_points, close_rate = opts
        points = r.model(target[:,0], opt)*1e3
        plt.plot(target[:,0], target[:,1], '.')
        plt.plot(rand_sample[:,0], rand_sample[:,1], 'ro')
        plt.plot(target[:,0], points, '-')
        plt.ylim([-2,2])
        plt.show()
