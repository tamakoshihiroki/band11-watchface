# Band 11 公式文字盤（ファームウェア v4.100.179）から取り出したデータソースID

取り出した文字盤: 编绒(复用款) / 瓷序流光 / 流光溢界 / 光隙 / 游趣时刻（＋AOD 2種）
方法: band11-lab extract_watchfaces.py → Mi8WfBinTool unpack（画像デコード失敗を無視するパッチ版, patched/）

## 公式文字盤の中で実際に使われているID（確認済み）
- 0811/1011/1811 時・分・秒、1812 日、1012 月、2012 曜日
- 0821 歩数 / 1021 歩数達成率
- 0822 心拍 / 1022
- 0823 消費カロリー / 1023
- 0824 活動（立ち上がり）回数 / 1024
- 0825 血中酸素
- 0826 ストレス
- 0828 睡眠時間, 1828
- 0829 中高強度の活動時間 / 1029
- 0841 バッテリー
- 0851 アラーム時刻
- 2031 気温, 3031 天気の種類
- 2831 湿度
- 7831 UV指数
- 5031 AQI（AQIレベルの選択肢もあり）
- 4831 風力, 6831 気圧（推定）, B031/B831/C031/C831/D031 日の出・日の入りほか（推定）
- 082D 経期カウントダウンまたは歩行距離（推定）

## 編集可能な文字盤の「表示項目の選択肢」（文字盤内のラベル表より）
アラーム時刻 / 経期カウントダウン / 睡眠時間 / 心拍 / 血中酸素 / ストレス / カロリー / 中高強度活動時間 /
活動回数 / 歩行距離 / 歩数 / 日の入り / 日の出 / 気圧 / UVI / 風力 / 湿度 / AQIレベル / AQI / 気温 / 曜日 / 日付 / バッテリー / 心拍ゾーン / 天気

## 見つからなかったもの
- 活力スコア（元気値）: 出荷時の公式文字盤には選択肢・IDとも存在しない。
  ストアの文字盤にのみある可能性。候補は 182B（Band 8で「今日獲得した元気値」と報告あり）など。要実機確認。

---

## 追記（2026-11-18）：取得できるデータの全体一覧と、表示ロジックの可否

出典：上記の Band 11 公式文字盤解析（✓）＋ Mi-Create のデータソース一覧
（xiaomi-watch-s3-diy/reference/micreate_sources_official.json、Watch S3・Band 9 Pro のキー。△＝Band 11 でも使える可能性が高いが未確認）

### 健康・活動
| データ | ID | 確認 |
|---|---|---|
| 歩数 / 目標達成率 / 距離 | 0821 / 1021 / 1821 | ✓ / ✓ / △ |
| 心拍（現在値） | 0822 | ✓ |
| 心拍ゾーン（1:限界 2:無酸素 3:有酸素 4:脂肪燃焼 5:ウォームアップ） | 1022 | ✓ |
| 心拍の最小 / 最大 | 1822 / 2022 | △ |
| 活動カロリー / 達成率 | 0823 / 1023 | ✓ |
| 立ち上がり回数 / 達成率 | 0824 / 1024 | ✓ |
| 中・高強度の活動時間 / 達成率 | 0829 / 1029 | ✓ |
| 血中酸素 | 0825 | ✓ |
| ストレス（0〜100） | 0826 | ✓ |
| 睡眠時間 / 睡眠スコア / 睡眠目標達成度 / 睡眠の質 | 0828 / 1028 / 1828 / 2028 | ✓ / △ / ✓ / △ |

