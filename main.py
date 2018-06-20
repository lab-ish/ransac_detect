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

    offset = 385
    opts = r.ransac(offset)
    if opts is not None:
        opt, target, rand_sample, diff, sub_opt_points, close_dist, close_num, points_num = opts
        points = r.model(target[:,0], opt)*1e3
        plt.plot(target[:,0], target[:,1], '.')
        plt.plot(rand_sample[:,0], rand_sample[:,1], 'ro')
        plt.plot(target[:,0], points, '-')
        plt.ylim([-2,2])
        print "close_dist=%f, close_num=%d, close_rate=%f" % (close_dist, close_num, 1.0*close_num/points_num)
        plt.show()
