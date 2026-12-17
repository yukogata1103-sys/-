# ゆぅちゃむの小型株ノート 制作ツール
- thumblib.py : X用サムネ（1200x675）を作る
- shortlib.py : ショート動画（1080x1920, 22.8秒）を作る
- postsMMDD.py / thMMDD.py / makeMMDD.py : 各日の投稿本文・サムネ・動画のスクリプト
出力先は /home/claude/out。作業環境がリセットされたら、このリポジトリを /home/claude/- にcloneし直して使う。

## 2026/12/17〜 動画の新ルール
- 動画は1日2本（Xの投稿は3件のまま）。動画は shortlib2.py の video() で作る（約33秒・8シーン）。
- 最初の1秒で数字と問いをズームで見せる hook()。グラフ bars()、流れ図 flow()、会社カード card()、注意点 caution()。
- 見本：make_v2_sample.py（中央製作所）。
