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

#----------------------------------------------------------------------
# パラメータ情報ファイルへの出力を除外するパラメータ名のリスト
#   IGNOREは問答無用で除外される
IGNORE = ['outdir',
          'infile',
          'plot',
          'limit',
          'D',
          'L',
          ]

# パラメータの制約条件
#   Falseを返すとその組み合わせは採用しない
def constraints(params):
    return True

#----------------------------------------------------------------------
# *** 1つしか値をとらないパラメータもリストとして定義すること

# 出力先ディレクトリ
outdir = ["/Volumes/ramdisk/result"]

# 入力soundmapファイル
infile = ["../data/MAH00092.dat"]

# 検出クラスのファイル名
det_class = ["det_ransac.py", "det_saved.py"]

# plot出力する？
#   True:   デフォルトファイル名 (例: outdir + '/20190124_1855_33.0.png')
#   False:  出力しない
#   文字列: その文字列をファイル名のベースとする（パスも含めること）
plot = [False]

# 初期検出windowサイズ
window = [1.5, 2.0, 2.5]

# 最終fitting windowを決めるためのsound delay割合
#   max sound delay (D/c) に対してこの倍率のsound delayになるところを
#   速度vから近似計算してfittingのwindowにする
fit_win_rate = [0.85, 0.9]

# 検出判定windowを決めるためのsound delay割合
#   fitting時の中心部の判定にも利用する
det_win_rate = [0.60, 0.65]

# 範囲指定
#   None:   なし
#   [start, end]
limit = [[30.0, 35.0]]

# 検出windowの移動幅
step = [0.1, 0.2]

# fitting時に許容する距離誤差
#   中心部で許容する誤差
fit_coarse = [0.25, 0.3]
#   端部で許容する誤差
fit_fine = [0.1]

# RANSACのサンプリング回数
trials = [50]

# マイク間距離Dとマイク・道路間距離L
D = [0.5]
L = [2.0]