### 天気
| データ | ID | 確認 |
|---|---|---|
| 天気の種類 / 気温（℃） | 3031 / 2031 | ✓ |
| 気温（℉） | 40009031 | △ |
| 体感温度 | 1831 | △ |
| 湿度 | 2831 | ✓ |
| AQI / AQIレベル | 5031 / 5831 | ✓ |
| UV指数 | 7831 | ✓ |
| 降水確率 | 6031 | △ |
| 風力 / 風速 / 風向 | 4831 / 4031 / 3831 | ✓ / △ / △ |
| 気圧 / 視程 / 服装指数 | 6831 / 7031 / 8031 | △ |
| 今日の最高・最低気温 | 1832 / 2032 | △ |
| 明日の最高・最低気温 | 1833 / 2033 | △ |
| 日の出・日の入り（時・分） | 209031 / 209831 / 309031 / 309831（Band 9 Pro は 20009031 系） | △ |

### 時刻・端末の状態
| データ | ID |
|---|---|
| 時 / 分 / 秒（十の位・一の位の分割IDあり） | 0811 / 1011 / 1811 |
| 年 / 月 / 日 / 曜日（0=日曜） / 午前午後 | 0812 / 1012 / 1812 / 2012 / 0813 |
| 旧暦の年月日（新暦と混同注意） | 2812 / 3012 / 3812 |
| バッテリー / 充電中 | 0841 / 1041 |
| 睡眠モード中 / Bluetooth接続中 / 画面ロック中（0/1） | 1841 / 2041 / 3041 |
| アラーム時・分 | 0851 / 1051 |
| データ有効フラグ（気温・バッテリー・健康） | 1〜6 |

### 取得できないもの
- 活力スコア（公式文字盤に選択肢なし。182B は Band 8 の報告のみ）
- 昨日以前の履歴（前日比・週平均など）
- カレンダー予定、通知、ネットワーク上のデータ（静的に画像へ焼き込むしかない）

### プログラム（表示ロジック）の可否
- 文字盤 .bin は「画像＋部品定義」の資料ファイル。業務ロジックは動かない。
  使える部品は widge_pointer / widge_imagelist / widge_dignum / widge_process の4種（Mi8WfBinTool）。
- **widge_imagelist の imageIndexList で「値の範囲 → 画像」の切替ができる**＝1データにつき1段の条件分岐。
  - 組み合わせ条件（AND）は不可。例：「22時以降かつ睡眠6時間未満」はできない。
  - 注意：imageIndexList を持つ imagelist は prop7 の b12–b13 = `00 02` が必須（xiaomi-watch-s3-diy/docs/FORMAT.md）。
- Vela 快アプリ（.rpk）は JS・保存・振動が使えるが、Band 11 では健康データ API がない
  （@system.sensor は Band 9 / 9 Pro / 10 / Watch S5 まで。band11-lab README）。

### 画像リストで作れる「ひとこと表示」案
| 条件 | 表示 |
|---|---|
| 睡眠時間 0828 < 6時間 | 今夜は早めに寝よう |
| 時刻 0811 ≥ 22 | そろそろ寝る準備 |
| ストレス 0826 ≥ 60 | 深呼吸しよう |
| 中・高強度達成率 1029 < 50% | あと少し歩こう |
| 降水確率 6031 ≥ 50% | 傘アイコン |
| UV 7831 ≥ 6 | 日焼け止め |
| 明日の最低気温 2033 ≤ 5℃ | 明日は冷える |
| AQI 5031 > 100 / > 150 | 空気がよくない / 空気が悪い（案Bの注意タグ） |

---

## 追記（2026-11-19）：天気の種類（3031）のコード

値は Xiaomi（中国式）の天気コード 0〜99。昼夜の区別はない。
参考：https://gist.github.com/iamspark1e/fb45b1fe8fee3da13f6f097e3b2938b7

