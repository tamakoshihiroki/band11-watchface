# band11-watchface

Xiaomi Smart Band 11（小米手环11、以下 Band 11）向けの自作文字盤プロジェクト。

- 天気と時間帯で背景が変わる（iPhone の天気壁紙のような雰囲気）
- 健康データ（運動・ストレス・心拍・歩数・睡眠）を、数字を詰め込まずに伝える
- 状況に応じた「ひとこと」（天気 1 つ・健康 1 つ、優先順位つき）を表示する
- 将来は「デザイン → シミュレーション → .face 生成 → インストール」を一貫して行える Web アプリにする

## まず読む順番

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

## フォルダ構成

```
docs/                 仕様書一式
design/canvas/        デザイン案のソース（Claude Design で作ったキャンバスの .dc.html）
assets/bg_layers/     天気背景レイヤー（確定版）。device/ が実機用 212×520
reference/            調査メモ・dataman キー一覧（ファームから抽出）・公式天気アイコン一覧
src/phase0/           初回検証用の固定表示 Lua 文字盤（確認手順は src/phase0/README.md）
```

## 対象機種

- Xiaomi Smart Band 11 標準版（codename q66 / miwear.watch.q66cn）、212×520、角丸半径 106（カプセル形）
- Band 11 は Band 10（o66）用のパッケージをそのまま受け付ける（コミュニティ報告）

## デザインの元データ

Claude Design のキャンバス（オーナーのみ閲覧可）：https://claude.ai/artifact/BZcqX11n8W7ZwxQx7pGPS8
開発エージェントはこのリンクを開けない。同じ内容のソースを `design/canvas/` に、座標・色を docs/03_design_spec.md に書き出してある。

## 開発の進め方

開発は OpenAI Codex に依頼する。ルールは [AGENTS.md](AGENTS.md)、依頼の単位と依頼文は [docs/08_codex_tasks.md](docs/08_codex_tasks.md)。
実機へのインストールと実機での確認はオーナーが行う。
