# 07 調査の経緯・測定精度・参考リンク

2026 年 11 月〜12 月に Claude との対話で調べた内容の要約。

## 1. 経緯（主な判断）
| 時期 | 判断 | 理由 |
|---|---|---|
| 11/15 | 天気で背景が変わる文字盤を作る。案A（数字多め）と案B（数字少なめ）を比較 | 公式文字盤に欲しいものがない |
| 11/15 | 「活力スコア」を「運動」（中・高強度の活動時間の達成率）に置き換え | 公式文字盤に活力スコアの選択肢がない。活力は心拍だけで計算され発熱でも上がる |
| 11/16 | AI 生成の写真風背景を採用 | iPhone の天気壁紙のような雰囲気 |
| 11/18 | ひとことは天気 1・健康 1、優先順位つき | メッセージが多いとごちゃつく |
| 11/19 | 天気コードに昼夜の区別がないと判明 → 背景を 4 層レイヤーに作り直し（確定） | 「夜なのに太陽」を避ける |
| 12/01–02 | 文字盤で Lua が使えると判明。Band 11 ファームに Lua 5.4・luavgl・dataman を確認、キー 129 個抽出 | 組み合わせ条件・活力スコアなどが扱える可能性 |
| 12/04–07 | Band 11 実機での Lua 文字盤の報告、純コード打包（Windows 不要）、WatchSim を確認 | 開発環境の目処 |
| 12/09 | 実機購入。リポジトリで開発開始 | |

## 2. 測定値の精度（Band 11 は独立検証がまだ少ない）
- **睡眠**：Band 11 Active と Apple Watch の 5 晩比較で、深い睡眠は 5 晩とも Band が約 2 倍。総睡眠時間も −94〜+60 分のずれ。
  Mi Band 5 と睡眠検査（PSG）の比較研究でも深い睡眠を多めに、レム・途中覚醒を少なめに見積もり。
  Band 10 の脳波計比較（Quantified Scientist）では浅い睡眠・レムの一致は約 50%、2 台の間でも食い違い。TechRadar の Band 11 レビュー（12/4）も「睡眠計測は単純」。
- **心拍**：Band 10 は胸ベルト比較で一定ペースの有酸素運動 R≈0.99、筋トレ 0.89–0.92。Band 11 Active のランニングで最大心拍ほぼ一致。
- **歩数**：歴代とも優秀（Mi Band 4 で誤差 0.2%、研究でも良好）。腕を振らない動作は少なめに出る。
- **ストレス**：手首の HRV から推定。気持ちではなく自律神経の緊張を測る。静止時のみ測定。
- **活力スコア / PAI**：心拍のみで計算（PAI 開発元の NTNU も心拍ベースと明記）。発熱・サウナでも上がる。
  加速度も使う指標：Garmin の強度時間（心拍＋歩数）、Apple Watch のエクササイズ（心拍＋動き）。
  PAI の後継は Mia Health の AQ（日本で使えるかは要確認）。

## 3. 技術調査の要点
- 公式ファーム 4.100.179 の解析：vela_resource.bin（romfs）から公式文字盤 6 種＋AOD 2 種を抽出。
  公式文字盤は従来部品のみで Lua は使っていない。vela_ap.bin に Lua ランタイムと dataman キー文字列。
- 快应用（クイックアプリ、Vela の JS アプリ）は Band 11 で健康データを読めない（@system.sensor は Band 9/9 Pro/10/S5 まで、気圧・加速度・方位のみ）。
- Band 11 では文字盤からシステムアプリへジャンプ不可。
- 天気コードは中国式 0–99、昼夜の区別なし。
- Mi Band 6 は Huami 製で OS も形式も別物。技術的な参考にはならない。

## 4. 参考リンク
- ファーム・形式：xaiojie/band11-lab、chiakich/planisphere-watch、AIR-pixel/miband11-watchface-maker、AIR-pixel/miband11-watchface-web
- Lua 文字盤：ljbatwh/number-park-watchface、tiny-paris/miband11-shuffle-player、guomengtao/ev-class-face、m0tral/MiWatchLuaWatchfaces、
  m0tral/EasyFace、GZ-920/MI-Band-WatchFace、starrythm/Openband、Sucharek233/MiBand-DevBox、mhdbaselar/xiaomi-band-development
- シミュレーター・エミュレーター：woyaoxingfua/WatchSim、dargon682/xiaomi-band10-vela-emulator
- インストール：AstroBox（abox.run / astrobox.online）、ptrinh/miband-hack、ddddyyyy/xiaomi-band-ios-watchface-uploader、hunt2121/iosmiface（Band 10 の iOS アプリ）
- キー一覧：4PDA「HyperOS ウェアラブル知識ベース」（showtopic=1120610）
- 天気コード：gist.github.com/iamspark1e/fb45b1fe8fee3da13f6f097e3b2938b7
- 開発ガイド（中国語）：mugyu.cc「小米手环9Pro Vela系统开发指南」（Band 9 Pro の Vela 開発ガイド）
- 精度：mochugaje.com（Band 11 Active レビュー）、PMC10238963（Mi Band 5 と PSG）、Quantified Scientist の Band 10 検証、TechRadar Band 11 レビュー

## 2026-12-09 固定表示版のシミュレーター確認

WatchSim a13a0b8 でオーナーがカプセル形の中央に「OK」を確認。数値指定の白がシミュレーターで黄味を帯びたため、文字色を文字列 `"#ffffff"` に変更した。Lua 5.4 の構文検査に合格。初回と通常モード再読み込み後の出力はともに 212×520、RGB 各成分は全画素で等しく、最大値は255。文字盤ID 836419257。実機への転送および公式文字盤への復帰は未実施。

同日、オーナーが Band 11 標準版で Mi Fitness の健康データ同期、本体での内蔵文字盤の切り替え、iPhone の Mi Fitness からの公式文字盤適用を確認。自作文字盤の転送前に、正常動作時の2通りの切り替えを予行した。
