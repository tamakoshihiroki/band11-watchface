# フェーズ0・歩数表示版（Mac 検証）

通常表示で healthStepCount を1件購読し、STEPS に歩数、RAW に受信値を表示する。未受信・無効値はどちらも --。受信値 0 は有効。固定表示版とは別のエントリーポイントを使う。

リポジトリのルートで実行する。WatchSim の前提環境は [固定表示版の手順](../phase0/README.md) と共通。既に同じポートで WatchSim を起動している場合は、そのターミナルで Control+C で終了する。

```sh
lua5.4 src/steps/test.lua
bash src/tools/run_watchsim.sh steps
```

ブラウザーで http://127.0.0.1:8137/ を開き、歩数欄に 1234 を入力すると STEPS 1234、RAW 316032 になる。無効値ボタンで両方が -- に戻り、別の歩数を入力すると再び数値になる。0 を確認するときは一度別の値に変えてから 0 にする。

2026-12-09、Lua 5.4 のテストで更新後の文字列を照合した。212×520 の WatchSim 描画でも未受信 → 0 → 1234 → 無効値 → NaN → 1235 を確認した。歩数版の .face 生成と実機検証は未実施。

## 歩数版のパッケージ

文字盤 ID は 836419258。文字盤一覧で識別するため、プレビューには黒地の中央に白い大きな STEPS を使う。固定表示版の ID は 836419257 のまま。

GitHub にこの変更を含むブランチを送った後、以下をリポジトリのルートで実行する。Windows の EasyFace Gen2 4.23 でコンパイルし、機種・ID・部品・Lua ソースを検査する。

```sh
gh workflow run phase0.yml --ref "$(git branch --show-current)" -f variant=steps
gh run list --workflow phase0.yml --branch "$(git branch --show-current)" --limit 3
```

該当する実行番号を使い、成功した回の成果物を専用フォルダに取得する。

```sh
read "run_id?歩数版の実行番号: "
gh run watch "$run_id" --exit-status &&
gh run download "$run_id" --name band11-steps --dir "build/steps/run-$run_id" &&
python3 src/tools/build_phase0.py --variant steps --verify "build/steps/run-$run_id/band11steps.face"
```

実機候補とする前に、パッケージ内のプレビューの画素と元画像も照合する。実機試験は AOD をオフにし、RAW と STEPS の更新、消灯・再点灯、公式文字盤への復帰を確認する。
