# -*- coding: utf-8 -*-
#
# Copyright (c) 2019, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np

import det_ransac

#==========================================================================
class Detect(det_ransac.Detect):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # store original soundmap data
        self.soundmap_orig = np.array(self.soundmap)
        return

    #----------------------------------------------------------------------
    # restore soundmap data
    def reset(self):
        self.soundmap = np.array(self.soundmap_orig)
        return

    #----------------------------------------------------------------------
    # override ransac with SAVeD
    def detect(self, *args, **kwargs):
        ret = super().detect(*args, **kwargs)

        if ret is None:
            return ret

        # remove soundmap points when a vehicle is detected
        if ret['detect']:
            self.soundmap = np.delete(self.soundmap,
                                      np.concatenate((ret['pt_in'], ret['pt_out'])),
                                      axis=0)

        return ret

    #----------------------------------------------------------------------
    def plotting(self, *args, **kwargs):
        return super().plotting(*args, **kwargs, orig_soundmap=self.soundmap_orig)

#==========================================================================
if __name__ == '__main__':
    pass
