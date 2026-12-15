# 04 データソース一覧

## 1. 2 種類の ID
| 用途 | 形式 | 例 |
|---|---|---|
| Lua 文字盤（dataman） | 文字列キー | `healthStepCount` |
| 従来の画像部品（AOD など） | 4 桁の 16 進 ID（末尾に桁数指定を付けることも） | `0821`（歩数）、`082105`（歩数 5 桁） |

4PDA（ロシアのフォーラム）の知識ベースでは、例えば `healthSleepScore` が `0x2810` と書かれている。
表示用 ID の睡眠スコアは `1028` なので、**表示用 ID ＝ 16 進 ID のバイト順を入れ替えたもの** と考えられる（仮説）。

## 2. dataman キー（Band 11 ファーム 4.100.179 から抽出、全 129 個は reference/dataman_keys_band11_fw4.100.179.txt）
「確認」列：✓＝Band 9 の Lua 文字盤で値が届くと確認された例あり、空欄＝未確認（フェーズ 0 で確認）。
値は 256 倍で届く（`value // 256`）。`2147483647` は無効値。

### 2.1 本プロジェクトで使うキー
| 用途 | キー | 表示用 ID | 確認 |
|---|---|---|---|
| 歩数 | healthStepCount | 0821 | ✓。Band 11 標準版でも歩行後に更新。生値 919296 を 256 で割ると表示値 3591 歩と一致（2026-12-09） |
| 歩数目標 / 達成率 | healthStepTarget / healthStepProgress | – / 1021 | Band 11 標準版で両方受信。目標 7000 歩は Mi Fitness 設定と一致。3608 歩のとき達成率 51（整数％表示と整合、2026-12-09）。 |
| スタンド回数 / 目標 | healthStandCount / healthStandTarget | 回数 0824 | 406版で実機動作確認。256倍の整数値を使用し、回数0〜24、目標1〜24を受け付ける。 |
| 心拍 | healthHeartRate | 0822 | ✓。Band 11 標準版でも受信し、換算後の表示値 70 を確認（2026-12-09）。 |
| ストレス（0–100） | healthPressureIndex | 0826 | ✓。Band 11 標準版でも受信し、換算後の表示値 36 を確認（2026-12-09）。 |
| 中・高強度の活動時間 / 達成率 / 目標 | healthExerciseDuration / healthExerciseProgress / healthExerciseTarget | 0829 / 1029 / – | Band 11 標準版で3キーを受信。Mi Fitness「活動時間」18分／目標30分と一致し、達成率は60%（2026-12-09）。 |
| 睡眠時間 | healthSleepDuration / healthSleepDurationMinute | 0828 | Band 11 標準版で前者は RAW 1801／1873。RAW × 60 ÷ 256 を最も近い分に丸めると、Mi Fitness の7時間2分／7時間19分と2例とも一致。後者は両日とも表示が --。両キーの単位・量子化・通知条件を定義する Band 11 向け公開仕様は未確認。 |
| 睡眠スコア / 質 / 目標達成度 | healthSleepScore / healthSleepQuality / healthSleepTargetProgress | 1028 / 2028 / 1828 | |
| 活力スコア（今日 / 7 日） | healthMiscTodayVitalityValue / healthMiscSevenDaysVitalityValue | （公式文字盤に選択肢なし） |Band 11 標準版で両方受信。今日 2、直近7日間 18 ともにオーナー確認済み（2026-12-09）。 |
| 天気の種類 | weatherCurrentWeather（weatherCondition もあり） | 3031 | |
| 気温 | weatherCurrentTemperature | 2031 | |
| 湿度 | weatherCurrentHumidity | 2831 | |
| AQI / レベル | weatherCurrentAirQualityIndex / weatherCurrentAirQualityLevel | 5031 / 5831 | |
| UV | weatherCurrentUVIndex | 7831 | 実機で1、本体のUV指数1と一致。 |
| 降水確率 | weatherCurrentChanceOfRain | 6031 | 実機表示は --。LAST は --:--、観察中は未受信。 |
| 明日の最低 / 最高気温 | weatherTomorrowTemperatureMin / Max | 2033 / 1833 | 最低は初回 --、LAST --:--（本体の予報は8℃）。Lua 比較版でも最低（摂氏・華氏）と最高（摂氏）はすべて --。標準数字部品の比較版では最低・最高ともに0、本体予報は8℃・14℃。0の意味は未確定。 |
| 今日の最低 / 最高気温 | weatherTodayTemperatureMin / Max | 2032 / 1832 | 最低は Lua 版・標準数字部品とも7で、本体予報の7℃と一致。 |
| 日の出 / 日の入り | weatherCurrentSunRise(Hour/Minute) / weatherCurrentSunSet(Hour/Minute) | 209031 系 | 時・分の4キーを受信し、06:39／16:28を表示。日の出・日の入りとも本体の天気アプリと一致。 |
| バッテリー / 充電中 | systemStatusBattery / systemStatusCharge | 0841 / 1041 | ✓ / |

