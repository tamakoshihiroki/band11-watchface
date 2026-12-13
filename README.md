# 健康の増進と空模様の文字盤 | Xiaomi Smart Band 11

Xiaomi Smart Band 11向けの文字盤を作りました。

## 文字盤のサンプル

**晴れた日の昼・夕方・夜**

<p align="center">
  <img src="docs/band11-gallery/day.png" width="30%" alt="晴れた昼。10時09分、18℃。日焼け止めを">
  <img src="docs/band11-gallery/dusk.png" width="30%" alt="晴れた夕方。16時22分、14℃">
  <img src="docs/band11-gallery/night.png" width="30%" alt="晴れた夜。21時38分、9℃。早めに寝よう">
</p>

**薄曇り・曇り・霧**

<p align="center">
  <img src="docs/band11-gallery/sunset.png" width="30%" alt="雲の間から空が見える夕方。16時23分、あと380歩">
  <img src="docs/band11-gallery/overcast.png" width="30%" alt="厚い雲に覆われた昼。13時42分、12℃">
  <img src="docs/band11-gallery/fog.png" width="30%" alt="霧の朝。7時15分、6℃">
</p>

**雨・雪・雷雨**

<p align="center">
  <img src="docs/band11-gallery/rain.png" width="30%" alt="雨の朝。11℃。傘を持って">
  <img src="docs/band11-gallery/snow.png" width="30%" alt="雪の朝。1℃。今朝は冷える">
  <img src="docs/band11-gallery/storm.png" width="30%" alt="雷雨の夜。19時56分。深呼吸しよう">
</p>

**通常画面（左）と常時表示（AOD・右）**

<p align="center">
  <img src="docs/band11-gallery/rain.png" width="30%" alt="通常画面。雨の朝、8時25分、11℃。歩数や心拍数も表示">
  <img src="docs/band11-gallery/aod.png" width="30%" alt="常時表示。黒い背景に雨のアイコンと11℃、12月10日木曜日、8時25分を表示">
</p>

常時表示では、黒い背景に時刻・日付・曜日・天気・気温を表示します。

## 設計意図

### 腕を上げた瞬間に時刻が読める

いちばんよく見る時刻を中央に大きく置き、日付と曜日をそのすぐ上にまとめました。

### 健康を増進する

**活力スコアで、1週間の運動を振り返る**

心肺体力が高い人ほど、死亡リスクや慢性疾患の発症リスクが低いという研究があります。心拍数が上がる運動を続けるきっかけになるように、左下の緑のリングに直近7日間の活力スコアを表示します。100点で一周し、100点を超えても中央には実際のスコアが表示されます。[British Journal of Sports Medicine（2024年）](https://bjsm.bmj.com/content/58/10/556)

**歩数を見て、あと少し歩く**

複数の研究をまとめた分析では、1日2,000歩の人に比べて、7,000歩の人は死亡や心血管疾患・認知症の発症リスクが低いことが報告されています。[The Lancet Public Health（2025年）](https://www.thelancet.com/journals/lanpub/article/PIIS2468-2667(25)00164-1/fulltext)

リングの右に今日の歩数と目標までの進み具合、その下に心拍数を表示します。Mi Fitness で設定した目標まで残り500歩以内になると、「あと380歩」のように表示します。夕方に時計を見たときに「少し遠回りして帰ろうかな」と思えるようにしました。

**睡眠が短かった日は、早めに休む**

習慣的に睡眠時間が短い人は、標準的な睡眠時間の人に比べて死亡リスクが高いという研究があります。睡眠時間が6時間未満だった日は、18時以降に「早めに寝よう」と表示して、就寝を早めるきっかけを作ります。[SLEEP（2010年）](https://academic.oup.com/sleep/article/33/5/585/2454478)

### 日々の空模様の変化を楽しむ

昼の青空から夕暮れ、そして星空へ。雨の日には水滴が、雪の日には雪が文字盤に現れます。時計を見るたびに空の移り変わりを楽しめて、外出前には空模様と気温がひと目でわかります。

天気に合わせたひとことも、必要なときだけ表示します。たとえば、紫外線が強い日は「日焼け止めを」、冷え込んだ朝は「今朝は冷える」とお知らせします。

## インストールの仕方

Xiaomi Smart Band 11で動作を確認しています。通常画面はバンドの言語に合わせて日本語・英語・中国語（簡体字・繁体字）に切り替わります。

1. [band11-health-sky.face（約3.4 MB）](https://github.com/tamakoshihiroki/band11-watchface/releases/download/face-b-836419324/band11-health-sky.face) をダウンロードします。インストールには [AstroBox](https://astrobox.online/en/downloads) を使います。
2. Mi Fitness でバンドを同期し、健康データを保存します。
3. バンドの「設定」→「システム操作」→「新しいスマホに接続」を選び、ペアリング待ちにします。
4. AstroBox でバンドに接続し、端末ページの「文字盤」→「＋」から、ダウンロードした `band11-health-sky.face` を選びます。
5. インストールが終わったら、Mi Fitness に戻ってバンドを再接続します。

同じ文字盤（ID `836419324`）を入れ直す場合は、先に別の文字盤に切り替えてから、古い版を削除してください。

[公式文字盤に戻す手順](docs/05_dev_environment.md#recovery)

<details>
<summary>開発者向け資料と読む順番</summary>

| 順 | ファイル | 内容 |
|---|---|---|
| 1 | [AGENTS.md](AGENTS.md) | 開発エージェント（Codex）向けのルール・安全上の禁止事項 |
| 2 | [docs/01_requirements.md](docs/01_requirements.md) | 要求仕様（何を作るか） |
| 3 | [docs/02_technical_spec.md](docs/02_technical_spec.md) | 技術仕様（どう作るか：Lua 文字盤・AOD・.face） |
| 4 | [docs/03_design_spec.md](docs/03_design_spec.md) | デザイン仕様（レイアウト座標・色・背景レイヤー・ひとこと） |
| 5 | [docs/04_data_sources.md](docs/04_data_sources.md) | 取得できるデータの一覧（dataman キー・表示用 ID・天気コード） |
| 6 | [docs/05_dev_environment.md](docs/05_dev_environment.md) | 開発環境・ビルド・インストール手順 |
| 7 | [docs/06_roadmap.md](docs/06_roadmap.md) | フェーズ計画と実機検証項目 |
| 8 | [docs/07_research_log.md](docs/07_research_log.md) | 調査の経緯・測定精度・参考リンク |
| 9 | [docs/08_codex_tasks.md](docs/08_codex_tasks.md) | Codex に依頼するタスク一覧（そのまま貼れる依頼文つき） |
| - | [docs/glossary.md](docs/glossary.md) | 用語集（中国語の用語は日本語訳つき） |

[デザインの元データ](design/canvas/) · [背景素材](assets/bg_layers/) · [調査メモ](reference/)

</details>

## ご意見・ご感想

画像を見た感想も、実際に使ってみて気づいたことも歓迎です。

[ご意見などはこちらから教えてください](https://github.com/tamakoshihiroki/band11-watchface/issues/new)
