.. -*- coding: utf-8; -*-

================
 RANSAC車両検出
================

RANSACを使って車両を検出するプロジェクト。

Required Libraries
==================

* numpy
* scipy
* pandas
* matplotlib (for plotting)

Usage
=====

``config_template.py`` をコピーして変更を加えた設定ファイルを作成する。
作成した設定ファイルを ``-c`` オプションの引数として ``main.py`` を実行する。

.. code-block:: bash

   % python3 main.py -c conf.py

オプション引数を省略した場合は ``config.py`` が指定されたたものとする。

実行が完了すると ``config.py`` の ``outdir`` で指定されたディレクトリを出力ディレクトリとして以下が作成される。

* 設定ファイルのコピー（例: ``20181125_1620_config.py``: 日時の付いたファイル名としてコピー）
* 検出結果（例: ``20181125_1620_result.csv``: 検出結果及び検出に関するいくつかの解析結果）

SAVeD (sequential acoustic vehicle detector) を使う場合は ``config.py`` の中で指定すること。

パラメータを振っての実行（Grid Search）
=======================================

パラメータを振って実行する場合には、各パラメータの組み合わせを記述したファイルから設定を生成してからシェルスクリプトで繰り返し実行する。

まず、 ``grid_template.py`` のコピーを編集して各パラメータの組み合わせを記述する。
パラメータの取り得る値をリストとして記述し、パラメータの組み合わせが満たさなければいけない条件を関数 ``constraints( )`` に記述する。
また、 ``IGNORE`` に記述した名前のパラメータはgrid searchの対象からは除外される。
指定しなくても動作はするが、リストなど1つのパラメータが長いものを除外しておくと可読性の高いパラメータ組み合わせtsvファイルを生成できる。
ここでは ``grid.py`` に記述したものとする。

次に、 ``grid_config.py`` を使って設定ファイル群を生成する。
設定ファイル群はデフォルトでは ``conf/`` ディレクトリに作成される。
出力先は ``-c`` オプションで変更できる。

.. code-block:: bash

   % python3 grid_config.py -p params.tsv grid.py

なお、パラメータの組み合わせが何パターンとなるのかは ``-t`` オプションで確認できる。
``-t`` オプションが指定されていれば設定ファイル群は生成されない。

.. code-block:: bash

   % python3 grid_config.py -t grid.py
   96

最後に、パラメータの組み合わせを記述したパラメータ情報ファイルと実行するpythonプログラムファイルを指定して ``grid_exec.sh`` を実行する。

.. code-block:: bash

   % ./grid_exec.sh main.py conf/params.tsv

パラメータ情報ファイルは実行時に日付が付加されてコピーされる（\ ``results/20190130_2230_params.tsv``\ など）。

grid search結果の解析
=====================

grid search結果の解析には ``grid_summary.py`` を用いる。
関数 ``summarize(result)`` を適切に編集し、結果ファイルから得たい情報をdict形式で格納すると、各パラメータとその結果をまとめたDataFrameが生成される。

Copyright, License
==================

Copyright (c) 2018-2019, Shigemi ISHIDA

**DO NOT REDISTRIBUTE THIS PROGRAM NOR A PART OF THIS PROGRAM.**
