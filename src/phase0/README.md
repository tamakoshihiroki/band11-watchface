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

## 時刻・ページ送りの検証版

ID 836419261。購読は healthStepCount と timeMinute の2項目。歩数と生値のページから、下部の NEXT を短くタップすると、現在の本体時刻 TIME と、この文字盤の起動後に最後に歩数通知を受けた時刻 LAST を時・分で表示する。未受信なら LAST は --:--。NEXT で元のページへ戻る。中央の表示用ラベルとルートはタップを受け取らない。

ルートで `lua5.4 src/pages/test.lua` を実行して、ページ往復・0・無効値・歩数更新・時刻だけが進む場合を確認する。描画は `bash src/tools/run_watchsim.sh pages`。この版の WatchSim はタッチ入力を持たないため、指での操作は実機検証項目。比較元の歩数版を取得済みの環境で、`python3 src/tools/build_steps_preview.py build/steps/run-48297066574/band11steps.face build/steps/indexed/band11steps-indexed.face`、続いて `python3 src/tools/build_steps_touch.py --variant pages` を実行する。出力は build/steps/pages/band11steps-pages.face。実機では NEXT の往復、中央長押し、消灯・再点灯、公式文字盤への復帰を確認する。

## 歩数目標と達成率の検証版

ID 836419262。NEXT は STEPS → TARGET → PROGRESS → TIME の順で循環する。既存の購読に healthStepTarget と healthStepProgress を追加。診断用に RAW と整数換算値（RAW // 256）を表示し、達成率の単位は実機で照合するまで仮定しない。各データページの LAST はそのキーの最終受信時刻（無効値の通知も含む）、TIME の LAST は歩数の最終受信時刻。未受信の目標は -- とし、既定値で補わない。

Lua 5.4 テストは `lua5.4 src/pages/test.lua goals`、WatchSim は `bash src/tools/run_watchsim.sh goals`。上のページ切り替え版と同じ比較元を使い、`python3 src/tools/build_steps_touch.py --variant goals` で build/steps/goals/band11steps-goals.face を生成する。

## 大文字の心拍・ストレス検証版

ID 836419263。STEPS → HEART → STRESS → TARGET → PROGRESS → TIME と進む。前の版に healthHeartRate と healthPressureIndex の購読を追加。主値は48、7桁以上は28、項目名と NEXT は28、RAW と LAST は20のフォントサイズを指定する。LAST は各項目の通知受信時刻で、TIME ページでは歩数の最終受信時刻。テストは `lua5.4 src/pages/test.lua health`、WatchSim の起動は `bash src/tools/run_watchsim.sh health`、生成は `python3 src/tools/build_steps_touch.py --variant health`。実機では各値・再点灯・中央の長押しと文字の見やすさを確認する。

## 活力スコアの検証版

比較元の歩数版から一覧画像を生成済みの環境で `python3 src/tools/build_steps_touch.py --variant vitality` を実行する。出力は build/steps/vitality/band11steps-vitality.face（ID 836419264）。`lua5.4 src/pages/test.lua vitality` で未受信、0、無効通知後の有効通知、非表示ページの更新とページ一周を検査する。WatchSim は `bash src/tools/run_watchsim.sh vitality`。

STEPS の次の VITAL TODAY は healthMiscTodayVitalityValue、その次の VITAL 7D は healthMiscSevenDaysVitalityValue。各ページの換算値・RAW・LAST を観察し、Mi Fitness で同じ期間の値と比較する。単位や集計方法は未確定。

## 運動の検証版

ID 836419265。活力版の STEPS の直後に EXERCISE（healthExerciseDuration）、EX GOAL（healthExerciseTarget）、EX RATE（healthExerciseProgress）を追加した。期間・単位が確定するまでは RAW と ÷256 の値を併記する。比較元取得後に `python3 src/tools/build_steps_touch.py --variant exercise` で生成し、`lua5.4 src/pages/test.lua exercise` でテストする。WatchSim は `bash src/tools/run_watchsim.sh exercise`。実機では Mi Fitness の当日の中・高強度の活動時間と目標を比較し、未受信の場合は各 LAST を記録する。

## 睡眠時間の検証版

ID 836419266。運動版の STEPS の直後に SLEEP A（healthSleepDuration）と SLEEP B（healthSleepDurationMinute）を追加した。比較元取得後に `python3 src/tools/build_steps_touch.py --variant sleep` で生成し、`lua5.4 src/pages/test.lua sleep` でテストする。WatchSim は `bash src/tools/run_watchsim.sh sleep`。換算値・RAW と Mi Fitness で同じ日の睡眠時間を比較し、時間部分・分部分・合計のどれを表すかを調べる。0 と未受信を区別し、単位が分かるまでは6時間未満の判定に使わない。

### 天気コードと気温の実機照合

`python3 src/tools/build_steps_touch.py --variant weather` で生成し、
`lua5.4 src/pages/test.lua weather` で表示を確認する。
STEPS から NEXT で WEATHER、TEMP の順に進む。WEATHER は天気コード候補、
TEMP は気温候補で、どちらも RAW を 256 で割って切り下げた値を表示する。
Band の天気アプリが示す現在の天気・気温と照合して記録する。

### 睡眠時間を時・分で照合する

`python3 src/tools/build_steps_touch.py --variant sleep-time` で生成し、
`lua5.4 src/pages/test.lua sleep-time` で実測2例、時間の繰り上がり、欠損表示を確認する。
STEPS から NEXT を1回押すと SLEEP に時・分と RAW が表示される。

### 天気のひとことに使う予報値と睡眠時間の同時確認

`python3 src/tools/build_steps_touch.py --variant forecast` で生成し、
`lua5.4 src/pages/test.lua forecast` で検証する。STEPS から NEXT を押すと
降水確率、明日の最低気温、UV 指数、睡眠時間の順に進む。
予報値は Band 本体の天気アプリで同じ予報期間・項目を照合する。

明日の最低気温が未受信の場合は `python3 src/tools/build_steps_touch.py --variant forecast-compare` で比較版を生成する。
`lua5.4 src/pages/test.lua forecast-compare` で購読キーと画面の対応をテストする。

### 標準数字部品で予報を比較する

Mac で `python3 src/tools/build_native_forecast.py` を実行する（Java 17、サイズ指定対応の Pillow、研究フォルダの patched/Mi8WfBinTool.java を使用）。
生成後に再展開し、文字盤ID、部品数、各数字部品の位置・種類・データソースID・画像一覧を照合する。
対照付き版の出力は `build/native-forecast/native-forecast-control.face`。ラベルは固定画像、数字は標準部品で、本体での未取得値の描画方法は未確認。

### 日の出・日の入りの照合

`python3 src/tools/build_steps_touch.py --variant solar` で生成し、`lua5.4 src/pages/test.lua solar` で時・分の独立更新と欠損値を確認する。SUNRISE と SUNSET の LAST は各行の時・分のどちらかが最後に通知された時刻。実機では本体の天気アプリの両時刻と照合する。

案Bの時間帯判定は、リポジトリ直下で `lua5.4 src/logic/test_time_band.lua` を実行して確認する。日の出・日の入りが片方でも欠けた場合は設計書の固定時刻を使う。

時間帯背景の検証版は `python3 src/tools/build_sky.py` で生成する。既存の212×520版 WatchSim を準備した環境で `python3 src/sky/test_watchsim.py` を実行すると、15:27・15:28・16:58の画面の空の領域を元画像と比較する。晴天背景を使って時間帯のみを比較する版。