### 2.2 その他のキー（抜粋）
- 健康：healthCalorie / healthCalorieProgress / healthCalorieTarget / healthCalorieValue、healthStandProgress、
  healthOxygenSpO2、healthHeartRateMax / Min / Zone、healthStepKiloMeter、healthMiscRecoveryTime、healthMiscRunPowerIndex、
  healthEnergyConsumed、血圧・血糖（healthBlood*）、vitalityValue、activityIndex
- 天気：weatherCurrentTemperatureFeel（体感）、weatherCurrentPressure、weatherCurrentVisibility、weatherCurrentDressIndex（服装指数）、
  weatherCurrentWind*（角度・方向・風力・風速）、華氏版（*Fahrenheit）、weatherTemperatureUnit
- 端末：systemStatusBluetooth / Disturb（おやすみモード）/ ScreenLock / Wifi、systemUptime、systemSensorFusionAltitude（高度）
- 日付・時刻：dateYear / dateMonth / dateDay / dateWeek、曜日・月の文字列（英語・中国語）、time*High/Low（桁ごと）

## 3. 表示用 ID（従来部品・AOD 用）
| ID | 内容 |
|---|---|
| 0811 / 1011 / 1811 | 時 / 分 / 秒（0911・0A11 などは桁ごと） |
| 0812 / 1012 / 1812 / 2012 | 年 / 月 / 日 / 曜日（0＝日曜） |
| 2812 / 3012 / 3812 | 旧暦の年月日（新暦と混同しない） |
| 0813 | 午前 / 午後 |
| 0841 / 1041 | バッテリー / 充電中 |
| 1841 / 2041 / 3041 | 睡眠モード中 / Bluetooth 接続 / 画面ロック（0/1） |
| 0851 / 1051 | アラーム時 / 分 |
| 0821 / 1021 / 1821 | 歩数 / 達成率 / 距離 |
| 0822 / 1022 / 1822 / 2022 | 心拍 / 心拍ゾーン（1–5）/ 最小 / 最大 |
| 0823 / 1023 | 活動カロリー / 達成率 |
| 0824 / 1024 | 立ち上がり回数 / 達成率 |
| 0825 | 血中酸素 |
| 0826 | ストレス |
| 0828 / 1028 / 1828 / 2028 | 睡眠時間 / スコア / 目標達成度 / 質 |
| 0829 / 1029 | 中・高強度の活動時間 / 達成率 |
| 3031 / 2031 / 1831 | 天気の種類 / 気温 / 体感温度 |
| 2831 / 5031 / 5831 / 7831 | 湿度 / AQI / AQI レベル / UV |
| 6031 / 6831 / 7031 / 8031 | 降水確率 / 気圧 / 視程 / 服装指数 |
| 4831 / 4031 / 3831 | 風力 / 風速 / 風向 |
| 1832 / 2032 / 1833 / 2033 | 今日の最高・最低 / 明日の最高・最低 |

