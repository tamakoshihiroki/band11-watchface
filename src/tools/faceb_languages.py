"""案Bの言語別素材・ファイル名・独立ID。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JA = dict(days="日曜日 月曜日 火曜日 水曜日 木曜日 金曜日 土曜日".split(),
          weather="晴れ 曇り くもり 雨 雪 雷雨 霧 --".split(), steps="歩数",
          stress=["--","リラックス","ストレス ふつう","やや緊張","ストレス高"],
          hints="傘を持って 今朝は冷える 今日は暑くなる 寝る準備 深呼吸しよう 早めに寝よう 日焼け止めを".split())
EN = dict(days="Sun Mon Tue Wed Thu Fri Sat".split(),
          weather="Clear Cloudy Overcast Rain Snow Storm Fog --".split(), steps="Steps",
          stress=["--","Relaxed","Normal stress","Elevated stress","High stress"],
          hints=["Take an umbrella","Cold morning","Hot today","Get ready for bed","Breathe slowly","Sleep earlier","Use sunscreen"])
ZH_HANS = dict(days="周日 周一 周二 周三 周四 周五 周六".split(),
               weather="晴 多云 阴 雨 雪 雷雨 雾 --".split(), steps="步数",
               stress=["--","放松","压力正常","压力偏高","压力高"],
               hints="记得带伞 今早偏冷 今天炎热 准备睡觉 深呼吸 早点休息 注意防晒".split())
ZH_HANT = dict(days="週日 週一 週二 週三 週四 週五 週六".split(),
               weather="晴 多雲 陰 雨 雪 雷雨 霧 --".split(), steps="步數",
               stress=["--","放鬆","壓力正常","壓力偏高","壓力高"],
               hints="記得帶傘 今早偏冷 今天炎熱 準備就寢 深呼吸 早點休息 注意防曬".split())
REMAINING = {"ja": ("あと", "歩"), "en": ("Steps left: ", ""),
             "zh-Hans": ("还差", "步"), "zh-Hant": ("還差", "步")}
LABELS = {"ja":JA, "en":EN, "zh-Hans":ZH_HANS, "zh-Hant":ZH_HANT}
FONTS = {"ja":"notojp", "en":"outfit", "zh-Hans":"notosc", "zh-Hant":"nototc"}
IDS = {"ja":("836419295","836419296"), "en":("836419298","836419299"),
       "zh-Hans":("836419300","836419301"), "zh-Hant":("836419302","836419303"),
       "auto":("836419325","836419305")}


def output_dir(lang):
    return ROOT / "build/face-b" if lang=="ja" else ROOT / "build" / ("face-b-"+lang)


def filename(lang, aod=False):
    stem = "band11-face-b-rain" if lang=="ja" else "band11-face-b-"+lang
    return stem + ("-aod.face" if aod else ".face")


def preview_path(lang):
    suffix = "" if lang in ("auto","ja") else "-"+lang
    return ROOT/"src/dashboard"/("faceb-preview"+suffix+".png")
