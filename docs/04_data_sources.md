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
| 歩数 | healthStepCount | 0821 | ✓ |
| 歩数目標 / 達成率 | healthStepTarget / healthStepProgress | – / 1021 | |
| 心拍 | healthHeartRate | 0822 | ✓ |
| ストレス（0–100） | healthPressureIndex | 0826 | ✓ |
| 中・高強度の活動時間 / 達成率 / 目標 | healthExerciseDuration / healthExerciseProgress / healthExerciseTarget | 0829 / 1029 / – | （推定） |
| 睡眠時間 | healthSleepDuration / healthSleepDurationMinute | 0828 | |
| 睡眠スコア / 質 / 目標達成度 | healthSleepScore / healthSleepQuality / healthSleepTargetProgress | 1028 / 2028 / 1828 | |
| 活力スコア（今日 / 7 日） | healthMiscTodayVitalityValue / healthMiscSevenDaysVitalityValue | （公式文字盤に選択肢なし） | |
| 天気の種類 | weatherCurrentWeather（weatherCondition もあり） | 3031 | |
| 気温 | weatherCurrentTemperature | 2031 | |
| 湿度 | weatherCurrentHumidity | 2831 | |
| AQI / レベル | weatherCurrentAirQualityIndex / weatherCurrentAirQualityLevel | 5031 / 5831 | |
| UV | weatherCurrentUVIndex | 7831 | |
| 降水確率 | weatherCurrentChanceOfRain | 6031 | |
| 明日の最低 / 最高気温 | weatherTomorrowTemperatureMin / Max | 2033 / 1833 | |
| 今日の最低 / 最高気温 | weatherTodayTemperatureMin / Max | 2032 / 1832 | |
| 日の出 / 日の入り | weatherCurrentSunRise(Hour/Minute) / weatherCurrentSunSet(Hour/Minute) | 209031 系 | |
| バッテリー / 充電中 | systemStatusBattery / systemStatusCharge | 0841 / 1041 | ✓ / |

### 2.2 その他のキー（抜粋）
- 健康：healthCalorie / healthCalorieProgress / healthCalorieTarget / healthCalorieValue、healthStandCount / Progress / Target、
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
