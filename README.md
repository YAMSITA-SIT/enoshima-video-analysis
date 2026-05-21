

■江の島YouTube動画のデータ分析プログラム

 コンセプト

YouTube上に投稿された江の島関連動画のデータを分析し、
「どのような動画が再生されやすいのか」を可視化するデータ分析システム。

動画タイトル・内容・特徴・動画時間・投稿日などをもとに分析を行い、
キーワードごとの再生傾向や、ターゲット層の推定を自動で行う。

概要

Excelにまとめた江の島関連動画のデータを読み込み、以下の分析を自動で実行する。

- キーワード別の動画本数分析
- キーワード別の平均再生回数分析
- 動画時間と再生回数の関係分析
- 投稿日と再生回数の関係分析
- 上位5動画の共通点分析
- 想定ターゲット分析

使用技術

- Python
- pandas
- matplotlib
- openpyxl



工夫した点

「絶景」「グルメ」「デート」などのキーワード分類を自動化
動画時間を複数形式（5:30、5分30秒など）に対応して変換
キーワードごとの再生傾向をグラフで可視化
上位動画の共通点を分析可能
動画内容からターゲット層を推定



デモ動画



https://github.com/user-attachments/assets/215762f6-f6e1-4927-92a4-c172770d9936





出力されるファイル


keyword_frequency.png  、、、、、、キーワード別動画本数 
keyword_average_views.png 、、、、 キーワード別平均再生回数 
duration_vs_views.png 、、、、、、、動画時間と再生回数の関係 
date_vs_views.png 、、、、、、、、、投稿日と再生回数の関係 
top5_keyword_frequency.png 、、、 上位5動画の共通点 
target_analysis.png、、、、、、、、 ターゲット分析 
|analysis_result.xlsx 、、、、、、、分析結果まとめ 

動作環境

- Python 3.x
- Google Chrome
- Microsoft Edge
- Windows 10 / 11

****
