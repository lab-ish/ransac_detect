# -*- coding: utf-8 -*-

# 出力先ディレクトリ
outdir = "/Volumes/ramdisk/result"

# 入力soundmapファイル
infile = "../data/MAH00092.dat"

# 検出クラスのファイル名
det_class = "det_ransac.py"
# det_class = "det_saved.py"

# plot出力する？
#   True:   デフォルトファイル名 (例: outdir + '/20190124_1855_33.0.png')
#   False:  出力しない
#   文字列: その文字列をファイル名のベースとする（パスも含めること）
plot = True

# 初期検出windowサイズ
window = 2.0

# 最終fitting windowを決めるためのsound delay割合
#   max sound delay (D/c) に対してこの倍率のsound delayになるところを
#   速度vから近似計算してfittingのwindowにする
fit_win_rate = 0.85

# 検出判定windowを決めるためのsound delay割合
#   fitting時の中心部の判定にも利用する
det_win_rate = 0.60

# 範囲指定
#   None:   なし
#   [start, end]
limit = [30.0, 35.0]

# 検出windowの移動幅
step = 0.2

# fitting時に許容する距離誤差
#   中心部で許容する誤差
fit_coarse = 0.25
#   端部で許容する誤差
fit_fine = 0.1

# RANSACのサンプリング回数
trials = 50

# マイク間距離Dとマイク・道路間距離L
D = 0.5
L = 2.0
