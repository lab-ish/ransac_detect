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

import re
import os
import sys
import importlib
import numpy as np
import pandas as pd

import eval

#==========================================================================
class GridSummary():
    def __init__(self):
        self.param_in = None    # parameter組み合わせ情報のファイル名
        self.param = None       # parameter組み合わせ情報
        self.vars = None        # 変更しているパラメータのリスト
        self.lim_param = None   # 変更しているパラメータのみの情報
        self.config = None      # 0番目のconfigファイル

        return

    #----------------------------------------------------------------------
    def load_grid(self, param_file):
        self.param_in = param_file # parameter組み合わせ情報のファイル名

        # パラメータ情報ファイルを読み込み
        self.param = pd.read_csv(param_file, delimiter='\t')
        # カラム名の最初を補正
        first_col = self.param.columns[0]
        self.param = self.param.rename(columns={first_col: re.sub('#[ ]*', '', first_col)})
        # cntをindexにする
        self.param.index = self.param.cnt
        self.param = self.param.drop(columns='cnt')

        # 変更しているパラメータを抽出
        self.extract_vars()

        return

    #----------------------------------------------------------------------
    def load_config(self, conf_file=None):
        if self.param_in is None:
            return False

        # configが指定されていないときは自動推定
        if conf_file is None:
            # base_nameを取得して、「_param」を除去
            base_path = os.path.dirname(self.param_in)
            base_file, base_ext = os.path.splitext(os.path.basename(self.param_in))
            base_name = "_".join(base_file.split('_')[:-1])
            conf_file = "%s/%s_0_config.py" % (base_path, base_name)

        # configを読み込み
        self.config = self.load_class(conf_file)

        return True

    #----------------------------------------------------------------------
    def extract_vars(self):
        if self.param is None:
            return None

        # parameter組み合わせ情報の全カラム名
        cols = np.array(self.param.columns)
        # 各カラムのパターン数
        col_count = np.array([self.param.groupby(col)[col].unique().count() for col in cols])

        # 変更しているパラメータのみを抽出
        #   ただしconf_fileは除外
        self.vars = cols[(col_count > 1).nonzero()[0]]
        self.vars = self.vars[self.vars != 'conf_file']
        self.lim_param = pd.DataFrame(self.param[self.vars])

        return self.vars

    #----------------------------------------------------------------------
    # クラスファイルを読み込み
    def load_class(self, class_file):
        # classファイルのpathをimport pathに追加
        base_path = os.path.dirname(class_file)
        base_file, base_ext = os.path.splitext(os.path.basename(class_file))
        sys.path.append(base_path)
        base_name = base_file.split("_")[:2]

        return importlib.import_module(base_file)

    #----------------------------------------------------------------------
    # 各gridの結果に対してfuncを適用してlistに格納，indexとともに返却
    def apply_grid(self, func, args=None, postfix=''):
        if self.vars is None:
            return None

        # base_nameを取得して、「_param」を除去
        base_path = os.path.dirname(self.param_in)
        base_file, base_ext = os.path.splitext(os.path.basename(self.param_in))
        base_name = "_".join(base_file.split('_')[:-1])

        ret = []
        index = pd.Series(self.param.index)
        for cnt in index:
            # 各gridの結果ファイルを読み込み
            result_file = "%s/%s_%d_result%s.tsv" % (base_path, base_name, cnt, postfix)
            result = pd.read_csv(result_file, sep='\t')
            # 結果にfuncを適用して結果を格納
            ret.append(func(result, args))

        return ret, index

#==========================================================================
# 引数処理
def arg_parser():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("param_file", type=str, action="store",
                    help="parameter combinations info file",
                    )
    ap.add_argument("truth_file", type=str, action="store",
                    help="ground truth filename",
                    )
    ap.add_argument("-o", "--output", type=str, action="store",
                    help="output filename",
                    )
    return ap

#----------------------------------------------------------------------
def summarize(result, args=None):
    e = eval.Eval(args[0], result)
    e.summarize()
    ret = {}
    ret['tp'] = len(e.tp())
    ret['fn'] = len(e.fn())
    ret['fp'] = len(e.fp())

    return ret

#==========================================================================
if __name__ == '__main__':
    parser = arg_parser()
    args = parser.parse_args()

    # grid searchクラスをインスタンス化
    g = GridSummary()

    # ground truthデータの読み込み
    truth = pd.read_csv(args.truth_file, delimiter='\t')

    # パラメータ情報を読み込み
    g.load_grid(args.param_file)

    # 集計
    ret, index = g.apply_grid(summarize, (truth,))
    ret = pd.DataFrame(ret, index=index)
    # 結果を連結（きちんと一致するもののみを残す）
    g.param = pd.concat([g.param, ret], axis=1, join='inner')

    # precision, recall, f1-score
    g.param['precision'] = g.param.tp / (g.param.tp + g.param.fp)
    g.param['recall']    = g.param.tp / (g.param.tp + g.param.fn)
    g.param['f1_score']  = 2 * g.param.precision * g.param.recall / (g.param.precision + g.param.recall)

    if args.output is None:
        print(g.param)
    else:
        with open(args.output, 'w') as f:
            f.write('#')
            g.param.to_csv(f,
                           sep='\t',
                           na_rep='-',
                           )
