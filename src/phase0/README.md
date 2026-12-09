# フェーズ0・固定表示版

Band 11 標準版用の最初の Lua 文字盤。表示内容は、黒地の中央に白い「OK」ひとつ。文字盤IDとして **836419257** を割り当てる。T0-2 でこの値をパッケージのメタデータに設定し、生成物を読み戻して照合する。

エントリーポイントは `app/lua/main.lua`。起動時に背景とラベルを各1個生成する。データ購読、タイマー、入力ハンドラー、画像、ファイルの読み書きは使わない。

## Mac での確認手順

前提はプロジェクトの隣に取得済みの WatchSim（コミット `a13a0b8`）、Homebrew、Python 3.10 以上と Xcode の C コンパイラー。初回は依存物のダウンロードにネット接続を使う。

```sh
cd ~/band11-research/repo-seed
brew install cmake lua@5.4
"$(brew --prefix lua@5.4)/bin/luac" -p src/phase0/app/lua/main.lua
bash src/tools/run_watchsim.sh
```

構文検査は成功すると何も表示せず終了する。起動案内が出たらブラウザーで http://127.0.0.1:8137/ を開く。黒地の中央に白い「OK」が1つ見えることを確認する。終了はターミナルで Control+C。Lua を変更したら最後のコマンドで再起動してページを再読み込みする。

スクリプトは `build/` に WatchSim の作業用コピーを作り、描画側と Web 側を 212×520 に設定し、ブラウザー上の表示枠も幅212・高さ520 CSSピクセル、角丸半径106に合わせる。実行対象はこのプロジェクトの `app/lua/main.lua`。WatchSim 内蔵の Lua は 5.3.6 のため、Lua 5.4 の構文検査は別に行う。

## 検証状況

2026-12-09 に WatchSim の起動コードと文字盤 API を照合し、起動スクリプトのシェル構文と作業用コピーの解像度設定を確認した。その後、Lua 5.4 の構文検査を通過。ビルド済みの WatchSim で初回と通常モード再読み込み後の両方で 212×520 の描画を実測し、文字の位置が中央であることを確認した。ブラウザーの旧表示枠（252×360、余白10px）を修正。実機試験の開始条件は [ロードマップのフェーズ0](../../docs/06_roadmap.md) に従う。

## T0-2 パッケージの準備と検査

Mac ではリポジトリのルートから次を実行する。指定先は新規または空のディレクトリを使う。

```sh
python3 src/tools/build_phase0.py --project build/phase0/easyface
```

EasyFace プロジェクトの DeviceType は 466、画面は1つ、Lua 部品は Shape 34 が1つ。通常画面だけを収録する。preview.png は固定表示版の WatchSim 出力。パッケージには、このプロジェクトの Lua ソースをそのまま使用する。

Windows で EasyFace Gen2 4.23 を用意した場合は、同じルートで `python src/tools/build_phase0.py --compiler <Compiler.exeのパス>`。GitHub Actions では「検証用文字盤のビルド」で phase0 を選んで手動実行する。成功時に artifact `band11-phase0` として .face と inspection.json を保存する。検査ではマジック、機種フラグ、ID、1画面、部品表と参照先の範囲、Lua ソースを照合する。実ファイルを Mac で再検査するコマンドは `python3 src/tools/build_phase0.py --verify <.faceのパス>`。実機候補とする前にプレビュー画像のデコード結果と部品データの内容も確認する。

ビルド構成の参照元は [number-park-watchface](https://github.com/ljbatwh/number-park-watchface) のコミット 1bd554730f7beb71a251e397253887c89c98796e（GPL-3.0）。同リポジトリの Windows ワークフローを改変した .github/workflows/phase0.yml は同ライセンス。ライセンス全文は src/tools/LICENSE-NumberPark-GPL-3.0.txt。外部の EasyFace コンパイラーはここに同梱せず、CI でバージョンと配布 ZIP の SHA-256 を照合する。