Band 11 公式文字盤で使われていたのは：時刻・日付、0821/1021、0822、0823/1023、0824/1024、0825、0826、0828/1828、0829/1029、0841、0851、2031、3031、2831、7831、5031、4831。
その他は他機種（Watch S3・Band 9 Pro）の一覧由来で、Band 11 では未確認。

## 4. 天気コード（0–99、中国式。昼夜の区別なし）
| コード | 天気 |
|---|---|
| 0 | 晴れ |
| 1 | 晴れ時々くもり（多云） |
| 2 | くもり（阴） |
| 3 | にわか雨 |
| 4 / 5 | 雷雨 / 雷雨・ひょう |
| 6 | みぞれ |
| 7 / 8 / 9 | 小雨 / 雨 / 大雨 |
| 10–12 | 暴雨〜記録的大雨 |
| 13 | にわか雪 |
| 14 / 15 / 16 / 17 | 小雪 / 雪 / 大雪 / 暴風雪 |
| 18 | 霧 |
| 19 | 着氷性の雨 |
| 20 | 砂嵐 |
| 21–28 | 中間段階（小雨〜雨、雪〜大雪 など） |
| 29 / 30 / 31 | 浮遊じん / 砂ぼこり / 強い砂嵐 |
| 32 / 49 / 57 / 58 | 濃霧 / 強い濃霧 / 大霧 / 特に強い濃霧 |
| 53–56 | 霞（PM2.5 などのもや） |
| 99 | 不明 |

Band 11 公式文字盤の天気アイコンは 18 枚（区切り 0/1/2/4/5/6/7/8/9/13/15/16/18/19/20/29/53/99）。一覧は reference/weather_icons_sheet.png。

## 5. 取得できないもの
- 昨日以前の履歴（必要なら Lua で文字盤ディレクトリに自分で保存する。書き込みは 1 日 1 回程度）
- カレンダー予定・通知
- ネットワーク上のデータ（バンド単体で通信不可。スマホ側アプリ＋快应用（クイックアプリ）経由の構想はある）

## 6. 測定値の信頼度（調査結果の要約、詳細は docs/07_research_log.md）
| 指標 | 信頼度 |
|---|---|
| 歩数 | 高い |
| 心拍（安静時・一定ペースの運動） | まずまず（筋トレ・急な変化は弱い） |
| 入眠・起床時刻 | だいたい合う |
| ストレス | 傾向として（発熱・飲酒・寝不足でも上がる） |
| 活力スコア | 心拍のみで計算。発熱などでも上がる |
| 深い睡眠・レム睡眠の分数 | 数値は信用しない（深い睡眠を多めに出す傾向） |


### 睡眠時間の単位の根拠（2026-12-09）

