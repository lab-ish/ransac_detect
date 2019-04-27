# -*- coding: utf-8 -*-
#
# Copyright (c) 2019, Shigemi ISHIDA
# All rights reserved.
#
# DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.
#

import numpy as np
import copy

from ransac import Ransac

#==========================================================================
class SAVeD(Ransac):

    #----------------------------------------------------------------------
    # restore soundmap data
    def reset(self):
        try:
            self.soundmap = copy.deepcopy(self.soundmap_orig)
        except:
            return False
        return True

    #----------------------------------------------------------------------
    # override ransac with SAVeD
    def ransac(self, start, use_tex=False):
        # store original soundmap data
        if not 'soundmap_orig' in self.__dict__.keys():
            self.soundmap_orig = copy.deepcopy(self.soundmap)

        ret = super(SAVeD, self).ransac(start, use_tex)

        # remove soundmap points close to an estimated curve
        if not np.isnan(ret[0]):
            # detection window
            fit_win = self.fwin_base / np.abs(ret[0])
            det_win = self.dwin_base / np.abs(ret[0])
            # extract in-window and out-window data points
            target = self.soundmap[(self.soundmap[:,0] >= ret[1] - fit_win) & (self.soundmap[:,0] < ret[1] + fit_win),:]
            target_in  = target[(target[:,0] >= ret[1] - det_win) & (target[:,0] <= ret[1] + det_win),:]
            target_out = target[~((target[:,0] >= ret[1] - det_win) & (target[:,0] <= ret[1] + det_win)),:]

            # calculate points on the estimated curve
            curve_in  = self.model(target_in[:,0], ret[:2]) * 1e3
            curve_out = self.model(target_out[:,0], ret[:2]) * 1e3

            # calculate distance
            dist_in  = np.abs(curve_in  - target_in[:,1])
            dist_out = np.abs(curve_out - target_out[:,1])
            pt_in  = target_in[dist_in < self.fit_coarse,:]
            pt_out = target_out[dist_out < self.fit_fine,:]

        return ret

#==========================================================================
if __name__ == '__main__':
    pass
