# デザイン案のソース（Claude Design キャンバス）

| ファイル | 内容 |
|---|---|
| FaceB.dc.html | 案B 単体（最初に実装する案）。renderVals() に表示ロジック（ひとこと・ストレス・バッテリー）の原型あり |
| Face.dc.html | 案A 単体 |
| MainB.dc.html / Main.dc.html | 天気 7 種 × 時間帯 3 種の一覧ボード |
| canvas.json | キャンバスのボード配置 |

- 独自のテンプレート形式（`{{変数}}`、`<sc-if>`、`<dc-import>`）で、このままブラウザで開いても表示されない。
  レイアウト・色・ロジックの参照用。数値は docs/03_design_spec.md に書き出してある。
- 背景画像は `/_blob/<id>` で参照している。対応するファイルは assets/bg_layers/canvas/：
  sky-day=sky_day.png, sky-dusk=sky_dusk.png, sky-night=sky_night.png, cel-sun=sun.png, cel-moon=moon.png,
  tint-dusk / tint-night, wx-partly / overcast / rain / thunder / snow / fog = wx_*.png
- 見た目はキャンバスで確認：https://claude.ai/artifact/BZcqX11n8W7ZwxQx7pGPS8（オーナーのみ閲覧可。開発エージェントは開けないので、
  docs/03_design_spec.md と assets/bg_layers/preview/contact_sheet.png を使う）
