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
