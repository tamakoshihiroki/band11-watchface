# 05 開発環境・ビルド・インストール

オーナーの環境：Mac Studio（Apple Silicon）、iPhone、Band 11 標準版。**Windows なし。**

## 1. 推奨構成
| 役割 | ツール | 備考 |
|---|---|---|
| 表示ロジックの単体テスト | Lua 5.4（`brew install lua`）＋ busted など | lvgl/dataman に依存しない純粋関数をテスト |
| 画面の見た目の確認 | WatchSim（woyaoxingfua/WatchSim） | 本物の LVGL 8.3 で描画。336×480 → 212×520 に変更が必要 |
| 画像の変換 | LVGL の画像変換（lvgl.io/tools/imageconverter 相当のスクリプト） | ARGB8888 / RGB565 のバイナリ |
| .face の生成 | ① GitHub Actions（Windows ランナー）で EasyFace Gen2 コンパイラー ② 純コード打包（AIR-pixel の逆解析を流用） | ①は number-park-watchface が実例。②は Mac で完結 |
| インストール | AstroBox（Mac 版または iPhone 版） | 下記 |
| エミュレーター（任意） | 公式 AIoT IDE（vela-miwear-watch-5.0、212×520 の VVD） | reference/エミュレーター手順_Band11.md |

## 2. AstroBox でのインストール手順
1. バンド：設定 → システム操作 → 新しいスマホに接続（ペアリング待ちにする）
2. AstroBox でバンドを接続（iOS は Xiaomi アカウントでログイン。中国以外のアカウントで端末の読み込みに失敗する場合は認証キーを手入力）
3. 端末ページ → 「文字盤」カード → ＋ → .face（または .bin）を選んでインストール
4. 終わったら Mi Fitness に戻ってバンドを再接続
- 同じ ID の文字盤を入れ直すときは、先に古いものを削除する。
- 先に Mi Fitness で健康データを同期しておく（壊れた文字盤が文字盤サービスを落とすことがあるため）。

<a id="recovery"></a>

### 2.1 テスト文字盤からの復帰（Band 11 標準版）

| 状態 | オーナーの操作 |
|---|---|
| 本体の設定を開ける | 設定から文字盤一覧を開き、公式文字盤を選ぶ。固定表示版「OK」で実機確認済み。 |
| 長押しで文字盤一覧を開ける | 文字盤を1秒長押しし、上下にスワイプして内蔵文字盤を選ぶ。通常動作を確認してからテスト版を削除する。 |
| 本体を操作できず、Mi Fitness と通信できる | アプリの「デバイス」→文字盤管理から公式文字盤を適用する。ここではペアリングを維持する。 |
| フリーズして上記が使えない | 給電した純正充電ケーブルの磁気端子をバンド背面に5秒以内に10回接触・開放して強制再起動する。電池切れの可能性があれば先に30分充電する。操作可能になったら公式文字盤に戻す。強制再起動だけでテスト版が消える保証はない。 |
| 問題が続き、本体設定かアプリとの通信は使える | 初期化すると本体の健康記録、追加文字盤、設定、ペアリング情報が消える。可能なら先に同期し、オーナーが初期化を選ぶ場合のみ、本体「設定」→「システム」→「リセット」、または Mi Fitness「デバイス」→「その他」→「ペアリング解除」を使う。 |
| 再起動を繰り返し、本体設定にも Mi Fitness にも入れない | ここで試験を終了し、機種・FW・発生状況を添えて Xiaomi サポートへ相談する。この状態で充電端子だけから強制初期化できる公式手順は確認できていない。 |

出典：[Xiaomi Smart Band 11 公式FAQ（基本操作・文字盤の変更・初期化）](https://www.mi.com/uk/support/faq/details/KA-731992/)

## 3. 認証キー（AuthKey）の入手
- AstroBox（iOS）は Xiaomi アカウントでのログインで足りることが多い。
- 足りない場合：Xiaomi アカウントにログインして取得するスクリプト（kpdo2910/flash-card-band の `npm run authkey`）、
  または Android の表盘自定义工具（文字盤カスタマイズツール）の AuthKey 読取ツール。
- 認証キーはリポジトリに入れない。

## 4. 手元の調査用データ（リポジトリ外）
`~/band11-research/`（Mac）
- band11_fw_v4.100.179.bin：公式ファーム（zip。vela_resource.bin＝romfs、vela_ap.bin＝本体）
- faces/、unpacked*/：公式文字盤の抽出結果
- band11-lab/、xiaomi-watch-s3-diy/：参考リポジトリ（Mi8WfBinTool のパッチ版は patched/）
- bg/：最初の 1 枚絵の背景（旧案）

## 5. 参考リポジトリ
| リポジトリ | 用途 |
|---|---|
| ljbatwh/number-park-watchface | Band 10/11 の Lua 文字盤。GitHub Actions で EasyFace Gen2 打包 |
| tiny-paris/miband11-shuffle-player | Band 11 実機で動いた Lua 文字盤のアニメ部分。dataman 使用 |
| guomengtao/ev-class-face | Band 9 の Lua 文字盤。dataman の仕様（256 倍・無効値）を実証 |
| m0tral/MiWatchLuaWatchfaces / m0tral/EasyFace | Lua 文字盤のサンプル集と打包ツール（Band 11 も対象に記載） |
| GZ-920/MI-Band-WatchFace | Lua 文字盤の開発テンプレート（エミュレーター・ホットリロード） |
| AIR-pixel/miband11-watchface-maker / -web | Band 11 の .face 形式の逆解析・純コード打包・AOD |
| woyaoxingfua/WatchSim | PC 上の Lua 文字盤シミュレーター |
| starrythm/Openband | Band 10 公式文字盤の Lua を解析した例 |
| xaiojie/band11-lab | Band 11 の文字盤・快应用（クイックアプリ）の実験。ファームから文字盤抽出 |
| chiakich/planisphere-watch | Band 11 実機で確認した従来形式の注意点（針の回転中心、AOD は不透明に） |
| dargon682/xiaomi-band10-vela-emulator | エミュレーターで実機ファームを動かす方法 |
| ptrinh/miband-hack | ブラウザから Band 8/9/10 へ送る実装（フェーズ 3 の参考） |
| ddddyyyy/xiaomi-band-ios-watchface-uploader | Band 11 向け iOS アップローダーの研究（設計段階） |

コードを流用する場合は各リポジトリのライセンスを確認すること（Gadgetbridge 由来の通信コードは AGPL）。
