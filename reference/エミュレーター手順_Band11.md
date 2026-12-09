# Band 11 向け Vela エミュレーター構築手順（調査メモ 2026-12-02）

元ネタ：dargon682/xiaomi-band10-vela-emulator（Band 10 普通版、Linux x86_64 で実測）

## 結論
- 段階1（Lua 文字盤の試作）：公式エミュレーターの **vela-miwear-watch-5.0** イメージで
  **212×520・角丸の VVD** を作る。これだけで Lua 環境つきの Band 10/11 サイズ画面になる。ファーム差し替え不要。
- 段階2（実機ファームの UI・公式文字盤も再現）：Band 11 の vela_resource.bin の各ディレクトリを
  エミュレーターの vela_system.bin（romfs 8パーティションのコンテナ）に差し替える。
- どちらの段階でも、カーネルと Lua ランタイムはエミュレーター側のもの（Band 11 の vela_ap.bin は動かない）。
  健康・天気データは実データではない。dataman のキーが実機で届くかは実機で確認する。

## Band 11 ファーム側の構成（確認済み）
vela_resource.bin = 1つの romfs（ボリューム名 resource）。直下：
watchface / vendor / system / recovery / quickapp / misc / i18n / font / app / version
→ エミュレーターの8パーティション（misc, quickapp, vendor, i18n, font, system, app, watchface）と名前が一致。
recovery と version は不要。
watchface 内の文字盤ID：120917427702 / 120917426783 / 120917426545 / 120917426209 / 120917424130 / 120917417165 ＋ aod

## 必要環境
- Linux x86_64（検証済み）。macOS 版 AIoT-IDE もあるが、Apple Silicon でこの手順が通るかは未検証。
  Mac Studio の作業用 VM は Linux aarch64・ネットなしなので、ここでは動かせない。
- Node.js 16 以上、Python 3、Git、ネット接続（SDK とイメージのダウンロード）

## 段階1：Lua 文字盤用の 212×520 エミュレーター
1. `npm i @aiot-toolkit/emulator`（SDK は ~/.vela に入る）
2. VVD を作成（scripts/vvd/create-band10.js 相当）
   createVvd({ name:'band11_miwear', arch:arm, width:'212', height:'520', density:'326',
     customLcdRadius:'90', imageType: VELA_MIWEAR_WATCH_5, imageDir: ~/.vela/sdk/system-images/vela-miwear-watch-5.0 })
3. ~/.vela/vvd/band11_miwear.vvd/config.ini の hw.lcd.density を 320 に変更（326 だと起動しない）
4. userdata-qemu.img がないと言われたら、イメージの vela_data.bin をコピー
5. 起動：~/.vela/sdk/emulator/linux-x86_64/emulator -vela -avd band11_miwear -show-kernel -no-window -grpc 8556
6. 文字盤：Lua テンプレート（GZ-920/MI-Band-WatchFace / FangAiden/LuaDevTemplate）の「全新部署」「热重载代码」で投入
7. 確認：gRPC の getScreenshot() でスクショ、sendMouse() でタップ・スワイプ
   - 注意：vela-watch-5.0 イメージは文字盤なし・黒画面になりやすい。必ず miwear 版を使う。

## 段階2：Band 11 ファームの差し替え
1. エミュレーターの vela_system.bin から8パーティションを取り出す
   python3 scripts/romfs/extract_container.py <vela_system.bin> <outdir>
2. Band 11 の vela_resource.bin から、同名ディレクトリごとに romfs を作り直す（各パーティション1つの romfs）
   ※ リポジトリの romfs.py / build_container.py を流用。inode チェックサム：チェックサム欄を0にしてヘッダ＋名前＋NULを
     ビッグエンディアン32bit単位で合計し、(0 - 合計) mod 2^32
3. build_container.py の rebuild(template, files, out) で外側コンテナを再構築（スーパーブロックのサイズも更新）
4. VVD ディレクトリの vela_system.bin を置き換えてコールドブート
5. 黒画面になったら：エミュレーターのカーネルに既定文字盤ID（Band 10 例では 120917345469）が埋め込まれているので、
   Band 11 の文字盤ディレクトリ1つ（例 120917427702）をその ID に改名し、inode チェックサムを再計算して再構築
   （改名用スクリプトはリポジトリにない。自作が必要）

## 既知の問題
| 症状 | 対処 |
|---|---|
| Could not open userdata-qemu.img | vela_data.bin を userdata-qemu.img としてコピー |
| 黒画面・ランチャーなし | vela-miwear-watch-5.0 を使う |
| Bad LCD density: 326 | hw.lcd.density=320 |
| 差し替え後に黒画面 | 文字盤ID の別名＋チェックサム再計算 |
| NSH で find や cat /proc が失敗 | ls / pm / am を使う |
| adb がない | ツールチェーン内の @miwt/adb を使う |