| コード | 天気 |
|---|---|
| 0 | 晴れ |
| 1 | 晴れ時々くもり（多云） |
| 2 | くもり（阴） |
| 3 | にわか雨 |
| 4 / 5 | 雷雨 / 雷雨・ひょう |
| 6 | みぞれ |
| 7 / 8 / 9 | 小雨 / 雨 / 大雨 |
| 10〜12 | 暴雨〜記録的大雨 |
| 13 | にわか雪 |
| 14 / 15 / 16 / 17 | 小雪 / 雪 / 大雪 / 暴風雪 |
| 18 | 霧 |
| 19 | 着氷性の雨 |
| 20 | 砂嵐 |
| 21〜28 | 中間段階（小雨〜雨、雪〜大雪 など） |
| 29 / 30 / 31 | 浮遊じん / 砂ぼこり / 強い砂嵐 |
| 32 / 49 / 57 / 58 | 濃霧 / 強い濃霧 / 大霧 / 特に強い濃霧 |
| 53〜56 | 霞（軽度〜重度） |
| 99 | 不明 |

### 公式文字盤のアイコン（18枚）
区切り：0 / 1 / 2 / 4 / 5 / 6 / 7 / 8 / 9 / 13 / 15 / 16 / 18 / 19 / 20 / 29 / 53 / 99
（晴れ / 晴れ時々くもり / くもり / 雷 / ひょう / みぞれ / 小雨 / 雨 / 大雨 / 雪×3 / 霧 / 着氷性の雨 / 風 / 砂ぼこり / 霞 / ？）
月・夜用のアイコンはない。一覧画像：build/weather_icons_sheet.png
（出典：unpacked2/120917427702 の imagelist_0024、prop7 `3031...` の imageIndexList）

### 自作文字盤の背景6分類への対応
- 晴れ：0
- くもり：1〜2
- 雨：3、7〜12、19、21〜25
- 雷雨：4〜5
- 雪：6、13〜17、26〜28
- かすみ・霧：18、20、29〜58
- 不明 99：いずれかに寄せる

夜コードがないため「天気×時間帯」の写真の出し分けは不可。時刻（0811）の画像リストで夜・夕方のフィルターや空のレイヤーを重ねる必要がある。

---

## 追記（2026-12-01）：Lua 文字盤（文字盤の中でプログラムを動かす方法）

- Band 9 / 10 / 11 の文字盤は Lua＋LVGL で書ける（NuttX＋LVGL）。EasyFace Gen2 などで .face にパックし AstroBox で入れる。
  Band 11 は Band 10 のパッケージをそのまま受け付ける（number-park-watchface、planisphere-watch の報告）。
- データ取得は `dataman.subscribe("キー名", obj, function(obj, value) ... end)`。
  値は 256 倍で届く（`value // 256`）、2147483647 は無効値（ev-class-face, Band 9 で実証）。
- 確認済みのキー（Band 9）：systemStatusBattery / healthStepCount / healthHeartRate / healthPressureIndex（ストレス 0–100）/ systemSensorFusionAltitude
- 4PDA の知識ベースに載っているキー（Band 11 未確認）：healthSleepScore（0x2810）/ healthSleepHRV（0x2830）/ weatherCurrentAlert（0x3190）/ weatherCurrentUpdateTime（0x31a0）など。
  → データソースIDの16進とキー名に対応関係があり、表示用IDで取れるものは Lua でも取れる可能性が高い。
- 時刻は os.date("*t")、タップは onevent(lvgl.EVENT.CLICKED)、アニメーションは obj:Anim{}、
  ファイル入出力は表盘ディレクトリと /tmp のみ（快アプリへの受け渡しは不可）。
- 制約：
  - 常時表示（AOD）では Lua が動かない。AOD は従来の画像部品＋データソースで作る（miband11-watchface-maker）。
  - Band 11 では文字盤のタップから標準アプリへのジャンプ不可（同上）。
  - サイズ目安 約3.5MB、.face 1つにつき約431KBの固定オーバーヘッド（同上）。
  - EasyFace Gen2 の一部出力で lvgl.Label が描画されない不具合報告あり（EasyFace issue #68, 2026-11）。
  - 不正な文字盤は文字盤サービスをクラッシュさせることがある。先に健康データを同期しておく。

