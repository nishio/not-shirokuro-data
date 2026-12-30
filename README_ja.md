# 白黒つけない会議のレバー位置と対話の分析データ

[English](README.md)

## 番組について

「白黒つけない会議」は、サイボウズと pedantic が共同で運営する YouTube の番組（[@not_shirokuro](https://www.youtube.com/@not_shirokuro)、2026年2月開始）。毎回、リモートワークと生産性、画像生成AI、転売など、2つの立場に分かれる問いを出演者が議論する。出演者は、2つの立場のあいだのどこに立つかを画面に映るレバーで示し、議論の途中でも動かす。始めと終わりにも位置を示すので、議論で立場がどう動いたかが見える。いくつかの回では、視聴者のコメントから広聴AIで取り出した意見を[公式サイト](https://cybozu.co.jp/not-shirokuro/)で公開している。

このデータは、公開された動画の画面と字幕からAIで読み取って作った分析データで、番組の公式のデータではない。

## このデータ

第3版 v0.3（2026年12月31日。v0.2 を訂正した。下の「v0.2 からの変更」）。2026年2月11日〜11月28日に公開された84本を対象に、番組画面に映ったレバー位置をAIで読み取り、大きな変化に先行する発言を分類した。動画の公開日とIDで対象を特定できる。各回のURLは episodes.csv にある。[番組](https://www.youtube.com/@not_shirokuro)・[番組側の分析紹介](https://x.com/dangphoto83/status/2129152647043440780)・[研究のねらい](https://x.com/nishio/status/2129163416069963863)

## 使い方

まず data/episodes.csv から1回を選び、その video_id で data/readings.csv を絞る。同じ mark の行を seconds 順に読むと、その回における一人の位置の推移を追える。元動画のURL末尾に &t=秒数s を付けると場面に戻れる。A、B、C等の印はその回の中でだけ有効。数値は画面上の位置で、同じ100が全回で同じ主張を意味するわけではない。

## ファイル（UTF-8 CSV、時刻は動画冒頭からの秒）

- episodes.csv（84本）には動画ID、公開日、題名、元動画URLを収めた。
- readings.csv（8,598行）の1行は1回の画像の読み取り。video_id、seconds、mark がキー。gauge_visible は目盛り表示の有無、value は画面から読んだ0〜100の値。目盛りなしの行は mark が空。value の空欄は欠測で、0は実際の値。映像上部を5秒刻みで調べ、変化の少ない区間から画像を選んで読んだため、行間隔は一定しない。全3,080区間を抽出し、公開表には2,922の動画・時刻の組がある。1,123行の値が空欄。read_by は値の読み方。出演者は値の数字が付いた顔の絵で目盛りの上に出る。digits はその数字が見えたもの、position（553行）は数字が隠れていて顔の位置から読んだもの。値が無い行では空欄。隣り合う記録の間ずっと値が一定だったとは限らない。
- positions.csv（259行）にはマークごとの始値・終値とそれぞれの読み取り時刻を収めた。start は最初の見出しが出た後の最初の有効値（見出しがない場合は原則3分以降）。初期位置50を拾う場合がある。start2 は事後に設けた別定義。開始10分以内に50を離れた各マークの初回離脱時刻を調べ、それらのうち最後の時刻以後で最初の有効値を使う。end は最後の有効値。1回の「開き」は各マークの最大値と最小値の差。
- changes.csv（1,565行）には、5秒間隔の画像が3枚以上続く区間での、マークごとの位置変化を収めた。previous_seconds は比較元の読み取り時刻、seconds は新しい区間の開始時刻、before/after は値、delta は after − before。発言の瞬間や出演者が操作した瞬間の記録とは精度が異なる。
- 変化の絶対値が20以上の1,104行に、AIが直前の字幕を読んで付けた flags がある。先頭が主分類。c 条件・場合分け、o その他の言い分・たとえ、f 事実・データ、a 相手の指摘を認める、e 経験談、s 自分の前提の振り返り、m 語の意味の違い、t その場で試す、x 判定困難または進行。doubtful が1なら目盛りやマークの読み違いの疑いあり、0ならその指摘なし。20未満の変化はこの発言分類の対象外で両列は空欄。発言分類は観察に対する解釈で、因果関係を確定するラベルではない。
- audience.csv は広聴AIのある5回のみ。opinions は取り出した意見の数（人数やコメント数とは異なる）、topical は番組のお題に関する意見数、topical_matched はそのうち番組側のいずれかの論点と対応づけられた数。move_points は番組側の論点にした大きな動きの項目数、move_points_matched は1件以上の視聴者意見と対応した項目数。

## 集計を再現する

Python 3.11以上で python3 scripts/summary.py を実行する（追加パッケージ不要）。

- 大きな変化のうち読み違いの疑いと主分類 x を除く1,037件で、条件・場合分けは208件、事実・データは164件。動かなかった場面には同じ発言分類を付けていない。
- 同じ1,037件のうち、最終値が変化後より変化前の値に近いものは400件。一人に複数の変化がありうる。
- start で終わりの開きが小さい回は66/84、start2 では78/84。番組の初期配置や中央への移動でも開きは変わる。
- 視聴者意見を照合した5回では、大きな動きの56項目中55項目に対応する意見があった。逆に、お題に関する6,630意見のうち番組側の論点に対応したのは3,230件。分母の単位が異なる。

## v0.2 からの変更

v0.2 では、顔の札の数字が隠れているとき値を空欄にしていた。そのため、一部の変化の時刻が遅く付いていた。v0.3 で直した。

- **誤り**：札の数字は、ほかの顔が重なったときや、画像の下の縁で切れたときに読めない。数字が隠れているあいだに出演者が動くと、次に数字が見えた時刻が変化の時刻になり、数分遅れることもあった。隠れているあいだに動いて戻った変化は、表に無かった。この誤りには偏りがある。顔が重なるのは位置が近いときなので、v0.2 では終わりの位置が実際より離れて見えていた。
- **直したこと**：目盛りの上の場所は値ごとに決まっているので、画面が15秒以上変わらない区間で、隠れていた値553を顔の位置から読んだ。505はプログラムで決め、残り48はAI（Claude）が画像を見て決めた。どちらも新しい列 read_by では position で、区別していない。数字が見えていた値は1つも変えていない。15秒より短い区間では、隠れた値は空欄のまま。
- **確かめ**：数字が見えている所で比べると、プログラムが採った値3,797のうち、10以上違うものは0、5違うものは2だった。ほかの324は、プログラムでは決めきれないとして採らなかった。隠れた値のうち同じように決めきれないものが、AIが見た48。新しくなったか直った大きな変化から無作為に選んだ25を、AIが前後の画像と照らし、25とも合っていた。
- **データの変化**：値か変化の行が1つ以上変わった回は80本（下に一覧）。20以上の変化は982から1,104になった。v0.2 と時刻・マーク・前後の値・比較元の時刻が同じ871は flags をそのまま使い、残り233は、これまでと同じ指示とモデルで字幕から分類した。233のうち41は比較元の時刻だけが v0.2 と違い、そのうち8は、変化そのものは同じでも主分類が変わった。視聴者意見の照合は、大きな動きの論点が増えた2回（naLCjAM8R5g、2d9XJKmtJsk）をやり直した。この2回の意見は全部をAIが判定し直したので、topical と topical_matched も少し変わった。
- **結論は変わったか**：向きは変わらないが、終わりの位置は v0.2 で見えていたより近かった。終わりの開きの平均は37.3から34.0になった（小さくなった回14、大きくなった回0）。始めの開きの平均も、start で66.7から63.3、start2 で76.8から78.0に変わった。そのため縮みの平均は、start ではほぼ同じ（29.4から29.3）、start2 では大きくなった（39.6から44.0）。終わりの開きが小さい回は、start で66/84（v0.2 は66/84）、start2 で78/84（v0.2 は75/84）。最終値が変化前に近いものは400/1,037（0.39。v0.2 は346/927、0.37）。多い分類はo（その他の言い分・たとえ）0.24とc（条件・場合分け）0.20（v0.2 は0.23と0.19）。

<details><summary>値を直した回（80本）</summary>

1ZJqicCtaAY, 1lpxh1uvgV0, 2-1ljbJbIKU, 23ZGxgnq8mg, 2DV-l5d1pLE, 2Io9zxhg05U, 2d9XJKmtJsk, 3Tc7AJdOgXs, 503REWXXMeI, 5jXjwmlYuZk, 6JwO2tROvwo, 6RU3rUXA5eI, 6_LCHOqAPFw, 7ggUrv-36cw, 8yqJGfuaPDs, 9-Yi1zv6RFw, 9RL4iPDPg9E, A8YADxxPV5U, C7txMZ2uUg4, ELeVoWXqF-s, EqY5yRTSb84, HtyfN7nYc40, JSt0SXjA1-A, KGNnyO7Ge5M, L66YomP7WOk, LbSnS-1e65Y, LjRdlaNJ9M4, NqgrG8y98l8, OE1LZjKNC2s, Ob1vFkJ6K-g, P0E394LY1ZE, PQJmJdInH_U, PWgOfJqqdNo, Pa5l86yNaa8, PcJenAW725o, Qh7ytrBwMio, W9Gjf1OPvg8, WYTyLNwG9hA, XvTL9Znb5PU, Y3SAvn9m7Kk, YWxskyXizYY, YtiYsLSYsyI, ZNZaEmF6NNo, ZTk33qUo2JQ, _YiCWiB20jA, _mzjiD7hHSg, akkVO9ZWL2c, eLJYB6jtMsE, eP7nnxAvc_0, emVzXtidExA, f4FBNDe1Hv4, fngQdtYfVuQ, g6HwKxp6A58, gBNKmNZGCPw, goTPtTXUu6Y, hGdbIzNsDw8, h_vAfbIs-7w, iENVIgPZH8E, jGuajhMdnIc, jR5ncwrKuJI, jsK71jdjACE, kW5jueyrzT8, lH9uWNfdIFM, lzSgAWKQS24, m7mFxSXkzuU, nOBCA0XUniA, nXqiIEVFaPk, naLCjAM8R5g, ovd3H18nK7U, pL10TfOpDXk, prGHQG4gKns, qrCB6PkC5fI, rfHAhinTSPk, syyGK2QLdXY, t5p5cO4DbGM, tqGniIWLnss, ucXNoD0vMBg, vvbWJ5IXNIs, wEBrSZey_mc, zPKUJziw23k

</details>

## v0.1 からの変更

v0.1（2026年12月7日）のレバー位置の読み取りには時刻の誤りがあり、v0.2（2026年12月21日）で直した。この節の数は v0.2 のもの。

- **誤り**：変化の少ない区間は、それぞれ1枚の画像から読んだ。多くの区間では、その画像に60秒ごとの画面全体のフレームを使った。このフレームは60秒の区切りの始めの時刻の画面だと見なしていた。実際には ffmpeg の fps フィルタが各フレームを区切りの真ん中に置くため、約27秒後の画面だった。フレームの時刻と見なした時刻から約27秒たたないうちに区間が終わる場合は、次の区間の画面の値を読んでいた。
- **直したこと**：自分の区間の外の画面を読んでいた読み取りは75回で241。86は同じ画面の別の読み取りの値を使い、142は正しい画面をAI（Claude）が読み直した。13は見出しだけが違い、値はそのまま。時刻が分かったことで、欠測だった値を18か所埋めた。
- **データの変化**：値か変化の行が1つ以上変わった回は74本（下に一覧）。20以上の変化は936から982になった。v0.1 と同じもの（時刻・マーク・前後の値・比較元の時刻が同じ）761 は flags をそのまま使った。残り221は、正しい時刻の字幕を、v0.1 と同じ指示とモデルで分類し直した。視聴者意見の照合は、大きな動きの論点が変わった2回（naLCjAM8R5g、2d9XJKmtJsk）をやり直し、ほかの3回は v0.1 の照合を使った。
- **結論は変わったか**：変わらない。「集計を再現する」の数は、終わりの開きが小さい回が 65/84・74/84 から 66/84・75/84、最終値が変化前に近いものが 328/866（0.38）から 346/927（0.37）になった。分類した大きな変化に占める c（条件・場合分け）は 0.21 から 0.19 になり、c と o が多い2つであることは同じ。時刻だけが動いた変化では、分類し直した主分類が前と同じだったのは102のうち45にとどまる。分類は字幕のどこを読むかで変わるので、1件ずつの分類は慎重に読んでほしい。

<details><summary>値を直した回（74本）</summary>

1ZJqicCtaAY, 1lpxh1uvgV0, 2-1ljbJbIKU, 23ZGxgnq8mg, 24j92inathQ, 2DV-l5d1pLE, 2Io9zxhg05U, 2d9XJKmtJsk, 3Tc7AJdOgXs, 503REWXXMeI, 5jXjwmlYuZk, 6JwO2tROvwo, 6T5V1NEWO4Q, 6_LCHOqAPFw, 7ggUrv-36cw, 8yqJGfuaPDs, 9-Yi1zv6RFw, 9RL4iPDPg9E, A8YADxxPV5U, C7txMZ2uUg4, ELeVoWXqF-s, EqY5yRTSb84, JSt0SXjA1-A, KGNnyO7Ge5M, L66YomP7WOk, NqgrG8y98l8, OE1LZjKNC2s, Ob1vFkJ6K-g, P0E394LY1ZE, PQJmJdInH_U, PWgOfJqqdNo, PcJenAW725o, Qh7ytrBwMio, W9Gjf1OPvg8, WYTyLNwG9hA, XvTL9Znb5PU, Y3SAvn9m7Kk, YWxskyXizYY, YtiYsLSYsyI, ZNZaEmF6NNo, _YiCWiB20jA, _mzjiD7hHSg, akkVO9ZWL2c, eLJYB6jtMsE, eP7nnxAvc_0, emVzXtidExA, f4FBNDe1Hv4, fngQdtYfVuQ, g6HwKxp6A58, gBNKmNZGCPw, goTPtTXUu6Y, hGdbIzNsDw8, h_vAfbIs-7w, jGuajhMdnIc, jR5ncwrKuJI, jsK71jdjACE, kW5jueyrzT8, lH9uWNfdIFM, lzSgAWKQS24, m7mFxSXkzuU, nOBCA0XUniA, nXqiIEVFaPk, naLCjAM8R5g, ovd3H18nK7U, pL10TfOpDXk, qrCB6PkC5fI, syyGK2QLdXY, t3g8JseIgPU, tqGniIWLnss, ucXNoD0vMBg, vvbWJ5IXNIs, wEBrSZey_mc, ygCX8UtTnXo, zPKUJziw23k

</details>

## 次回の更新

動画IDをキーに追加する。チャンネルの動画ID一覧を1行1件で用意し、python3 scripts/new_videos.py < channel-ids.txt で未収録URLを抽出できる。yt-dlpを使用する場合は yt-dlp --flat-playlist --print id 'https://www.youtube.com/@not_shirokuro/videos' で一覧を取得できる。未収録の動画は対象回か確認し、同じ分析を実施する。編集済み・再公開の動画を同一回とみなすかは元動画を確認する。

分析のTSVを更新した後、python3 scripts/export.py 分析ディレクトリ 新しい出力ディレクトリ で公開列を抽出する。入力は episodes.tsv、lever/動画ID.tsv、lever/positions.tsv、lever/moves.tsv、lever/moves_read.tsv、lever/fixes.tsv（位置から読んだ値の一覧。無くてもよい）、followup/task2/{clusters,points_hits}.tsv。書き出し先には新しいディレクトリを指定する。前版と既存の動画ID・数値を比較し、訂正があれば対象回と変更理由を記録して版を上げる。視聴者意見の分析がない新規回にゼロ件の行は足さない。

## ライセンス

分析データ・スクリプト・説明は CC BY 4.0（`LICENSE`）。映像・画像・字幕・回の題名・視聴者コメントの本文は提供元のもので、元動画など提供元を参照。
