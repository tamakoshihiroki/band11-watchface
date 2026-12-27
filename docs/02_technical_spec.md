# 02 技術仕様書

## 1. 対象デバイス
| 項目 | 値 |
|---|---|
| 機種 | Xiaomi Smart Band 11 標準版（codename q66 / miwear.watch.q66cn）。NFC 版も同系統 |
| 画面 | 212×520、角丸半径 106（カプセル形）、AMOLED |
| OS | Xiaomi Vela（NuttX ベース）、HyperOS 4.0、プロセッサー BES2700iMP-YX5 |
| 解析したファーム | 4.100.179（出荷時は 4.200.055、FAQ に 4.200.056 以降の記述あり） |
| 文字盤バイナリの先頭 | `5A A5 34 12`、デバイスフラグ `0x800` |
| 互換 | Band 11 は Band 10（o66）用パッケージをそのまま受け付ける（number-park-watchface、planisphere-watch の報告） |

## 2. 方式の選択
文字盤の作り方は 2 通りある。

| 方式 | できること | 本プロジェクトでの用途 |
|---|---|---|
| ① 従来の画像部品（widge_pointer / imagelist / dignum / process） | データ ID に応じて画像・数字を表示。条件は「1 データにつき値の範囲で画像を切り替え」まで | **AOD 画面** |
| ② Lua 文字盤（Lua 5.4 + luavgl + dataman） | プログラムで自由に描画・条件分岐・タップ・アニメーション | **メイン画面** |

Band 11 のファーム（vela_ap.bin）には Lua 5.4、luavgl、`miwear_lua_run`、`lua_topic.c` があり、
Lua から使えるモジュールとして `dataman` / `topic` / `vibrator` / `screen` / `navigator` / `activity` / `miwear` を確認した。
Band 11 の実機で Lua＋dataman の文字盤が動いた報告もある（tiny-paris/miband11-shuffle-player）。

## 3. Lua 文字盤（メイン画面）

### 3.1 データの読み方
```lua
local INVALID = 2147483647
dataman.subscribe("healthStepCount", obj, function(obj, value)
  if value == INVALID then -- 未計測
    show_placeholder()
  else
    local steps = value // 256   -- 値は 256 倍（8.8 固定小数点）で届く
  end
end)
```
- キー名の一覧は docs/04_data_sources.md。Band 11 のファームから 129 個抽出済み（reference/dataman_keys_band11_fw4.100.179.txt）。
- **ファームに名前があることと、Lua 文字盤に値が届くことは別。** フェーズ 0 で全キーを実機確認する。

### 3.2 その他の API（Band 9 / 10 の実例から）
| 用途 | 書き方 |
|---|---|
| 時刻 | `os.date("*t", os.time())` |
| 画面部品 | `lvgl.Object`, `lvgl.Image`, `lvgl.Label`, `lvgl.Arc` など（luavgl） |
| アニメーション | `obj:Anim{...}` |
| タップ | `obj:onevent(lvgl.EVENT.CLICKED, fn)` |
| 複数ページ | 複数の `lvgl.Object` を作って表示・非表示を切り替え |
| ファイル | `io.open`（文字盤ディレクトリと /tmp のみ読み書き可。他の快应用（クイックアプリ）の領域は不可） |
| 画像形式 | LVGL のバイナリ画像（ARGB8888 / RGB565 など）。PNG は打包時に変換 |

### 3.3 描画と更新のルール
- 全画面の表示用ルートを作成した直後に `root:clear_flag(lvgl.FLAG.CLICKABLE)` を呼ぶ。Band 11 標準版の歩数版で、この設定を加えて本体の長押しによる文字盤一覧の表示を確認した。タップ操作を加える際は、長押しも実機で再確認する。
- 起動時に全部品を作り、以降は値・表示状態だけを更新する（部品を作り直さない）。
- 時刻は 1 分ごと。dataman の購読コールバックで該当部分だけ更新。
- 画面点灯時に表示状態を再計算する（Band 10 の公式 Lua 文字盤もそうしている：Openband の報告）。
- 背景 4 層と、ひとこと・天気アイコンなどは「表示状態を計算する純粋関数」の結果で `hidden` を切り替えるだけにする。

### 3.4 表示状態を計算する純粋関数（実装の中心）
```
input  = { hour, minute, weatherCode, tempC, rainProb, tomorrowMinC, uv, aqi, humidity,
           stress, sleepMinutes, exerciseProgress, heartRate, steps, stepTarget, battery,
           sunriseMin?, sunsetMin? }   -- 各値は nil（無効値）もありうる
output = { tod = "day"|"dusk"|"night",
           layers = { sky, celestial|nil, weather|nil, tint|nil },
           weatherTag = id|nil, healthTag = id|nil,
           stressLevel = 1..4, batteryLevel = "ok"|"mid"|"low", ... }
```
- `src/logic/face_state.lua` のような単独ファイルにして、PC の Lua 5.4 で単体テストする。
- 規則の詳細は docs/03_design_spec.md。