Xiaomi の健康データ API には、日単位の睡眠統計 `com.xiaomi.sleep.statistic.total_duration` を整数の分とする定義がある。文字盤の Lua キーとの対応や変換式は同資料に記載されていない。[Xiaomi のデータ型定義・第7項](https://dev.mi.com/xiaomihyperos/documentation/detail?pId=2329)

Band 9 のコミュニティ調査には `healthSleepDuration` の ID（0x2808）と値域（0～24）、数値を256倍で表す一般例がある。Band 11 標準版での睡眠キー固有の仕様を裏付ける資料としては扱わない。[4PDA の Band 9 文字盤調査](https://4pda.to/forum/index.php?showtopic=1092172&st=1920)

406版では上記2例に基づく換算を朝の表示に使用する。就寝の提案は有効な睡眠時間の整数部分が6時間未満のときに判定し、未受信は0分として扱わない。

### Band 11 標準版の日別予報（FW 4.100.179、2026-12-10）

[機種別公式 FAQ の天気 Q5–Q6](https://www.mi.com/global/support/faq/details/KA-731992/) は、Mi Fitness が気象情報を取得して同期し、Band 本体が7日間予報を表示することを説明している。手元の同版 OTA 内の vela_ap.bin を読み取り、次の文字列を確認した。以下の位置は展開した vela_ap.bin のファイル先頭からのおおよその位置。

- 0xadbf77 付近：メッセージキューからの受信、Weather_WeatherID_DAILY_FORECAST、start renew forecast daily、都市とリスト件数のログ。現在天気と時間別予報には別のメッセージ名がある。
- 0x99de38 付近：parse_protobuf、renew_forecast_daily、get_city_data_by_key、fill_event_forecast_data、update_watchface_weather_data。
- 0xad854f 付近：/data/app/weather/database.db、citykey、wdata2。DB の形式、レコード構造、日付の選択方法は未確定。
- 調査済み dataman キー一覧には翌日の最高・最低（摂氏・華氏）がある。明後日専用キーと日付を指定する Lua API は今回確認できなかった。ネイティブの処理名は Lua API の証拠にはならない。今回確認したものは静的な文字列で、関数の呼び出し順やウォッチフェイスへの転送項目の定義ではない。

追加調査：open-vela の[天気サンプルの実装](https://github.com/open-vela/packages_fe_examples/blob/52e835b9e4826d45d55db7e4304d62e9e5707e80/weather/src/pages/index/index.ux#L154-L181)の週間予報は固定データ。コメント内の外部API例も現在天気用。同期済みの本体予報をLuaから読む実装例はここにはない。

同期時の通知を調べる独立版 836419297（forecast-sync）は現在値、今日と明日の最低・最高を一画面に並べる。# はその起動中の購読コールバック回数。初回配信も数える。スマホ再接続前後で表示を比較し、観測時点の本体予報と照合する。-- #0、INVALID、0 C を区別する。実機結果は未取得。

#### 2026-12-11 公開仕様・実装の再照合（実機試験なし）

- Mi-Create の [sources.json（d7aa9e6）](https://github.com/ooflet/Mi-Create/blob/d7aa9e682d43a2454363dbaaba809125901f7b06/src/data/sources.json) では翌日最高 1833・最低 2033 は Band 8 Pro、Band 9 Pro、Watch S3 等の FPRJ 用ID。Band 10標準の定義には両IDがなく、Band 11の機種別項目もない。上表のIDは機種横断の候補値として扱う。
- [Gadgetbridge の XiaomiWeatherService.sendDailyForecast](https://codeberg.org/Freeyourgadget/Gadgetbridge/src/branch/master/app/src/main/java/nodomain/freeyourgadget/gadgetbridge/service/devices/xiaomi/services/XiaomiWeatherService.java) は今日を先頭に、続く最大6日を ForecastEntries として送信。各日の temperatureRange.from に最高、to に最低を入れる。Xiaomi系通信の第三者実装であり、Band 11文字盤に対するLua APIの定義ではない。
- [XiaomiのVela JS天気チュートリアル](https://iot.mi.com/vela/quickapp/en/guide/start/data-fetch.html) は外部サービスの現在天気を取得する例。今回確認した公開資料には、Band 11標準のLuaから同期済みの日別予報を読む仕様や、翌日の両キーの配信条件・欠損値の定義を確認できなかった。「明日は冷える」の入力は実機で本体予報との一致が確認できるまで未検証。

2026-12-11 の版照合。Global版 4.200.086 は[配信報告（2026-11-16）](https://www.smartwatchspecifications.com/xiaomi-smart-band-11-global-version-received-its-first-ota-update/)あり。[公開アーカイブの索引](https://hrk666666.github.io/firmware-archives-public/data.json)（生成日時 2026-12-10 17:03 UTC）には同版の登録がなく、q66cn 標準版は 4.100.179 / 4.100.139。Global版の解析用パッケージは未取得。上記のキー文字列・処理名は q66cn 4.100.179 での観察に限る。
