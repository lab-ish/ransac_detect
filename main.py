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

import sys
import os
import numpy as np
import pandas as pd
import shutil
import importlib
import datetime

#======================================================================
# handle arguments
def arg_parser():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("-c", "--conffile", type=str, action="store",
                    default="config.py",
                    help="config file (default: config.py)",
                    )
    ap.add_argument("-b", "--base", type=str, action="store",
                    default=None,
                    help="base name for output files",
                    )
    return ap

#----------------------------------------------------------------------
# load class file
def load_class(class_file):
    # add a class-file path into import path
    base_path = os.path.dirname(class_file)
    base_file, base_ext = os.path.splitext(os.path.basename(class_file))
    sys.path.append(base_path)
    base_name = base_file.split("_")[:2]

    return importlib.import_module(base_file)

#======================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # load config
    try:
        config = load_class(args.conffile)
    except ImportError:
        sys.stderr.write('Error: Ignore missing config file "' + args.conffile + '"\n')
        sys.exit(1)

    if not os.path.exists(config.outdir):
        os.makedirs(config.outdir)

    # output filename is generated based on datetime unless specified in config
    now = datetime.datetime.today().strftime("%Y%m%d_%H%M")
    if args.base is None:
        args.base = now
    save_base = config.outdir + "/" + args.base

    print(args.conffile + " saved as " + save_base + "_config.py")

    # copy config for reference
    shutil.copy(args.conffile, save_base + "_config.py")

    #--------------------------------------------------
    # load soundmap data
    soundmap = np.loadtxt(config.infile, usecols=[1,3])

    # load vehicle detection class
    det_class = load_class(config.det_class)
    # and make an instance
    det = det_class.Detect(
        soundmap   = soundmap,
        window     = config.window,
        D          = config.D,
        L          = config.L,
        trials     = config.trials,
        win_rate   = [config.fit_win_rate, config.det_win_rate],
        fit_thresh = [config.fit_coarse, config.fit_fine],
        )

    start = 0.
    end = soundmap[-1,0]
    if config.limit is not None:
        start, end = config.limit

    # dataframe for results
    labels = ['v', 't0', 'detect',
              'fit_win',
              'det_win',
              'in_rate',
              'in_prate',
              'in_num',
              ]
    df = pd.DataFrame(columns=labels)
    df.index.name = 'start'

    # detection
    plotfile = None
    for s in np.arange(start, end, config.step):
        if config.plot:
            plotfile = config.outdir + "/" + args.base
            if type(config.plot) is str:
                plotfile = config.plot
            plotfile +=  "_%.1f.png" % s
        o = det.detect(s, plotfile)
        if o is not None:
            result = {k:v for k,v in o.items() if k in labels}
            result['in_num'] = o['pt_in'].shape[0]
            df = df.append(pd.Series(result, name=s))

    with open(save_base + '_result.tsv', 'w') as f:
        f.write('#')
        df.to_csv(f,
                  sep="\t",
                  index=True,
                  na_rep='-',
                  mode='a',
                  float_format='%.4f',
                  )