### 文字盤設計への影響
- 「ひとこと」の優先順位や「22時以降かつ睡眠不足」などの組み合わせ条件、天気×時間帯の背景切替が if 文で書ける。
- 4層の背景レイヤーは Lua なら表示/非表示を切り替えるだけで済む。
- 最初の実機確認項目：
  1. 睡眠時間・睡眠スコア・天気種類・降水確率・明日の最低気温・中高強度活動時間のキー名と値
  2. Lua 版の電池持ち（AOD は別実装）
  3. EasyFace Gen2 の Label 不具合が Band 11 で出るか
参考：
- https://github.com/guomengtao/ev-class-face
- https://github.com/m0tral/MiWatchLuaWatchfaces
- https://github.com/GZ-920/MI-Band-WatchFace（Lua 開発テンプレート・ホットリロード）
- https://github.com/AIR-pixel/miband11-watchface-maker
- https://4pda.to/forum/index.php?showtopic=1120610（キー一覧）

---

## 追記（2026-12-02）：Lua 文字盤の徹底調査

### Band 11 ファームウェア（v4.100.179, vela_ap.bin）の中身
- Lua 5.4 と luavgl（LVGL の Lua バインディング）が入っている。miwear_lua_run、lua_topic.c など文字盤用 Lua ランタイムの痕跡あり。
- Lua から使えるモジュール（luaopen_*）：dataman / topic / vibrator / screen / navigator / activity / miwear
- dataman のキー名を 129 個抽出 → dataman_keys_band11_fw4.100.179.txt
  主なもの：
  - 睡眠：healthSleepDuration / healthSleepDurationMinute / healthSleepScore / healthSleepQuality / healthSleepTargetProgress
  - 活力：healthMiscTodayVitalityValue / healthMiscSevenDaysVitalityValue / vitalityValue
  - 運動：healthExerciseDuration / healthExerciseProgress / healthExerciseTarget（中高強度の活動時間と思われる）
  - その他健康：healthStepCount / healthHeartRate(Min/Max/Zone) / healthPressureIndex / healthOxygenSpO2 / healthCalorie* / healthStand* / healthMiscRecoveryTime
  - 天気：weatherCurrentWeather / weatherCurrentTemperature / weatherCurrentHumidity / weatherCurrentAirQualityIndex / weatherCurrentUVIndex /
    weatherCurrentChanceOfRain / weatherTomorrowTemperatureMin/Max / weatherTodayTemperatureMin/Max / 日の出・日の入り など
  - 端末：systemStatusBattery / systemStatusCharge / systemStatusBluetooth / systemStatusDisturb / systemStatusScreenLock
  ※ 文字列がファームにあることは確認済み。Lua 文字盤で実際に値が届くかは実機確認が必要。

### Band 9 / 10 での実装例（公開）
- Band 9：ev-class-face（課程表、dataman で電池・歩数・心拍・ストレス）、米坛の Lua 文字盤多数
  （米環管理、小恐龍ゲーム、簡易ターミナル、ファイルマネージャー、偶像练习生）
- Band 9 Pro：Lua 表盘＋快アプリ連携（CPU/メモリ表示）、AIoT IDE の vela-miwear-watch-5.0 エミュレーターで Lua 開発可
- Band 10：number-park（歩数でキャラ変化、Band 11 兼用）、Openband 星図（実機 fw 3.1.16）、
  next-prayer / prayer-daily（天気・電池・歩数・心拍も表示）、MiBand-DevBox（Lua でシェル・ファイル・センサー）、
  binary-dot-clock（dataman で時刻購読）
- 開発テンプレート：GZ-920/MI-Band-WatchFace（FangAiden/LuaDevTemplate 系、エミュレーター＋ホットリロード）

### 注意
- Lua 文字盤はシステムファイルにアクセスできる。誤操作で文鎮化の危険（米坛の免責）。
- 継続的なファイル書き込みはフラッシュを摩耗させる（MiBand-DevBox）。
- AOD では Lua が動かない。AOD は従来部品で別途作る。