### 3.5 日本語表示
- 実機の luavgl で日本語フォントを使えるかは未確認（ファームの font パーティションに .ttf が 2 つあることは確認）。
- **当面は日本語の文字列をすべて事前描画の画像にする。** 対象は有限なので現実的：
  - 曜日 7 種、天気名 7 種、ひとこと 7 種、ストレスの言葉 4 種、「運動」「歩数」「bpm」などのラベル
- 数字は LVGL の組み込みフォント（Montserrat 系）か、数字画像（0–9、°、:、/、%、−）で描く。デザインの Outfit 書体に近づけるなら数字画像。
- 実機で日本語フォントが使えると分かったら切り替えを検討する。

### 3.6 既知の制約・注意
- AOD 画面では Lua が動かない。
- Band 11 では文字盤のタップでシステムアプリ（天気・心拍など）を開けない。
- EasyFace Gen2 で作った Lua 文字盤で `lvgl.Label` が描画されない不具合報告あり（2026-11、別機種）。ラベルが出ない場合は画像で代替。
- 古い（Band 9/10 向けの）Lua 文字盤を Band 11 にそのまま入れるのは注意、と米坛（Xiaomi ウェアラブルの中国の愛好家フォーラム）のガイドにある。
- 不正な文字盤は文字盤サービスをクラッシュさせることがある。インストール前に健康データを同期しておく。

## 4. AOD（常時表示）
- 部品：Shape=30（静止画）と Shape=32（数字画像＋データソース `Value_Src`）のみ。
- 420版では時（0811）の画像リストで0時・6時・19時の順に月・太陽・月を選ぶ。天気（3031）が晴れなら上の2層を透明にし、それ以外では黒いマスクで下絵を隠して天気アイコンを重ねる。天気不明時はマスクだけを残す。
- 417版では時・分（0811、1011）、月・日（1012、1812）、天気アイコン（3031）、符号付き気温（2031）を表示する。曜日（2012）と天気名を外し、通常面の言語設定に関係なく使えるようにした。
- 全画面の黒背景は入れない（431 KB 節約）。半透明の光彩は暗く表示されるので、黒地に不透明な画像で作る。
- 参考：AIR-pixel/miband11-watchface-web の AOD 実装。

## 5. .face ファイルの生成（打包）
| 方法 | 長所 | 短所 |
|---|---|---|
| EasyFace Gen2 コンパイラー | 実績が多い | Windows 専用。オーナーは Windows なし → **GitHub Actions の Windows ランナーで実行**（number-park-watchface が実例） |
| 純コード打包（AIR-pixel の逆解析） | Mac・ブラウザで完結。公式コンパイラーと 5/5 バイト一致 | 動画・画像文字盤向け。任意の Lua＋画像に使うには流用・拡張が必要。ライセンス要確認 |
| Mi8WfBinTool | 従来部品の文字盤（.bin）用 | Lua 非対応。AOD 部品の研究用 |

- 文字盤 ID は独自の 9 桁以上。名前フィールドは固定長（64 バイト、非 ASCII は ? に置換される場合あり）。
- 末尾に 212×520 のプレビュー画像（BGRA）が入る。

## 6. インストール
| 方法 | 対応 | 備考 |
|---|---|---|
| **AstroBox**（第一候補） | macOS / iOS / Android / Windows / Linux。Band 11 は「完全対応」 | 中国以外の Xiaomi アカウントで端末の読み込みに失敗する不具合あり → 認証キーを手入力 |
| 表盘自定义工具（文字盤カスタマイズツール、Android） | Band 11 対応。v6.5.11 で Xiaomi アカウントから認証キー読み取り | Android のみ |
| Web から直接（フェーズ 3） | パソコンの Chrome の Web Serial / Web Bluetooth | iPhone の Safari は不可。miband-hack（Band 8/9/10、実機未テスト）が参考 |

## 7. 開発・テスト環境
- **WatchSim**（woyaoxingfua/WatchSim）：PC で本物の LVGL 8.3 を使って Lua 文字盤を描画。lvgl/dataman を模擬し、
  値をブラウザから注入（8.8 固定小数点・INT_MAX・NaN も可）。出力が 336×480 なので 212×520 に変更が必要。
- **公式 AIoT IDE のエミュレーター**：vela-miwear-watch-5.0 イメージで 212×520・角丸の VVD を作れば Lua 環境あり。
  hw.lcd.density=320 必須。Apple Silicon で動くかは未確認。詳細は reference/エミュレーター手順_Band11.md。
- **実機**：最終確認は必ず実機。

## 8. フェーズ 3：Web アプリの技術方針（概要）
- 編集：レイアウト・背景・ひとこと規則を GUI で編集
- シミュレーション：ブラウザ内で Lua 5.4（wasmoon 等）を動かし、lvgl を canvas で模擬、dataman はスライダー
- 生成：純コード打包で .face をブラウザ内生成
- インストール：まず .face のダウンロード＋AstroBox。次にパソコンの Chrome から直接送信
- 生成コードは「表示とデータ読み取り」だけに制限し、利用者の任意コードは入れない（安全のため）
- Web Bluetooth はアーティファクト内では使えない可能性が高いので、Firebase Hosting 等で公開
