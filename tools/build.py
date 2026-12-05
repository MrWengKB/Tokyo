#!/usr/bin/env python3
"""生成东京亲子行程网站的静态页面。
用法：python3 tools/build.py  （在仓库根目录运行）
修改行程内容请编辑本文件中的 NAMES / SPOTS / DAYS，然后重新运行。
"""
import html
import os
import re
from urllib.parse import quote
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GA_ID = "G-LVJJ4GY9FC"

# ---------------------------------------------------------------------------
# 名称表：key -> (中文名, 日文名或None, 平假名读音或None)
# 规则：中文名（日文名・平假名）；日文与中文相同则只附平假名；无汉字则不附读音。
# ---------------------------------------------------------------------------
NAMES = {
    "narita": ("成田机场", "成田空港", "なりたくうこう"),
    "t1": ("第1航站楼", "第1ターミナル", "だいいちターミナル"),
    "limo": ("利木津巴士", "リムジンバス", None),
    "tcat": ("T-CAT", "東京シティエアターミナル", "とうきょうシティエアターミナル"),
    "hakozaki": ("箱崎", None, "はこざき"),
    "keycorpo": ("公寓", None, None),
    "morishita": ("森下站", "森下駅", "もりしたえき"),
    "oedo": ("都营大江户线", "都営大江戸線", "とえいおおえどせん"),
    "shinjukuline": ("都营新宿线", "都営新宿線", "とえいしんじゅくせん"),
    "hanzomon": ("半藏门线", "半蔵門線", "はんぞうもんせん"),
    "kiyosumi": ("清澄白河", None, "きよすみしらかわ"),
    "kiyosumist": ("清澄白河站", "清澄白河駅", "きよすみしらかわえき"),
    "kiyosumigarden": ("清澄庭园", "清澄庭園", "きよすみていえん"),
    "ryotei": ("凉亭", "涼亭", "りょうてい"),
    "oshiage": ("押上站", "押上駅", "おしあげえき"),
    "skytree": ("东京晴空塔", "東京スカイツリー", "とうきょうスカイツリー"),
    "tembo": ("天望甲板", "天望デッキ", "てんぼうデッキ"),
    "solamachi": ("东京晴空街道", "東京ソラマチ", "とうきょうソラマチ"),
    "sumidaaq": ("墨田水族馆", "すみだ水族館", "すみだすいぞくかん"),
    "asakusa": ("浅草", None, "あさくさ"),
    "asakusast": ("浅草站", "浅草駅", "あさくさえき"),
    "sensoji": ("浅草寺", None, "せんそうじ"),
    "kaminarimon": ("雷门", "雷門", "かみなりもん"),
    "nakamise": ("仲见世商店街", "仲見世通り", "なかみせどおり"),
    "kuramae": ("藏前站", "蔵前駅", "くらまええき"),
    "azumabashi": ("吾妻桥", "吾妻橋", "あづまばし"),
    "asakusapier": ("浅草码头", "浅草乗船場", "あさくさじょうせんじょう"),
    "tokyocruise": ("东京都观光汽船", "東京都観光汽船", "とうきょうとかんこうきせん"),
    "hotaluna": ("Hotaluna号", "ホタルナ", None),
    "emeraldas": ("Emeraldas号", "エメラルダス", None),
    "mizube": ("东京水边线", "東京水辺ライン", "とうきょうみずべライン"),
    "odaiba": ("台场", "お台場", "おだいば"),
    "odaibapark": ("台场海滨公园", "お台場海浜公園", "おだいばかいひんこうえん"),
    "gundam": ("独角兽高达立像", "実物大ユニコーンガンダム立像", "じつぶつだいユニコーンガンダムりつぞう"),
    "yurikamome": ("百合海鸥线", "ゆりかもめ", None),
    "daibast": ("台场站", "台場駅", "だいばえき"),
    "shiodome": ("汐留", None, "しおどめ"),
    "shiodomest": ("汐留站", "汐留駅", "しおどめえき"),
    "caretta": ("汐留Caretta", "カレッタ汐留", "カレッタしおどめ"),
    "shinbashi": ("新桥", "新橋", "しんばし"),
    "slplaza": ("新桥站SL广场", "新橋駅前SL広場", "しんばしえきまえエスエルひろば"),
    "nakadori": ("丸之内仲通", "丸の内仲通り", "まるのうちなかどおり"),
    "midtown": ("东京中城", "東京ミッドタウン", "とうきょうミッドタウン"),
    "hibiyamidtown": ("东京中城日比谷", "東京ミッドタウン日比谷", "とうきょうミッドタウンひびや"),
    "meijijingu": ("明治神宫", "明治神宮", "めいじじんぐう"),
    "harajuku": ("原宿", None, "はらじゅく"),
    "harajukust": ("原宿站", "原宿駅", "はらじゅくえき"),
    "meijijingumaest": ("明治神宫前站", "明治神宮前〈原宿〉駅", "めいじじんぐうまえ〈はらじゅく〉えき"),
    "nishisando": ("西参道", None, "にしさんどう"),
    "minamisando": ("南参道", None, "みなみさんどう"),
    "jingubashi": ("神宫桥", "神宮橋", "じんぐうばし"),
    "takeshita": ("竹下通", "竹下通り", "たけしたどおり"),
    "yoyogi": ("代代木公园", "代々木公園", "よよぎこうえん"),
    "omotesando": ("表参道", None, "おもてさんどう"),
    "roppongi": ("六本木", None, "ろっぽんぎ"),
    "roppongist": ("六本木站", "六本木駅", "ろっぽんぎえき"),
    "hills": ("六本木新城", "六本木ヒルズ", "ろっぽんぎヒルズ"),
    "keyakizaka": ("榉树坂", "けやき坂", "けやきざか"),
    "cityview": ("东京城市观景台", "東京シティビュー", "とうきょうシティビュー"),
    "eastgarden": ("皇居东御苑", "皇居東御苑", "こうきょひがしぎょえん"),
    "otemon": ("大手门", "大手門", "おおてもん"),
    "otemachi": ("大手町站", "大手町駅", "おおてまちえき"),
    "tokyost": ("东京站", "東京駅", "とうきょうえき"),
    "yaesu": ("八重洲口", None, "やえすぐち"),
    "ichibangai": ("东京站一番街", "東京駅一番街", "とうきょうえきいちばんがい"),
    "charastreet": ("东京动漫人物街", "東京キャラクターストリート", "とうきょうキャラクターストリート"),
    "nihonbashi": ("日本桥", "日本橋", "にほんばし"),
    "mitsukoshi": ("日本桥三越本店", "日本橋三越本店", "にほんばしみつこしほんてん"),
    "mitsukoshimae": ("三越前站", "三越前駅", "みつこしまええき"),
    "ginza": ("银座", "銀座", "ぎんざ"),
    "hokoten": ("步行者天国", "歩行者天国", "ほこうしゃてんごく"),
    "chuodori": ("中央通", "中央通り", "ちゅうおうどおり"),
    "harumidori": ("晴海通", "晴海通り", "はるみどおり"),
    "hakuhinkan": ("博品馆玩具店", "博品館TOY PARK", "はくひんかんトイパーク"),
    "disney": ("东京迪士尼乐园", "東京ディズニーランド", "とうきょうディズニーランド"),
    "maihama": ("舞滨站", "舞浜駅", "まいはまえき"),
    "tsukishima": ("月岛站", "月島駅", "つきしまえき"),
    "yurakucho": ("有乐町线", "有楽町線", "ゆうらくちょうせん"),
    "shinkiba": ("新木场站", "新木場駅", "しんきばえき"),
    "keiyo": ("JR京叶线", "JR京葉線", "ジェイアールけいようせん"),
    "puroland": ("三丽鸥彩虹乐园", "サンリオピューロランド", None),
    "tamacenter": ("京王多摩中心站", "京王多摩センター駅", "けいおうたまセンターえき"),
    "sagamihara": ("京王相模原线", "京王相模原線", "けいおうさがみはらせん"),
    "chofu": ("调布站", "調布駅", "ちょうふえき"),
    "hashimoto": ("桥本", "橋本", "はしもと"),
    "shinjuku": ("新宿", None, "しんじゅく"),
    "shinjukust": ("新宿站", "新宿駅", "しんじゅくえき"),
    "tocho": ("东京都厅展望室", "東京都庁展望室", "とうきょうとちょうてんぼうしつ"),
    "ueno": ("上野", None, "うえの"),
    "uenopark": ("上野恩赐公园", "上野恩賜公園", "うえのおんしこうえん"),
    "uenozoo": ("上野动物园", "恩賜上野動物園", "おんしうえのどうぶつえん"),
    "omotemon": ("表门", "表門", "おもてもん"),
    "kahaku": ("国立科学博物馆", "国立科学博物館", "こくりつかがくはくぶつかん"),
    "ameyoko": ("阿美横町", "アメ横", "アメよこ"),
    "rikugien": ("六义园", "六義園", "りくぎえん"),
    "tsutaya": ("银座茑屋书店", "銀座 蔦屋書店", "ぎんざ つたやしょてん"),
    "kinokuniya": ("纪伊国屋书店新宿本店", "紀伊國屋書店 新宿本店", "きのくにやしょてん しんじゅくほんてん"),
    "shinjukusanchome": ("新宿三丁目站", "新宿三丁目駅", "しんじゅくさんちょうめえき"),
    "yokohama": ("横滨", "横浜", "よこはま"),
    "shinkansen": ("东海道新干线", "東海道新幹線", "とうかいどうしんかんせん"),
    "shinyokohama": ("新横滨站", "新横浜駅", "しんよこはまえき"),
    "blueline": ("横滨地铁蓝线", "横浜市営地下鉄ブルーライン", "よこはましえいちかてつブルーライン"),
    "sakuragicho": ("樱木町站", "桜木町駅", "さくらぎちょうえき"),
    "aircabin": ("横滨空中缆车", "YOKOHAMA AIR CABIN", None),
    "ungapark": ("运河公园站", "運河パーク駅", "うんがパークえき"),
    "akarenga": ("横滨红砖仓库", "横浜赤レンガ倉庫", "よこはまあかレンガそうこ"),
    "akaikutsu": ("红鞋观光巴士", "あかいくつ", None),
    "yamashitapark": ("山下公园", "山下公園", "やましたこうえん"),
    "hikawamaru": ("冰川丸", "氷川丸", "ひかわまる"),
    "marinetower": ("横滨海洋塔", "横浜マリンタワー", "よこはまマリンタワー"),
    "chukagai": ("横滨中华街", "横浜中華街", "よこはまちゅうかがい"),
    "ishikawacho": ("石川町站", "石川町駅", "いしかわちょうえき"),
    "keihintohoku": ("JR京滨东北线", "JR京浜東北線", "ジェイアールけいひんとうほくせん"),
    "tokaidoline": ("JR东海道线", "JR東海道線", "ジェイアールとうかいどうせん"),
    "rikugienshomon": ("六义园正门", "六義園 正門", "りくぎえん せいもん"),
    "komagomest": ("驹込站", "駒込駅", "こまごめえき"),
    "okachimachist": ("御徒町站", "御徒町駅", "おかちまちえき"),
    "uenookachimachi": ("上野御徒町站", "上野御徒町駅", "うえのおかちまちえき"),
    "monzen": ("门前仲町", "門前仲町", "もんぜんなかちょう"),
    "monzenst": ("门前仲町站", "門前仲町駅", "もんぜんなかちょうえき"),
    "fudodo": ("深川不动堂", "深川不動堂", "ふかがわふどうどう"),
    "tomioka": ("富冈八幡宫", "富岡八幡宮", "とみおかはちまんぐう"),
    "goma": ("护摩祈祷", "護摩祈祷", "ごまきとう"),
    "fukagawameshi": ("深川饭", "深川めし", "ふかがわめし"),
    "kiyosumidori": ("清澄通", "清澄通り", "きよすみどおり"),
    "kaminarimondori": ("雷门通", "雷門通り", "かみなりもんどおり"),
    "uchibori": ("内堀通", "内堀通り", "うちぼりどおり"),
    "meijidori": ("明治通", "明治通り", "めいじどおり"),
    "kasugadori": ("春日通", "春日通り", "かすがどおり"),
    "eitaidori": ("永代通", "永代通り", "えいたいどおり"),
    "shibuyakoendori": ("涩谷公园通", "渋谷公園通り", "しぶやこうえんどおり"),
    "uenozoomae": ("上野动物园前", "上野動物園前", "うえのどうぶつえんまえ"),
    "nishisandoguchi": ("明治神宫西参道口", "明治神宮 西参道口", "めいじじんぐう にしさんどうぐち"),
    "chiyoda": ("千代田线", "千代田線", "ちよだせん"),
    "nogizaka": ("乃木坂站", "乃木坂駅", "のぎざかえき"),
    "yamanote": ("JR山手线", "JR山手線", "ジェイアールやまのてせん"),
    "ginzaline": ("银座线", "銀座線", "ぎんざせん"),
    "hibiya": ("日比谷线", "日比谷線", "ひびやせん"),
    "iwamotocho": ("岩本町站", "岩本町駅", "いわもとちょうえき"),
    "ningyocho": ("人形町站", "人形町駅", "にんぎょうちょうえき"),
    "tochomae": ("都厅前站", "都庁前駅", "とちょうまええき"),
    "sumidagawa": ("隅田川", None, "すみだがわ"),
    "rainbow": ("彩虹桥", "レインボーブリッジ", None),
    "liberty": ("自由女神像", "自由の女神像", "じゆうのめがみぞう"),
    "hinode": ("日之出栈桥", "日の出桟橋", "ひのでさんばし"),
    "sumidaline": ("隅田川线", "隅田川ライン", "すみだがわライン"),
    "marunouchi": ("丸之内", "丸の内", "まるのうち"),
    "edojo": ("江户城", "江戸城", "えどじょう"),
    "tenshudai": ("天守台", None, "てんしゅだい"),
    "ninomaru": ("二之丸庭园", "二の丸庭園", "にのまるていえん"),
    "tokyotower": ("东京塔", "東京タワー", "とうきょうタワー"),
    "uenost": ("上野站", "上野駅", "うえのえき"),
    "uenokoenguchi": ("上野站公园口", "上野駅公園口", "うえのえきこうえんぐち"),
    "chikyukan": ("地球馆", "地球館", "ちきゅうかん"),
    "nihonkan": ("日本馆", "日本館", "にほんかん"),
    "hachiko": ("忠犬八公", "忠犬ハチ公", "ちゅうけんハチこう"),
    "isopbashi": ("伊索桥", "いそっぷ橋", "いそっぷばし"),
    "yaesuchuo": ("八重洲中央口", None, "やえすちゅうおうぐち"),
    "tennyo": ("天女像", "天女（まごころ）像", "てんにょ（まごころ）ぞう"),
    "ginza4": ("银座四丁目", "銀座四丁目", "ぎんざよんちょうめ"),
    "ginza8": ("银座八丁目", "銀座八丁目", "ぎんざはっちょうめ"),
    "hirokoji": ("上野广小路", "上野広小路", "うえのひろこうじ"),
    "puroroad": ("Puro大道", "ピューロード", None),
    "daimon": ("大门", "大門", "だいもん"),
    "ryogoku": ("两国", "両国", "りょうごく"),
    "skytreetown": ("东京晴空塔城", "東京スカイツリータウン", "とうきょうスカイツリータウン"),
    "odakyu": ("小田急百货", "小田急百貨店", "おだきゅうひゃっかてん"),
    "keiodept": ("京王百货", "京王百貨店", "けいおうひゃっかてん"),
    "keioline": ("京王线", "京王線", "けいおうせん"),
    "busterminal": ("东京迪士尼乐园巴士总站", "東京ディズニーランド・バスターミナル", "とうきょうディズニーランド・バスターミナル"),
    "tokyobay": ("东京湾", "東京湾", "とうきょうわん"),
    "odaibaparkst": ("台场海滨公园站", "お台場海浜公園駅", "おだいばかいひんこうえんえき"),
    "metrohat": ("Metro Hat", "メトロハット", None),
    "sankaku": ("参拜者停车场", "参拝者駐車場", "さんぱいしゃちゅうしゃじょう"),
    "honden": ("本殿", None, "ほんでん"),
    "keiseiueno": ("京成上野站", "京成上野駅", "けいせいうえのえき"),
    "hireplace": ("包车・专车上车处", "ハイヤー乗り場", "ハイヤーのりば"),
    "minamiguchi": ("南口", None, "みなみぐち"),
    "kitaguchi": ("北口", None, "きたぐち"),
    "bakuroyokoyama": ("马喰横山站", "馬喰横山駅", "ばくろよこやまえき"),
    "higashinihombashi": ("东日本桥站", "東日本橋駅", "ひがしにほんばしえき"),
    "itoya": ("伊东屋", "伊東屋", "いとうや"),
    "ginza1st": ("银座一丁目站", "銀座一丁目駅", "ぎんざいっちょうめえき"),
    "ginza4cross": ("银座四丁目路口", "銀座四丁目交差点", "ぎんざよんちょうめこうさてん"),
    "norakuro": ("高桥のらくろード商店街", "高橋のらくろード", "たかばしのらくろード"),
    "takabashi": ("高桥", "高橋", "たかばし"),
    "onagigawa": ("小名木川", None, "おなぎがわ"),
    "fukagawaedo": ("深川江户资料馆", "深川江戸資料館", "ふかがわえどしりょうかん"),
    "shiryokandori": ("深川资料馆通商店街", "深川資料館通り商店街", "ふかがわしりょうかんどおりしょうてんがい"),
    "kiyosubashi": ("清洲桥", "清洲橋", "きよすばし"),
    "sumidaterrace": ("隅田川步道", "隅田川テラス", "すみだがわテラス"),
    "kiyosumipark": ("清澄公园", "清澄公園", "きよすみこうえん"),
    "kamehiroba": ("乌龟广场", "カメの広場", "カメのひろば"),
    "mohri": ("毛利庭园", "毛利庭園", "もうりていえん"),
    "plaza66": ("66广场", "66プラザ", None),
    "ooyane": ("大屋顶广场", "大屋根プラザ", "おおやねプラザ"),
    "aocruise": ("浅草・台场游船", "浅草・お台場クルーズ", "あさくさ・おだいばクルーズ"),
    "edo": ("江户", "江戸", "えど"),
    "hondo": ("本堂", None, "ほんどう"),
    "sanrio": ("三丽鸥", "サンリオ", None),
    "pokemon": ("宝可梦", "ポケモン", None),
    "ghibli": ("吉卜力", "スタジオジブリ", None),
    "tokyo": ("东京", "東京", "とうきょう"),
    "omotesandoguchi": ("表参道口", None, "おもてさんどうぐち"),
}


KANJI_ONLY = re.compile(r"^[\u3005\u4e00-\u9fff\uf900-\ufaff ]+$")


def is_kanji_only(key):
    zh, ja, kana = NAMES[key]
    word = ja or zh
    return bool(kana) and bool(KANJI_ONLY.match(word))


KANJI_RUN = re.compile(r"[々一-鿿豈-﫿]+")

# 单字读音（含连浊、促音等变体）。逐字注音时用回溯法对齐整串读音。
KANJI_READ = {
    "一": "いち", "丁": "ちょう", "三": "みつ さん み", "上": "うえ あげ", "下": "した", "不": "ふ", "世": "せ",
    "両": "りょう", "中": "ちゅう なか", "丸": "まる", "乃": "の", "乗": "じょう の", "二": "に", "交": "こう",
    "京": "きょう けい", "亭": "てい", "人": "にん", "代": "よ たい だい", "仲": "なか", "伊": "い", "像": "ぞう",
    "光": "こう", "八": "や はっ はち", "公": "こう", "六": "ろっ ろく", "内": "うち", "出": "で", "利": "り",
    "前": "まえ ぜん", "動": "どう", "千": "ち せん", "半": "はん", "南": "みなみ", "博": "はく", "原": "はら ばら",
    "参": "さん", "口": "ぐち くち", "台": "だい", "名": "な", "品": "ひん", "商": "しょう", "営": "えい",
    "四": "よん", "国": "ごく こく くに", "園": "えん", "地": "ち", "坂": "ざか さか", "城": "じょう", "堀": "ぼり ほり",
    "堂": "どう", "場": "じょう ば", "多": "た", "大": "おお だい たい", "天": "てん", "央": "おう", "女": "にょ め",
    "学": "がく", "守": "しゅ", "実": "じつ", "室": "しつ", "宮": "ぐう", "宿": "じゅく", "富": "とみ", "寺": "じ",
    "小": "こう こ お しょう", "居": "きょ い", "屋": "や", "展": "てん", "山": "やま", "岡": "おか", "岩": "いわ",
    "島": "しま じま", "崎": "ざき さき", "川": "がわ かわ", "差": "さ", "布": "ふ", "幡": "まん", "庁": "ちょう",
    "広": "ひろ", "店": "てん", "座": "ざ", "庭": "てい", "形": "ぎょう", "徒": "かち", "御": "お ご ぎょ",
    "忠": "ちゅう", "急": "きゅう", "恩": "おん", "成": "なり せい", "戸": "ど と", "手": "て", "押": "おし",
    "拝": "ぱい はい", "摩": "ま", "料": "りょう", "新": "しん", "日": "ひ に にっ", "明": "めい", "春": "はる",
    "晴": "はる", "月": "つき", "有": "ゆう", "望": "ぼう", "木": "ぎ き", "本": "ほん ぽん もと ぼん", "東": "とう ひがし",
    "根": "ね", "桟": "さん", "森": "もり", "楽": "らく", "模": "み", "横": "よこ", "橋": "ばし はし", "歩": "ほ",
    "殿": "でん", "比": "び", "毛": "もう", "水": "みず すい", "永": "えい", "汐": "しお", "江": "え", "汽": "き",
    "河": "かわ", "治": "じ", "洲": "す", "浅": "あさ せん", "浜": "ひん はま", "海": "かい み", "涼": "りょう",
    "深": "ふか", "清": "きよ", "渋": "しぶ", "港": "こう", "湾": "わん", "澄": "すみ", "点": "てん", "物": "ぶつ",
    "犬": "けん", "王": "おう", "球": "きゅう", "田": "だ た", "由": "ゆう", "町": "ちょう まち", "留": "どめ",
    "番": "ばん", "白": "しら", "百": "ひゃっ ひゃく", "皇": "こう", "目": "め", "相": "さが", "祈": "き",
    "祷": "とう", "神": "じん がみ かみ", "科": "か", "空": "くう", "立": "りつ", "竹": "たけ", "第": "だい",
    "箱": "はこ", "線": "せん", "者": "しゃ", "自": "じ", "舞": "まい", "船": "せん", "苑": "えん",
    "草": "くさ そう", "葉": "よう", "蔵": "ぞう くら", "行": "こう", "街": "がい", "表": "おもて", "西": "にし",
    "見": "み", "観": "かん", "調": "ちょう", "護": "ご", "谷": "や", "貨": "か", "資": "し", "賜": "し",
    "越": "こし", "路": "じ ろ", "車": "しゃ", "辺": "べ", "通": "どお とお", "道": "どう", "都": "と",
    "重": "え", "野": "の", "銀": "ぎん", "門": "もん", "隅": "すみ", "雷": "かみなり", "館": "かん", "駅": "えき",
    "駐": "ちゅう", "高": "たか", "北": "きた", "衆": "しゅう", "魚": "うお", "洋": "よう", "酒": "ざか さか さけ", "漢": "かん", "定": "てい", "目": "め", "代": "よ たい だい", "菜": "さい", "興": "こう", "隆": "りゅう", "桃": "とう", "華": "か", "万": "まん", "年": "ねん", "麺": "めん", "打": "うち", "処": "どころ", "福": "ふく", "太": "た", "郎": "ろう", "家": "や", "松": "まつ", "食": "しょく", "杉": "すぎ", "族": "ぞく", "馬": "ばく ば", "喰": "ろ くろ", "妻": "づま", "吾": "あ", "1": "いち",
}
KANJI_READ.setdefault("吉", "よし きち")
KANJI_READ.setdefault("正", "せい しょう")
KANJI_READ.setdefault("製", "せい")
KANJI_READ.setdefault("鍵", "かぎ")
KANJI_READ.setdefault("所", "じょ しょ どころ")
KANJI_READ = {k: v.split() for k, v in KANJI_READ.items()}
# 拆不开的熟字训：整组注音
KANJI_GROUPS = {"代々": "よよ", "吾妻": "あづま", "春日": "かすが", "山手": "やまのて", "六義": "りくぎ", "駒込": "こまごめ"}

# 含英文字母、无法自动对齐读音的名称，手动指定 (文字, 读音或None)
RUBY_OVERRIDE = {
    "t1": [("第1", "だいいち"), ("ターミナル", None)],
    "keiyo": [("JR", None), ("京葉線", "けいようせん")],
    "yamanote": [("JR", None), ("山手線", "やまのてせん")],
    "slplaza": [("新橋駅前", "しんばしえきまえ"), ("SL", None), ("広場", "ひろば")],
    "hakuhinkan": [("博品館", "はくひんかん"), ("TOY PARK", None)],
    "yokohama": [("横浜", "よこはま")],
    "tsutaya": [("銀座", "ぎんざ"), (" ", None), ("蔦屋書店", "つたやしょてん")],
    "kinokuniya": [("紀伊國屋書店", "きのくにやしょてん"), (" ", None), ("新宿本店", "しんじゅくほんてん")],
    "shinjukusanchome": [("新宿三丁目駅", "しんじゅくさんちょうめえき")],
    "shinkansen": [("東海道新幹線", "とうかいどうしんかんせん")],
    "ginza1st": [("銀座一丁目駅", "ぎんざいっちょうめえき")],
    "hibiyamidtown": [("東京", "とうきょう"), ("ミッドタウン", None), ("日比谷", "ひびや")],
    "shinyokohama": [("新横浜駅", "しんよこはまえき")],
    "blueline": [("横浜市営地下鉄", "よこはましえいちかてつ"), ("ブルーライン", None)],
    "sakuragicho": [("桜木町駅", "さくらぎちょうえき")],
    "ungapark": [("運河", "うんが"), ("パーク", None), ("駅", "えき")],
    "akarenga": [("横浜", "よこはま"), ("赤", "あか"), ("レンガ", None), ("倉庫", "そうこ")],
    "hikawamaru": [("氷川丸", "ひかわまる")],
    "marinetower": [("横浜", "よこはま"), ("マリンタワー", None)],
    "chukagai": [("横浜中華街", "よこはまちゅうかがい")],
    "ishikawacho": [("石川町駅", "いしかわちょうえき")],
    "keihintohoku": [("JR", None), ("京浜東北線", "けいひんとうほくせん")],
    "tokaidoline": [("JR", None), ("東海道線", "とうかいどうせん")],
}


def mono_segments(text, reading):
    """逐字对齐：返回 [(文字, 读音或None)]；对不上时返回 None。"""
    groups = sorted(KANJI_GROUPS, key=len, reverse=True)

    def go(i, j):
        if i == len(text):
            return [] if j == len(reading) else None
        for g in groups:
            if text.startswith(g, i) and reading.startswith(KANJI_GROUPS[g], j):
                rest = go(i + len(g), j + len(KANJI_GROUPS[g]))
                if rest is not None:
                    return [(g, KANJI_GROUPS[g])] + rest
        c = text[i]
        if c in KANJI_READ:
            for r in KANJI_READ[c]:
                if reading.startswith(r, j):
                    rest = go(i + 1, j + len(r))
                    if rest is not None:
                        return [(c, r)] + rest
            return None
        if j < len(reading) and reading[j] == c:
            rest = go(i + 1, j + 1)
            return None if rest is None else [(c, None)] + rest
        return None

    return go(0, 0)


def ruby_segments(key):
    zh, ja, kana = NAMES[key]
    if key in RUBY_OVERRIDE:
        out = []
        for t, r in RUBY_OVERRIDE[key]:
            out += (mono_segments(t, r) or [(t, r)]) if r else [(t, None)]
        return out
    word = ja or zh
    if not kana:
        return None
    segs = mono_segments(word, kana)
    if segs is None:
        print("⚠️ 读音无法逐字对齐：", key, word, kana)
    return segs


def ruby_html(segs):
    out = ""
    for text, rt in segs:
        out += f'<ruby class="nm">{text}<rt>{rt}</rt></ruby>' if rt else text
    return out


def fmt_name(key):
    zh, ja, kana = NAMES[key]
    if is_kanji_only(key):
        # 纯汉字：用日文汉字，逐字标注平假名
        word = ja or zh
        segs = ruby_segments(key)
        return ruby_html(segs) if segs else f'<ruby class="nm">{word}<rt>{kana}</rt></ruby>'
    if ja and ja != zh:
        if KANJI_RUN.search(ja):
            segs = ruby_segments(key)
            if segs:
                return f'<span class="zh">{zh}</span><span class="jp">（{ruby_html(segs)}）</span>'
            return f'<span class="zh">{zh}</span><span class="jp">（{ja}・{kana}）</span>'
        return f'<span class="zh">{zh}</span><span class="jp">（{ja}）</span>'
    return f'<span class="zh">{zh}</span>'


def render(text):
    """把 [[key]] 替换成带日文/假名的名称。"""
    return re.sub(r"\[\[(\w+)\]\]", lambda m: fmt_name(m.group(1)), text)


def plain(text):
    """标题等纯文本场合：纯汉字名用日文汉字，其余用中文名。"""
    def one(m):
        k = m.group(1)
        zh, ja, _ = NAMES[k]
        return (ja or zh) if is_kanji_only(k) else zh
    return re.sub(r"\[\[(\w+)\]\]", one, text)


# ---------------------------------------------------------------------------
# 行程详情数据
# map: Google 地图搜索词（日文更准）
# transit: 换乘指引（列表）  taxi: 出租车上下车点（列表）
# open: 开放时间/休息日（列表） check: 本次日期是否开放
# ticket: (是否需要买票, 说明列表)  links: [(名称, URL)]
# tips: 体力/饮食提示  alt: 替代方案（可选）
# ---------------------------------------------------------------------------
SPOTS = {
    "arrival": {
        "title": "抵达[[narita]]，坐专车去公寓",
        "when": "12月2日（周三）14:30 抵达",
        "map": "成田空港 第1ターミナル",
        "summary": "NH802 计划 14:30 抵达[[narita]][[t1]]（ANA 在南翼）。入境、取行李约 1 小时，之后坐已在 Klook 预订的专车直接到公寓，车程约 1 小时（视路况）。",
        "transit": [
            "📱 落地后马上开机，并确保能上网（漫游或 eSIM；不能马上用的话，先连机场免费 Wi-Fi，见上方），打开 Klook App 的通知。司机会用订单上的电话或平台消息联络你们，告诉你们他在哪里。",
            "取行李、过海关后，从 1 楼的[[minamiguchi]] S2 出去（ANA 在南翼，比较近；[[kitaguchi]] N2 也可以）。",
            "沿地图上的红色箭头过斑马线，走到[[hireplace]]（P-1 停车场旁）与司机会合。",
            "找不到司机：回复平台消息，或拨打订单上的联络电话。",
            "Klook 专车 16:00 接机（已登记航班号 NH802，航班提前或延误时司机会跟着调整）。",
        ],
        "taxi": [
            "上车点：[[t1]]前的[[hireplace]]（从[[minamiguchi]] S2 或[[kitaguchi]] N2 出去，过斑马线）。",
            "下车点：公寓门口（地址需输入密码查看）。",
        ],
        "open": ["Klook 专车：12/2 16:00 接机。"],
        "check": "✅ 专车已预订（Klook，16:00 接机）",
        "locked": [("car", "专车资料（司机、车牌、车辆）")],
        "extra": [("📶 手机卡不能马上上网？先连机场免费 Wi-Fi", [
            "打开手机的“设置”→“Wi-Fi”，选择 <b>FreeWiFi-NARITA</b>（也可以选 <b>FreeWiFi-NARITA(2.4G)</b>）。",
            "连上后会自动弹出连接画面，点“インターネットを利用する”（使用互联网），同意“使用条款和安全”后就能上网。看到 naritanist.net 的页面，就是连接成功。",
            "如果连接画面没有弹出：打开浏览器，输入 <b>http://jwifi.jp</b>，连接画面就会出现。",
            "如果打开后显示的是“Japan Wi-Fi auto-connect”网站：表示你已经能上网了（或者正在用手机流量）。",
            "如果显示错误画面：可能还没连上 Wi-Fi，回到第一步，确认连的是 FreeWiFi-NARITA。",
            "已连上但不好用：在 Wi-Fi 设置里把 FreeWiFi-NARITA“忽略/删除”，再重新连接一次。",
            "连上后先用 WhatsApp 告诉司机你们到了，再慢慢设置电话卡。",
            '详细说明：<a href="https://www.ntt-bp.net/column/blog/2022/07/post-90.html" target="_blank" rel="noopener">NTT-BP 的说明页 ↗</a>',
        ])],
        "images": [("img/t1-pickup-guide.jpg", "专车上车处：[[t1]]前的[[hireplace]]")],
        "ticket": (False, ["专车已预订，无需另外买票。", "备用（万一专车出问题）：[[limo]]到[[tcat]]（成人 3,100 日元，儿童半价），再打车约 10 分钟到公寓。"]),
        "links": [("成田机场官网", "https://www.narita-airport.jp/"), ("利木津巴士（备用）", "https://www.limousinebus.co.jp/")],
        "tips": ["想让孩子坐得更安全，可以先在 Klook 问能不能加增高垫（营业用车法律上不强制儿童座椅）。", "机舱里多走动、多喝水，痛风患者避免脱水。", "抵达当晚别排行程，附近吃饭、早点休息。", "交通卡在东京任何车站的售票机都能用现金充值。"],
    },
    "hotel": {
        "title": "入住公寓",
        "when": "12月2日（周三）约 17:00",
        "summary": "住的是公寓，在[[morishita]]附近。[[morishita]]有[[oedo]]和[[shinjukuline]]两条线，去[[kiyosumi]]、[[roppongi]]、[[ueno]]、[[shinjuku]]都可以一趟直达。",
        "transit": [
            "[[oedo]]：[[kiyosumist]] 1 站、[[monzenst]] 2 站、[[uenookachimachi]]约 10 分钟、[[roppongist]]约 20 分钟。",
            "[[shinjukuline]]：[[shinjukust]]约 20 分钟，并可直通京王线去[[puroland]]。",
            "车站电梯位置请用 Google 地图或站内“エレベーター”标志确认。",
        ],
        "taxi": ["公寓门口可用 GO / Uber 应用叫车。四人一辆普通出租车刚好。"],
        "open": ["约 17:00 到达（16:00 专车接机，车程约 1 小时）。入住时间 16:00 起。", "入住和退房时间以公寓的预订确认信为准；如果入住时间比到达晚，可以先请公寓帮忙寄放行李。"],
        "check": "—",
        "ticket": (False, ["无需购票。"]),
        "links": [],
        "tips": ["附近有便利店、超市，可以多买瓶装水和清淡食物备用。", '附近的店一览：<a href="nearby.html">🏪 公寓附近的便利店、超市、餐厅</a>'],
    },
    "kiyosumi": {
        "title": "散步到[[kiyosumi]]：[[kiyosumigarden]]、[[fukagawaedo]]、Blue Bottle Coffee",
        "when": "12月3日（周四）09:15–13:30",
        "map": "清澄庭園",
        "summary": "从公寓出发，经过[[norakuro]]，过[[onagigawa]]上的[[takabashi]]，一路走到[[kiyosumigarden]]，约 1 公里，全是平路。游完庭园，去旁边的[[fukagawaedo]]，看按实物大小重现的江户时代街景（室内、平地，可以走进房子里看）。之后沿[[shiryokandori]]逛到 Blue Bottle Coffee 喝咖啡、吃午饭，下午从[[kiyosumist]]坐地铁去晴空塔。",
        "transit": [
            "🚶 散步路线（约 1 公里，慢走 15–20 分钟）：公寓 → [[norakuro]]（往南，以昭和漫画小狗“のらくろ”为主题的老商店街）→ 过[[takabashi]] → 沿清澄通（[[kiyosumidori]]）往南 → [[kiyosumigarden]]正门。",
            "膝盖不舒服时：从[[morishita]]坐[[oedo]] 1 站到[[kiyosumist]]，走 A3 出口，步行约 3 分钟就到庭园；或打车约 5 分钟。",
            "[[kiyosumigarden]] → [[fukagawaedo]]：步行约 5 分钟。",
            "[[fukagawaedo]] → Blue Bottle Coffee（地址：江東区平野1-4-8）：沿[[shiryokandori]]步行约 8 分钟。",
            "下午去晴空塔：从 Blue Bottle 步行约 8 分钟到[[kiyosumist]]，坐[[hanzomon]]往押上方向，3 站到[[oshiage]]。",
            "可选：庭园西侧走 5 分钟到[[sumidaterrace]]，可以看蓝色的[[kiyosubashi]]，河边有长椅。",
        ],
        "taxi": ["下车点：[[kiyosumigarden]]正门（[[kiyosumidori]]旁）。", "上车点：[[kiyosumidori]]或 Blue Bottle 门前的道路，都可以直接拦车。"],
        "open": [
            "[[kiyosumigarden]]：9:00–17:00（16:30 停止入园），休园日为 12/29–1/1。",
            "[[fukagawaedo]]：9:30–17:00，每月有固定休馆日（以官网为准）。",
            "Blue Bottle Coffee：大约 8:00–19:00（以官网为准）。",
        ],
        "check": "✅ 12/3（周四）开放（[[fukagawaedo]]请出发前看官网休馆日）",
        "ticket": (True, [
            "[[kiyosumigarden]]：成人 150 日元、65 岁以上 70 日元、小学生及以下免费；现场买票。",
            "[[fukagawaedo]]：门票很便宜（成人约数百日元，儿童更低），现场买票（以官网为准）。",
        ]),
        "links": [("清澄庭园（东京都公园协会）", "https://www.tokyo-park.or.jp/park/kiyosumi/"), ("深川江户资料馆（GO TOKYO 介绍）", "https://www.gotokyo.org/jp/spot/631/index.html"), ("Blue Bottle Coffee Japan", "https://bluebottlecoffee.jp/")],
        "tips": [
            "[[fukagawaedo]]里有志愿者讲解，可以请他们带着看。",
            "这一区的名物[[fukagawameshi]]用的是蛤蜊，嘌呤中等，痛风患者少吃一点就好。",
            "庭园里有石矶（跳石）路段，膝盖不好的家人走旁边的平路。",
            "孩子想跑跑的话，庭园旁边就是免费的[[kiyosumipark]]草坪。",
        ],
    },
    "skytree": {
        "title": "[[skytree]]、[[sumidaaq]]、[[solamachi]]",
        "when": "12月3日（周四）13:30–19:00",
        "map": "東京スカイツリー",
        "summary": "下午先逛[[sumidaaq]]（企鹅和水母，小孩很喜欢）和[[solamachi]]（有[[sanrio]]、[[pokemon]]等商店），16:00 左右登[[tembo]]，日落约 16:30，白天和夜景都能看到。",
        "transit": [
            "[[kiyosumist]] → [[hanzomon]]（往押上方向）3 站 → [[oshiage]]，B3 出口直通商场。",
            "回程：[[oshiage]] → [[hanzomon]] → [[kiyosumist]]，换[[oedo]] 1 站回[[morishita]]；或直接打车约 15–20 分钟。",
        ],
        "taxi": ["上下车点：[[skytreetown]] 1 楼的出租车乘车处（南侧，靠近团体入口）。"],
        "open": ["[[tembo]]：10:00–22:00（最晚入场 21:00），全年无休。", "[[sumidaaq]]：大约 10:00–20:00。", "[[solamachi]]：商店 10:00–21:00，餐厅约到 23:00。"],
        "check": "✅ 12/3（周四）开放",
        "ticket": (True, ["[[tembo]]需要买票，官网可提前买指定时段的门票（价格随日期浮动，约 2,000–3,000 日元起）。", "[[sumidaaq]]需要买票，官网有电子票。"]),
        "links": [("东京晴空塔官网", "https://www.tokyo-skytree.jp/"), ("墨田水族馆", "https://www.sumida-aquarium.com/"), ("东京晴空街道", "https://www.tokyo-solamachi.jp/")],
        "tips": ["商场里有很多电梯和扶梯，不用走楼梯。", "晚饭可以在[[solamachi]] 6–7 楼吃，选清淡的定食或寿司（避开海胆、鱼子、鮟鱇鱼肝）。"],
    },
    "asakusa": {
        "title": "[[sensoji]]与[[nakamise]]",
        "when": "12月4日（周五）09:00–11:30",
        "map": "浅草寺",
        "summary": "早上 9 点前到[[kaminarimon]]，人少，拍照也方便。沿[[nakamise]]走到[[hondo]]，全程平路，约 250 米。11:30 打车去[[rikugien]]。",
        "transit": [
            "[[morishita]] → [[oedo]] 2 站到[[kuramae]]，步行约 10 分钟到[[kaminarimon]]。",
            "更省力：从公寓打车约 15 分钟（约 1,500–2,000 日元）。",
            "→ [[rikugien]]：打车约 20 分钟到[[rikugienshomon]]。",
        ],
        "taxi": ["下车点：[[kaminarimon]]前的[[kaminarimondori]]。", "上车点：[[kaminarimondori]]（[[kaminarimon]]前）路边。"],
        "open": ["[[sensoji]][[hondo]]：10 月到 3 月 6:30–17:00，寺院范围全天开放。", "[[nakamise]]商店大约 9:00/10:00–19:00。"],
        "check": "✅ 12/4（周五）开放",
        "ticket": (False, ["免费参观。"]),
        "links": [("浅草寺官网", "https://www.senso-ji.jp/")],
        "tips": ["[[hondo]]前有台阶，旁边设有无障碍坡道。", "天妇罗、荞麦面可以吃，但别点内脏类或大碗啤酒。"],
    },
    "kinokuniya": {
        "title": "[[kinokuniya]]",
        "when": "12月9日（周三）15:00–17:00",
        "map": "紀伊國屋書店 新宿本店",
        "summary": "[[tokyo]]最有名的大型综合书店，地下 1 楼到 8 楼都是书。1 楼是新书、杂志和外文书（有免税柜台），4 楼艺术书，6 楼是童书和绘本，适合孩子。逛完从书店地下直接进[[shinjukusanchome]]，坐[[shinjukuline]]一趟车回公寓，不用换乘。",
        "transit": [
            "从原宿过来：打车约 10 分钟最轻松；或从[[harajukust]]坐[[yamanote]] 2 站到[[shinjukust]]，东口步行约 3 分钟。",
            "回公寓：[[shinjukusanchome]] B7 出口地下直通书店，坐[[shinjukuline]]往本八幡方向，直达[[morishita]]（约 20 分钟，免换乘）。",
        ],
        "taxi": ["下车点：书店门口的新宿通り路边，离[[shinjukust]]东口步行约 3 分钟。"],
        "open": ["10:00–21:00，全年无休。"],
        "check": "✅ 12/9（周三）营业",
        "ticket": (False, ["免费逛；外文书和部分商品可以凭护照免税。"]),
        "links": [("纪伊国屋书店门店信息", "https://store.kinokuniya.co.jp/store/")],
        "tips": ["店里有电梯，楼层多，先定好要看的楼层再上去，少走路。", "午饭可以在地下 1 楼直通的地下街，或[[shinjukusanchome]]一带吃。"],
    },
    "cruise": {
        "title": "坐船：[[asakusa]] → [[odaiba]]",
        "when": "12月9日（周三）可选：约 13:00 开船",
        "map": "浅草 水上バス乗り場",
        "summary": "从[[asakusapier]]坐水上巴士到[[odaiba]]，约 55 分钟。沿[[sumidagawa]]穿过十几座桥，最后经过[[rainbow]]，全程坐着就能看风景。",
        "transit": [
            "从公寓：打车约 15 分钟到[[asakusapier]]；或[[oedo]] 2 站到[[kuramae]]，步行约 10 分钟。",
            "乘船处：[[azumabashi]]下游侧的[[asakusapier]]（台東区花川戸1-1-1），从[[asakusast]]（[[ginzaline]]）步行约 1 分钟。",
            "选项 A：[[tokyocruise]]（TOKYO CRUISE）的[[hotaluna]]或[[emeraldas]]，直达[[odaibapark]]。每天只有 1–2 班，船也有定期检修日，请先在官网查班次并预约。",
            "选项 B：[[mizube]]的[[aocruise]]，2026 年 10 月 17 日起复航，主要在周三到周日运营，周三可以坐。",
            "如果两家都没有合适的班次：坐[[tokyocruise]]的[[sumidaline]]到[[hinode]]，再转往[[odaiba]]的船。",
        ],
        "taxi": ["在[[odaibapark]]码头下船，台场景点之间步行或坐[[yurikamome]]即可。"],
        "open": ["[[tokyocruise]]：每天运营，但各船有检修日，以官网“本日运航状况”为准。", "[[mizube]]：主要周三到周日运营。"],
        "check": "可选：周三有船，但班次少，要坐的话先预约",
        "ticket": (True, ["需要买票，建议官网预约。参考价：[[asakusa]]→[[odaibapark]]成人约 2,000 日元，儿童半价（以官网为准）。"]),
        "links": [("TOKYO CRUISE（东京都观光汽船）", "https://www.suijobus.co.jp/"), ("东京水边线", "https://www.tokyo-park.or.jp/water/waterbus/")],
        "tips": ["12 月河上风很大，上甲板请穿厚外套、戴帽子。", "船上有座位和洗手间。"],
    },
    "odaiba": {
        "title": "[[odaiba]]：海滨公园、[[gundam]]与晚饭",
        "when": "12月9日（周三）可选：14:00–19:00",
        "map": "ダイバーシティ東京 プラザ",
        "summary": "下船后在[[odaibapark]]看看[[liberty]]和[[rainbow]]。再坐[[yurikamome]] 1 站（或打车）到 DiverCity Tokyo Plaza，看[[gundam]]，商场里可以休息。晚饭就在 DiverCity 或旁边的商场里吃，吃完直接回公寓。",
        "transit": [
            "[[odaibapark]] → DiverCity Tokyo Plaza：步行约 15 分钟；膝盖不舒服就坐[[yurikamome]]从[[odaibaparkst]]到[[daibast]]，1 站。",
            "回公寓（最省力）：打车约 20–25 分钟，在 DiverCity 2 楼出租车乘车处上车。",
            "回公寓（电车）：[[daibast]]坐[[yurikamome]]往[[shinbashi]]方向到[[shiodomest]]（约 15 分钟），换[[oedo]]往[[monzen]]方向直达[[morishita]]（约 15 分钟）。",
            "（可选）还想去[[caretta]]看圣诞装饰：同样坐到[[shiodomest]]，车站直通[[caretta]]，看完再坐[[oedo]]回公寓。",
        ],
        "taxi": ["上车点：DiverCity Tokyo Plaza 2 楼巴士/出租车乘车处。"],
        "open": ["DiverCity Tokyo Plaza：商店 10:00–21:00。", "[[gundam]]：免费观看，白天与晚上有变身/灯光演出，场次以官网为准。"],
        "check": "✅ 12/9（周三）开放",
        "ticket": (False, ["免费参观；[[yurikamome]]用交通卡刷卡乘车。"]),
        "links": [("DiverCity Tokyo Plaza", "https://mitsui-shopping-park.com/divercity-tokyo/")],
        "tips": ["这一带海鲜餐厅多，痛风患者避开虾头、鱼子、海胆，主食选面类或定食。", "晚饭早点吃（17:30 左右），吃完就回去休息。"],
    },
    "caretta": {
        "title": "（可选）[[caretta]]圣诞装饰",
        "when": "12月6日（周日）可选：逛完银座还有脚力再来",
        "map": "カレッタ汐留",
        "summary": "可选：逛完[[hakuhinkan]]如果脚力尚可，就走到[[shiodome]]看夜景，看完直接坐[[oedo]]回公寓；累了就跳过，第二天要去迪士尼。今年办的是「Caretta Christmas 2026 〜TRUE COLORS〜」，地点在[[kamehiroba]]：三棵真的冷杉树挂满镜面球，灯串延伸到周围的植物，整个广场是香槟金色调，还有心形镜子拍照点。新闻稿没有提到往年那种大型灯光配音乐表演，规模可能比往年小，所以下面附了替代方案。看完可以上 46 楼免费的 SKY VIEW 看[[tokyobay]]夜景。",
        "transit": [
            "[[hakuhinkan]]（[[ginza8]]）→ [[caretta]]：步行约 10 分钟，往[[shinbashi]]方向，路很平。累的话打车约 5 分钟。",
            "回程：[[caretta]]地下直通[[oedo]][[shiodomest]]，坐往[[monzen]]方向，直达[[morishita]]（约 15 分钟，免换乘）。",
        ],
        "taxi": ["上车点：[[caretta]] 1 楼外侧的出租车乘车处，到公寓约 15 分钟。"],
        "open": ["Caretta Christmas 2026：12 月 1 日–12 月 25 日，7:00–23:00（按大楼开放时间）。", "天气不好时部分内容可能暂停。", "新闻稿没有写灯光表演的场次。"],
        "check": "✅ 已确认举办（12/1–12/25）",
        "ticket": (False, ["广场装饰免费参观；46 楼 SKY VIEW 免费。"]),
        "links": [("Caretta 汐留官网", "https://www.caretta.jp/"), ("Caretta Christmas 2026 新闻稿（PR TIMES）", "https://prtimes.jp/main/html/rd/p/000000002.000195620.html"), ("GINZA SIX XMAS 2026 新闻稿", "https://koubo.jp/press-release/prtimes/c138594_r55"), ("HIBIYA Magic Time Illumination 2026（Walker+）", "https://www.walkerplus.com/article/1450876/")],
        "tips": ["广场装饰看 15–20 分钟就够，天冷可以先在楼里的餐厅坐着。"],
        "alt": [
            "以下都是可选，以[[hakuhinkan]]（[[ginza8]]）为起点，看体力挑一个就好，累了就直接打车回公寓。",
            "【步行约 5 分钟】GINZA SIX 屋顶庭园：往回走到 GINZA SIX，坐电梯上屋顶。今年圣诞（11/6–12/25）屋顶有艺术家 André Saraiva 的装置，还有冬季溜冰场（周末 11:00–20:30，收费，有儿童辅助滑行器），可以看银座夜景。",
            "【步行约 5 分钟】[[slplaza]]：[[hakuhinkan]]往[[shinbashi]]方向走就到。往年有蒸汽机车灯光表演，今年详情请现场确认；看完再走约 5 分钟到[[shiodomest]]坐[[oedo]]回公寓。",
            "【步行约 10 分钟，已确认】[[hibiyamidtown]]的 HIBIYA Magic Time Illumination：日比谷步道广场有约 8 米高的圣诞树，16:00–22:30 每 30 分钟一场约 90 秒的灯光音乐表演，免费；6 楼的 Park View Garden 也能看夜景。一路平路，经数寄屋桥路口过去。回程打车约 20 分钟。",
        ],
    },
    "meijijingu": {
        "title": "[[meijijingu]]",
        "when": "12月5日（周六）09:00–10:15",
        "map": "明治神宮",
        "summary": "在大片森林中的神社参拜，早上空气最好、人最少。参道是碎石路，从[[harajuku]]口走到[[honden]]约 10–15 分钟，很费膝盖。",
        "transit": [
            "[[morishita]] → [[shinjukuline]] → [[shinjukust]]（约 20 分钟）→ [[yamanote]] 2 站到[[harajukust]]，走[[omotesandoguchi]]，过[[jingubashi]]就是[[minamisando]]。",
            "最省力：从公寓打车约 35–40 分钟，请司机开到[[nishisandoguchi]]，或问司机能否开到[[sankaku]]。这样离[[honden]]近，碎石路能少走不少。",
        ],
        "taxi": ["下车点：[[nishisandoguchi]]，或[[sankaku]]（离[[honden]]最近）。", "离开：步行回[[jingubashi]]（[[harajuku]]方向），出去就是[[takeshita]]一带。"],
        "open": ["从日出开到日落，12 月约 6:40–16:00（每月不同，以官网为准）。"],
        "check": "✅ 每天开放",
        "ticket": (False, ["参拜免费。"]),
        "links": [("明治神宫官网", "https://www.meijijingu.or.jp/")],
        "tips": ["鞋底要厚、要防滑；膝盖不好的家人可以带登山杖。"],
    },
    "harajuku": {
        "title": "Cat Cafe MOCHA Harajuku",
        "when": "12月9日（周三）12:30–15:00",
        "map": "猫カフェ MOCHA 原宿店",
        "address": "東京都渋谷区神宮前1-14-25 クロスアベニュー原宿 4F",
        "summary": "Cat Cafe MOCHA Harajuku 在[[takeshita]]附近大楼的 4 楼，3 岁以上可以进，小学生及以下要家长陪同。在旁边的 SANRIO CAFE 吃完午饭再过来，累了就去[[yoyogi]]或[[omotesando]]的咖啡馆坐坐。",
        "transit": [
            "SANRIO CAFE → MOCHA：都在[[takeshita]]一带，步行约 3 分钟。",
            "注意：[[shinjuku]]和[[shibuyakoendori]]那两家 MOCHA Lounge 只接待 13 岁以上，别走错。",
            "→ [[kinokuniya]]：打车约 10 分钟；或从[[harajukust]]坐[[yamanote]] 2 站到[[shinjukust]]，东口步行约 3 分钟。",
        ],
        "taxi": ["上车点：[[meijidori]]路边，或[[jingubashi]]前。周末[[takeshita]]里面车进不去。"],
        "open": ["MOCHA Harajuku：约 10:00–20:00，全年无休，不用预约（以官网为准）。"],
        "check": "✅ 12/9（周三）开放（平日人比周末少）",
        "ticket": (True, ["MOCHA：按 10 分钟计费，平日和周末价格不同，含饮料吧；可加点猫零食喂猫。现场付款。"]),
        "links": [("Cat Cafe MOCHA Harajuku", "https://catmocha.jp/en/shop/harajuku/")],
        "tips": ["进店要洗手、消毒；别追猫、不能抱猫，提前跟孩子讲好规则。", "原宿一带人多时，老人可以在店里或咖啡馆坐着等。"],
    },
    "sanriocafe": {
        "title": "SANRIO CAFE 原宿店：午饭",
        "when": "12月9日（周三）11:00–12:30",
        "map": "SANRIO CAFE 原宿店",
        "summary": "[[takeshita]]上的 Sanrio 原宿店 3 楼。菜单都是三丽鸥角色造型，例如 Hello Kitty 汉堡、肉桂狗蛋糕卷和角色饮品；12/1–12/25 有圣诞限定菜单。1 楼卖周边，2 楼可以做贴布装饰，吃完可以顺便逛。",
        "transit": [
            "从公寓：[[morishita]]坐[[shinjukuline]]到[[shinjukust]]（约 20 分钟），换[[yamanote]] 2 站到[[harajukust]]；或打车约 35–40 分钟，在[[meijidori]]路边下车。",
            "从 JR 原宿站[[takeshita]]口步行约 2–3 分钟。",
            "→ Cat Cafe MOCHA：步行约 3 分钟。",
        ],
        "taxi": ["[[takeshita]]里面车进不去，到[[meijidori]]路边上下车。"],
        "open": ["11:00 开门；关门时间是 19:00 或 20:00，各处写法不同，以官网为准。"],
        "check": "✅ 已订位：12/9（周三）11:00",
        "ticket": (False, [
            "不用门票，按点的东西付钱。单品约 300–2,500 日元，每人至少点 1 样。",
            "✅ 已在 TableCheck 订好 12/9（周三）11:00 的位子，迟到 15 分钟会被取消，请准时到。",
            "订位规则：每人加 800 日元座位费（小孩也算），4 人共 3,200 日元；用餐 90 分钟，迟到 15 分钟就会被取消。",
            "不订位：直接去排自由席，人多时领号码牌。平日 11:00 一开门就去最稳。",
            "4 人派对套餐（每人 5,000 日元）和圣诞下午茶（每人 7,000 日元）只能网上预约，至少提前 2 天。",
        ]),
        "links": [("SANRIO CAFE 原宿店预约（TableCheck）", "https://www.tablecheck.com/shops/sanriocafe-harajuku/reserve")],
        "tips": [
            "痛风：选汉堡、意面、甜点都可以，别喝啤酒。",
            "订位不能挑座位；想要有角色屏幕的包厢，订位时看看能不能选。",
        ],
    },
    "roppongi": {
        "title": "[[hills]]、[[cityview]]",
        "when": "12月5日（周六）15:30–17:00",
        "map": "六本木ヒルズ",
        "summary": "上[[cityview]]看[[tokyotower]]和整个[[tokyo]]，[[tokyo]] 12 月初大约 16:30 日落，15:30 上去正好能看到日落。看完就回公寓附近吃晚饭，早点休息。",
        "transit": [
            "回程：[[roppongist]]坐[[oedo]]（往[[daimon]]、[[ryogoku]]方向）直达[[morishita]]，约 20 分钟，免换乘。也可以打车约 25 分钟。",
        ],
        "taxi": ["下车点：[[hills]]的 [[metrohat]] 旁。"],
        "open": ["[[cityview]]：约 10:00–22:00（以官网为准）。"],
        "check": "✅ 12/5（周六）开放",
        "ticket": (True, ["[[cityview]]需要买票（官网可选日期，约 2,000 日元起）。"]),
        "links": [("六本木新城", "https://www.roppongihills.com/"), ("东京城市观景台", "https://tcv.roppongihills.com/")],
        "tips": ["17:00 左右离开，回[[morishita]]附近吃晚饭。", "观景台里有长椅，可以坐着等日落。"],
    },
    "eastgarden": {
        "title": "[[eastgarden]]",
        "when": "12月6日（周日）09:15–10:45",
        "map": "皇居東御苑 大手門",
        "summary": "[[edojo]]本丸遗址，有石墙、[[tenshudai]]和[[ninomaru]]。园区很大，路面多为碎石和缓坡，只走[[otemon]]→[[ninomaru]]这一段就好，[[tenshudai]]的坡道可以跳过。",
        "transit": [
            "最省力：从公寓打车约 15 分钟到[[otemon]]。",
            "地铁：[[morishita]] → [[shinjukuline]]到[[iwamotocho]]，换乘较远，不推荐。",
            "去[[tokyost]]：从[[otemon]]步行约 10 分钟（经[[marunouchi]]），或打车 5 分钟到[[yaesu]]。",
        ],
        "taxi": ["下车点：[[otemon]]前（[[uchibori]]）。", "上车点：[[otemachi]]C13 出口附近的路边。"],
        "open": ["11 月到 2 月 9:00–16:00（15:30 停止入园）。", "每周一、周五休园；12/28–1/3 休园。"],
        "check": "✅ 12/6（周日）、12/8（周二）都开放",
        "ticket": (False, ["免费；入口发入园牌，出园时交还。入口有简单的安检。"]),
        "links": [("宫内厅：皇居东御苑", "https://www.kunaicho.go.jp/event/higashigyoen/higashigyoen.html")],
        "tips": ["园内休息处有长椅和洗手间。"],
    },
    "tokyostation": {
        "title": "[[tokyost]]：[[charastreet]]与午饭",
        "when": "12月6日（周日）11:30–13:30",
        "map": "東京キャラクターストリート",
        "summary": "[[ichibangai]]地下 1 楼的[[charastreet]]，集中了 Hello Kitty（[[sanrio]]）、[[pokemon]]、[[ghibli]]等官方商店，小孩会很开心。同一层有拉面街和各种餐厅。",
        "transit": ["从公寓：打车约 15 分钟到[[tokyost]][[yaesu]]。", "→ [[nihonbashi]]：步行约 10 分钟，或打车 5 分钟。"],
        "taxi": ["上下车点：[[tokyost]][[yaesu]]出租车乘车处（[[yaesuchuo]]）。"],
        "open": ["[[charastreet]]：约 10:00–20:30，商店各有不同。"],
        "check": "✅ 每天营业",
        "ticket": (False, ["免费逛。"]),
        "links": [("东京站一番街", "https://www.tokyoeki-1bangai.co.jp/")],
        "tips": ["吃拉面别喝汤：拉面汤嘌呤和盐分都高。也可以改吃荞麦面或定食。"],
    },
    "nihonbashi": {
        "title": "[[nihonbashi]]与[[mitsukoshi]]",
        "when": "12月6日（周日）13:30–14:30",
        "map": "日本橋三越本店",
        "summary": "看看日本道路的起点[[nihonbashi]]（桥上有麒麟铜像），再逛[[mitsukoshi]]。百货大楼的中庭有[[tennyo]]和圣诞装饰，馆内有电梯和休息椅。",
        "transit": ["[[tokyost]] → 步行约 10 分钟或打车 5 分钟。地铁[[ginzaline]][[mitsukoshimae]]直通百货。", "→ [[ginza]]：[[ginzaline]][[mitsukoshimae]]到[[ginza]] 3 站；或打车约 7 分钟（下午[[chuodori]]封路，下车点见下页）。"],
        "taxi": ["下车点：[[mitsukoshi]]正门（中央通り）。"],
        "open": ["[[mitsukoshi]]：约 10:00–19:00。"],
        "check": "✅ 每天营业",
        "ticket": (False, ["免费。"]),
        "links": [("日本桥三越本店", "https://www.mistore.jp/store/nihombashi.html")],
        "tips": ["外国游客凭护照可以退税。"],
    },
    "itoya": {
        "title": "[[itoya]]文具店",
        "when": "12月6日（周日）10:00 起",
        "map": "銀座 伊東屋",
        "summary": "银座的老牌文具店，一栋楼好几层，从笔、纸到卡片、包装都有，大人小孩都能逛。10:00 开门就到，人少好逛。逛完沿[[chuodori]]往南慢慢走去 GINZA SIX，路上看到想逛的商场就随时进去，不用赶时间。",
        "transit": [
            "去程：[[morishita]]坐[[oedo]]（往[[monzen]]方向）3 站到[[tsukishima]]，换[[yurakucho]]（往池袋方向）2 站到[[ginza1st]]，出站就是[[itoya]]一带。",
            "→ GINZA SIX：沿[[chuodori]]往南步行约 10 分钟，平路。",
            "🛍️ 顺路可以逛：松屋银座（三丁目）、银座三越（四丁目路口）、和光（四丁目路口，钟楼那栋）、UNIQLO 银座店（六丁目，GINZA SIX 斜对面，12 层都是 UNIQLO）。百货公司里有电梯、洗手间和休息椅，正好当中途休息点。",
        ],
        "taxi": ["上下车点：[[chuodori]]上午还能停车（12:00 起封路）；之后改在[[harumidori]]（[[ginza4]]路口附近）。"],
        "open": ["[[itoya]]：10:00 开门。"],
        "check": "✅ 12/6（周日）营业",
        "ticket": (False, ["免费逛。"]),
        "links": [("伊东屋官网", "https://www.ito-ya.co.jp/")],
        "tips": [
            "🍱 路上的午饭选择（餐厅大多 11:00 开门，周日 12:00 起人多，最好 11:00–11:30 先吃）：<br>· 银座三越（四丁目路口）：选择最多。11、12 楼是餐厅楼层，有寿司、炸猪排、天妇罗、鳗鱼、中餐和西餐；9 楼有屋顶花园「银座露台」可以坐着休息；地下 2、3 楼是食品卖场，可以买便当。<br>· 松屋银座（三丁目，离[[itoya]]最近）：8 楼是餐厅楼层，店比三越少，但通常没那么挤；地下 1 楼是食品卖场。<br>楼层和店铺以官网为准。痛风患者避开海胆、鱼子、内脏和啤酒，选定食、荞麦面或寿司（少点虾、鱼卵）。",
            "楼层多，坐电梯上下，不用爬楼梯。",
            "外国游客凭护照可以退税。",
        ],
    },
    "ginzasix": {
        "title": "GINZA SIX：[[tsutaya]]与午饭",
        "when": "12月6日（周日）中午左右",
        "map": "GINZA SIX",
        "summary": "6 楼的[[tsutaya]]以艺术、设计和日本文化的书为主，店里有咖啡馆可以坐下休息。午饭在 GINZA SIX 的餐厅楼层吃（11:00 起营业）。12:00 起[[chuodori]]封路变成[[hokoten]]，从 GINZA SIX 出来就可以在马路中间散步拍照。",
        "transit": [
            "→ [[hakuhinkan]]：沿[[chuodori]]往南步行约 5 分钟，平路。",
            "累了不去[[hakuhinkan]]的话：回程打车约 15–20 分钟回公寓。",
        ],
        "taxi": ["⚠️ 12:00–17:00 [[hokoten]]期间[[chuodori]]不能停车，在[[harumidori]]（[[ginza4]]路口附近）上下车。"],
        "open": ["GINZA SIX：商店 10:30–20:30，餐厅 11:00–23:00（各店不同）。", "[[tsutaya]]：10:30–21:00（不定期休息）。", "屋顶庭园：7:00–23:00，免费。", "[[hokoten]]：周六、周日、节假日 12:00–17:00（10–3 月）。"],
        "check": "✅ 12/6（周日）有[[hokoten]]",
        "ticket": (False, ["免费逛；屋顶溜冰场另外收费。"]),
        "links": [("GINZA SIX 官网", "https://ginza6.tokyo/"), ("银座茑屋书店介绍（るるぶ）", "https://rurubu.jp/andmore/spot/80111941"), ("GINZA SIX XMAS 2026 新闻稿", "https://koubo.jp/press-release/prtimes/c138594_r55")],
        "tips": [
            "🍱 GINZA SIX 的午饭：13 楼是餐厅楼层，偏高级，价格也高一些；地下 2 楼是食品卖场，也有能坐下吃的地方。吃完直接上 6 楼逛[[tsutaya]]，不用再走路。周日 12:00 起人多，尽量 11:30 前到。楼层和店铺以官网为准。",
            "😮‍💨 如果累了，就不去[[hakuhinkan]]：在 GINZA SIX 的咖啡馆慢慢坐，待到天黑（12 月 16:30 左右日落），再坐电梯按「R」上屋顶庭园看夜景，能看到[[tokyotower]]。今年圣诞（到 12/25）屋顶有艺术装置，还有冬季溜冰场（周末 11:00–20:30，收费，有儿童辅助滑行器）。",
            "屋顶在 14 楼的高度，晚上风大，记得多穿一件。",
            "外国游客凭护照可以退税。",
        ],
    },
    "hakuhinkan": {
        "title": "[[hakuhinkan]]",
        "when": "12月6日（周日）下午",
        "map": "博品館TOY PARK 銀座本店",
        "summary": "[[ginza8]]的老牌玩具店，4 层都是玩具，适合带孩子慢慢逛。逛完就回公寓，第二天去迪士尼，早点休息。",
        "transit": [
            "回程（最轻松）：打车约 15–20 分钟回公寓。",
            "回程（电车）：步行约 10 分钟到[[shiodomest]]，坐[[oedo]]（往[[monzen]]方向）直达[[morishita]]（约 15 分钟，免换乘）。",
        ],
        "taxi": ["⚠️ 17:00 前[[hokoten]]期间[[chuodori]]不能停车；在[[hakuhinkan]]所在的[[ginza8]]一侧（外堀通/新桥方向）上车。"],
        "open": ["[[hakuhinkan]]：约 11:00–20:00。"],
        "check": "✅ 每天营业",
        "ticket": (False, ["免费逛。"]),
        "links": [("博品馆", "https://www.hakuhinkan.co.jp/")],
        "tips": ["[[hokoten]]路上没有长椅，累了就进店里或咖啡馆坐坐。", "[[hokoten]] 17:00 结束，之后[[chuodori]]恢复通车，过马路要走人行横道。"],
    },
    "disney": {
        "title": "[[disney]]（圣诞活动期间）",
        "when": "12月7日（周一）全天",
        "map": "東京ディズニーランド",
        "summary": "选周一是因为工作日人比较少，而且这天[[ueno]]的动物园和博物馆都休息。2026 年的迪士尼圣诞活动从 11 月 11 日到 12 月 25 日。园内可以租轮椅给老人用，热门项目加购 Premier Access 减少排队。",
        "transit": [
            "推荐：早上从公寓打车约 30 分钟（约 7,000–8,000 日元），四个人分摊很划算。",
            "地铁：[[morishita]] → [[oedo]] 3 站到[[tsukishima]] → [[yurakucho]]到[[shinkiba]] → [[keiyo]] 2 站到[[maihama]]，约 40 分钟，换乘 2 次。",
            "回程：烟火后[[maihama]]很挤，可以坐电车（同上，反方向），或在出租车处排队。",
        ],
        "taxi": ["上下车点：[[busterminal]]，离入口步行约 3 分钟。"],
        "open": ["开园时间每天不同，大约 8:00/9:00–21:00，以官网日历为准。"],
        "check": "✅ 12/7 门票已购买",
        "ticket": (True, [
            "✅ 12/7 门票已购买。入园前把电子票加进官方 App，四个人的票绑定在同一个账号。",
            "下载官方 App：用来买 Premier Access、预约部分表演、查排队时间。",
            "轮椅：入口附近的婴儿车/轮椅租借处可以租（收费，数量有限，先到先得）。",
        ]),
        "links": [("东京迪士尼度假区官网（中文）", "https://www.tokyodisneyresort.jp/")],
        "tips": ["每 1–2 小时安排坐下休息，看游行、表演都能坐着。", "带保温瓶装水；园内饮食选清淡的，少喝啤酒。"],
    },
    "puroland": {
        "title": "[[puroland]]",
        "when": "12月8日（周二）10:00–16:30",
        "map": "サンリオピューロランド",
        "summary": "全室内的[[sanrio]]主题乐园。迪士尼的第二天来这里，大部分时间坐着看表演和游行（Miracle Gift Parade 等），还有船游项目、和 Hello Kitty 等角色见面，园内有[[sanrio]]主题餐厅。",
        "transit": [
            "[[morishita]]坐[[shinjukuline]]往西。如果正好有直通[[sagamihara]]“[[hashimoto]]”方向的列车，可以一路坐到[[tamacenter]]；没有的话在[[chofu]]换乘[[sagamihara]]。约 70–80 分钟，大多能坐着。",
            "从[[tamacenter]]步行约 5 分钟（[[puroroad]]是缓坡）。",
            "回程：[[tamacenter]] → [[keioline]]到[[shinjukust]]（约 30–40 分钟），在[[shinjuku]]吃晚饭。",
        ],
        "taxi": ["从车站步行很近，一般不用打车；膝盖不适可以在[[tamacenter]]的出租车站打车，约 3 分钟。"],
        "open": ["平日约 10:00–17:00（每天不同）。", "⚠️ 12 月有不定期休馆日，请在官网“スケジュール”确认 12/8 是否营业。"],
        "check": "⚠️ 请确认 12/8 营业",
        "ticket": (True, ["建议官网买指定日期的 Day Passport（成人约 3,900 日元起，3–17 岁儿童约 2,800 日元起，65 岁以上有优惠票，价格随日期浮动）。"]),
        "links": [("三丽鸥彩虹乐园官网", "https://www.puroland.jp/")],
        "tips": ["如果 12/8 休馆，可以改到 12/3 或 12/9，再对调当天行程。"],
    },
    "shinjuku": {
        "title": "[[shinjuku]]晚餐（可选：[[tocho]]夜景）",
        "when": "12月8日（周二）17:30–20:00",
        "map": "新宿駅",
        "summary": "从[[puroland]]回来顺路在[[shinjuku]]吃晚饭。车站直连的百货和商场（如 LUMINE、NEWoMan、[[odakyu]]、[[keiodept]]）的餐厅层有大量选择，不用在外面走。体力够的话，可以去免费的[[tocho]]看夜景。",
        "transit": [
            "回公寓：[[shinjukust]]坐[[shinjukuline]]直达[[morishita]]，约 20 分钟，免换乘。",
            "去[[tocho]]：从[[shinjukust]]西口步行约 10 分钟，或坐[[oedo]] 1 站到[[tochomae]]。",
        ],
        "taxi": ["上车点：[[shinjukust]]西口出租车乘车处。"],
        "open": ["[[tocho]]南展望室 9:30–22:00（21:30 停止入场），每月第 1、3 个周二休息；北展望室 9:30–17:30，每月第 2、4 个周一休息。", "12/8 是 12 月的第 2 个周二，南展望室开放。"],
        "check": "✅ 12/8 南展望室开放（免费）",
        "ticket": (False, ["免费。"]),
        "links": [("东京都厅展望室", "https://www.yokoso.metro.tokyo.lg.jp/tenbou/")],
        "tips": ["[[shinjukust]]很大，跟着[[shinjukuline]]的标志走，记得用电梯。"],
    },
    "uenozoo": {
        "title": "[[uenozoo]]",
        "when": "12月4日（周五）13:15–16:30",
        "map": "恩賜上野動物園 表門",
        "summary": "日本最古老的动物园，有大象、北极熊、大猩猩、长颈鹿等（大熊猫已在 2026 年初回到中国）。园区分东园和西园，中间有坡，可以只逛东园的主要区域。",
        "transit": [
            "从[[rikugien]]：打车约 15 分钟，到[[omotemon]]（正门）下车。",
            "回公寓：打车约 20 分钟；或步行约 12 分钟到[[uenookachimachi]]，坐[[oedo]]直达[[morishita]]（约 10 分钟）。",
        ],
        "taxi": ["下车点：[[omotemon]]旁边的[[uenozoomae]]路边（[[uenopark]]内的道路），或[[uenokoenguchi]]。"],
        "open": ["9:30–17:00（16:00 停止入园）。", "每周一休园；12/29–1/1 休园。"],
        "check": "✅ 12/4（周五）开放（16:00 停止入园）",
        "ticket": (True, ["成人 600 日元、65 岁以上 300 日元、小学生及以下免费；现场买票即可。"]),
        "links": [("上野动物园（东京动物园协会）", "https://www.tokyo-zoo.net/ueno/")],
        "tips": ["东园和西园之间的[[isopbashi]]是平路。园内可以租婴儿车和轮椅。"],
    },
    "kahaku": {
        "title": "[[kahaku]]",
        "when": "12月5日（周六）13:30–15:30",
        "map": "国立科学博物館",
        "summary": "有恐龙化石、[[hachiko]]标本、可以亲身体验的[[chikyukan]]，非常适合 6 岁的孩子。室内都有电梯，可以坐着休息。",
        "transit": ["从[[uenozoo]]步行约 5 分钟。", "→ [[ameyoko]]：步行约 15 分钟（下坡），或打车 5 分钟到[[uenost]]。"],
        "taxi": ["上车点：博物馆门前的[[uenopark]]内道路，或[[uenokoenguchi]]。"],
        "open": ["9:00–17:00（16:30 停止入馆）。", "每周一休馆。"],
        "check": "✅ 12/9（周三）开放",
        "ticket": (True, ["常设展：成人约 630 日元；高中生及以下免费；65 岁以上凭护照免费（以官网为准）。现场或网上买票均可。"]),
        "links": [("国立科学博物馆", "https://www.kahaku.go.jp/")],
        "tips": ["[[chikyukan]]与[[nihonkan]]之间走地下通道，有电梯。"],
    },
    "ameyoko": {
        "title": "[[ameyoko]]采购",
        "when": "12月5日（周六）15:45–18:30",
        "map": "アメ横商店街",
        "summary": "高架桥下约 400 米的老商店街：零食、药妆、干货、水果，适合采购伴手礼，再在附近吃晚饭。周六下午人很多。",
        "transit": ["回程：从[[ameyoko]]南端步行约 5 分钟到[[uenookachimachi]]，坐[[oedo]]直达[[morishita]]（约 10 分钟）。", "也可以打车约 15 分钟。"],
        "taxi": ["上车点：[[kasugadori]]的[[hirokoji]]一带。"],
        "open": ["商店大约 10:00–20:00（各店不同）。"],
        "check": "✅",
        "ticket": (False, ["免费。"]),
        "links": [("阿美横町官网", "https://www.ameyoko.net/")],
        "tips": ["这里很多海鲜摊卖鱼子、海胆，痛风患者别吃，可以给家人带零食回去。", "人多，注意看好孩子和财物。"],
    },
    "rikugien": {
        "title": "[[rikugien]]",
        "when": "12月4日（周五）11:30–13:00",
        "map": "六義園 正門",
        "summary": "[[edo]]时代的大名庭园（国家特别名胜），绕着大池塘散步的回游式庭园。红叶一般在 11 月下旬到 12 月上旬最好看，12/5 正好赶上。园路大多是平路，有茶屋可以坐下喝抹茶休息。待 1 个多小时：绕池塘慢慢走，在茶屋坐下歇一歇，13:00 打车去[[uenost]]吃午饭。",
        "transit": [
            "从[[asakusa]]：打车约 20 分钟，在[[rikugienshomon]]下车。",
            "→ [[uenost]]：打车约 15 分钟。",
        ],
        "taxi": ["上下车点：[[rikugienshomon]]门口（本郷通り旁边）。", "也可以在[[komagomest]]南口出租车站上车。"],
        "open": [
            "9:00–17:00（16:30 停止入园）。",
            "只在 12/29–1/1 休园，其他日子每天开放。",
        ],
        "check": "✅ 12/4（周五）开放",
        "ticket": (True, [
            "一般 300 日元，65 岁以上 150 日元（可能要出示护照），小学生及以下免费。在正门窗口买票。",
        ]),
        "links": [("六义园（东京都公园协会）", "https://www.tokyo-park.or.jp/park/rikugien/index.html")],
        "tips": [
            "园内唯一的上坡是小山“藤代峠”，膝盖不舒服可以不爬，绕池塘走平路就能看到主要景色。官网有轮椅通行路线图。",
            "红叶季的周末人多，正门买票可能要排队。",
            "走到一半在茶屋坐下喝杯抹茶、吃个和果子，歇 20–30 分钟再走。",
            "累了就不用走完一圈，提前打车去上野。",
            "茶屋只有抹茶和点心，午饭到[[ueno]]再吃。",
        ],
    },
    "shinkansen": {
        "title": "坐新干线去[[yokohama]]",
        "when": "12月8日（周二）09:30–11:00",
        "map": "東京駅 東海道新幹線 中央乗換口",
        "summary": "让孩子坐一次新干线：[[tokyost]]到[[shinyokohama]]只要约 20 分钟，再换地铁直达[[sakuragicho]]，从那里开始逛港口。只坐 2 段车、不用跑太多路，对膝盖也比较友好。",
        "transit": [
            "公寓 → [[tokyost]]：打车约 15 分钟，在[[yaesu]]下车，新干线检票口就在[[yaesu]]这一侧。",
            "[[tokyost]] → [[shinyokohama]]：[[shinkansen]]的所有列车（のぞみ・ひかり・こだま）都停，约 20 分钟。[[tokyost]]是始发站，排队就有座。",
            "[[shinyokohama]] → [[sakuragicho]]：跟着蓝色标志换乘[[blueline]]（往湘南台方向），不用换车，约 15 分钟。也可以打车约 20 分钟。",
            "说明：只为去[[yokohama]]的话，坐JR普通电车更直接；坐新干线主要是让孩子体验一次。",
        ],
        "taxi": ["下车点：[[tokyost]][[yaesu]]出租车乘车处一带。", "[[shinyokohama]]也可以直接打车去[[sakuragicho]]。"],
        "open": ["新干线班次很多，每隔几分钟一班，不用预约。"],
        "check": "✅ 不用订票，当天在售票机买自由席",
        "ticket": (True, [
            "自由席：[[tokyost]] → [[shinyokohama]]成人 1,380 日元（已含车费）。指定席约 2,800 日元起。",
            "6 岁、还没上小学的孩子免费，和大人坐同一排即可。",
            "在[[tokyost]]的新干线售票机买票，可以选中文。地铁用交通卡刷卡。",
        ]),
        "links": [("横滨一日游参考行程（横滨观光官网）", "https://www.yokohamajapan.com/cn/tour-itineraries/detail.php?id=43")],
        "tips": [
            "自由席车厢在站台地上有标示（のぞみ 一般是 1–3 号车），在那里排队。",
            "新干线和地铁站都有电梯，不用爬楼梯。只背小包，不用带行李。",
        ],
    },
    "minatomirai": {
        "title": "[[aircabin]] · [[akarenga]]",
        "when": "12月8日（周二）11:00–13:30",
        "map": "YOKOHAMA AIR CABIN 桜木町駅",
        "summary": "在[[sakuragicho]]站前坐城市缆车，约 5 分钟飞过运河到[[ungapark]]，可以俯瞰整个港未来，孩子会很喜欢。车厢全部无障碍，坐着就行。下车后步行约 7 分钟到[[akarenga]]：100 多年历史的红砖仓库，里面有餐厅、咖啡馆和杂货店，适合在这里吃午饭。",
        "transit": [
            "[[sakuragicho]]东口出来，步行约 1 分钟就是缆车站。",
            "[[ungapark]] → [[akarenga]]：步行约 7 分钟，平路。",
            "→ [[yamashitapark]]：坐[[akaikutsu]]（周末约 15 分钟一班，平日约 20 分钟一班），或打车约 5 分钟。沿海边走约 15–20 分钟，也是平路，膝盖不舒服就坐车。",
        ],
        "taxi": ["上车点：[[akarenga]]前的广场旁边。"],
        "open": ["缆车：10:00–22:00，不用预约；大风天可能停运。", "[[akarenga]]：1 号馆 10:00–19:00，2 号馆 11:00–20:00（餐厅时间各有不同）。"],
        "check": "✅ 每天营业",
        "ticket": (True, [
            "缆车单程：成人 1,000 日元，儿童（3 岁到小学生）500 日元，6 岁孩子要买儿童票。在站内窗口或售票机买。",
            "[[akarenga]]免费进入。",
            "[[akaikutsu]]：成人 220 日元，儿童 110 日元，上车时刷交通卡。",
        ]),
        "links": [("横滨空中缆车介绍（横滨观光官网）", "https://www.welcome.city.yokohama.jp/blog/detail.php?blog_id=127"), ("红鞋观光巴士（横滨市交通局）", "https://www.city.yokohama.lg.jp/kotsu/bus/norikata/akaikutsu.html?lang=zh")],
        "tips": [
            "周末中午餐厅要排队，最好 11:30 前进去吃；平日会好很多。",
            "痛风：避开海鲜饭、生蚝、虾蟹，选意面、汉堡肉、咖喱等。",
        ],
    },
    "yamashita": {
        "title": "[[yamashitapark]] · [[marinetower]]（可选）",
        "when": "12月8日（周二）13:45–15:15",
        "map": "山下公園",
        "summary": "沿着海边的平路公园，可以看船、喂鸽子、坐长椅休息，旁边停着一艘老客船[[hikawamaru]]。体力还够的话，可以过马路上[[marinetower]]：106 米高的观景台，天气好时能看到富士山。",
        "transit": [
            "从[[akarenga]]：坐[[akaikutsu]]或打车约 5 分钟。",
            "→ [[chukagai]]：从[[marinetower]]步行约 5 分钟。",
        ],
        "taxi": ["上下车点：[[marinetower]]前的路边（[[yamashitapark]]对面）。"],
        "open": ["[[yamashitapark]]：全天开放。", "[[marinetower]]：日间票 10:00 起，17:30 最后入场；每月有维护休馆日，去之前看一下官网。"],
        "check": "✅ 公园全天开放；海洋塔请看当天是否休馆",
        "ticket": (True, [
            "[[yamashitapark]]免费。",
            "[[marinetower]]（可选）：成人平日 1,000 日元、周末 1,200 日元，小学生和中学生平日 500 日元、周末 600 日元；未上学儿童的票价以官网为准。",
        ]),
        "links": [("横滨海洋塔官网", "https://marinetower.yokohama/")],
        "tips": ["海边风大，下午会变冷，给老人和孩子多穿一件。", "公园里长椅很多，走一段就坐下歇一会儿。"],
    },
    "chinatown": {
        "title": "[[chukagai]]：逛街和晚饭",
        "when": "12月8日（周二）15:15–17:30",
        "map": "横浜中華街",
        "summary": "日本最大的中华街，有 600 多家中华料理店和杂货店，还有色彩鲜艳的关帝庙和妈祖庙。可以边走边吃肉包、小笼包、糖炒栗子，再早点吃晚饭回东京。",
        "transit": [
            "回公寓（最省力）：打车约 25 分钟到[[shinyokohama]]，坐新干线回[[tokyost]]（约 20 分钟），再打车约 15 分钟回公寓。",
            "回公寓（不坐新干线）：从中华街西门步行约 5 分钟到[[ishikawacho]]，坐[[keihintohoku]]往大宫方向，不用换车直达[[tokyost]]（约 45 分钟，能坐着）；想快一点就在横滨站换[[tokaidoline]]（约 25 分钟）。到[[tokyost]]后打车约 15 分钟回公寓。",
        ],
        "taxi": ["中华街里面路窄、人多，不好打车，到外面的大马路（[[yamashitapark]]那一侧）上车。"],
        "open": ["各店不同，大多约 11:00–21:00。"],
        "check": "✅ 每天营业（周末下午人最多）",
        "ticket": (False, ["免费逛。"]),
        "links": [("横滨中华街官网", "https://www.chinatown.or.jp/")],
        "tips": [
            "痛风：避开海鲜、蟹黄小笼包、鱼翅、动物内脏和浓汤；选肉包、蔬菜、炒饭、炒面。",
            "周末下午人很多，平日好一些；牵好孩子，看好财物。",
            "早点吃晚饭，18:00 前出发回东京，晚上能早点休息。",
        ],
    },
    "monzen": {
        "title": "[[monzen]]：[[fudodo]]与[[tomioka]]",
        "when": "12月10日（周四）09:00–12:00",
        "map": "深川不動堂",
        "summary": "离公寓只有 2 站。[[fudodo]]可以看太鼓伴奏的[[goma]]，[[hondo]]外墙刻满梵字；旁边的[[tomioka]]是[[edo]]最大的八幡宫。参道上有老店可以吃午饭。",
        "transit": ["[[morishita]] → [[oedo]] 2 站到[[monzenst]]，1 号出口步行约 3 分钟。", "回公寓：同路线返回，或打车约 7 分钟。"],
        "taxi": ["上下车点：[[eitaidori]]上[[fudodo]]参道口。"],
        "open": ["[[fudodo]]：约 9:00–18:00；[[goma]]每天 9:00、11:00、13:00、15:00、17:00（以官网为准）。", "[[tomioka]]：全天参拜。"],
        "check": "✅",
        "ticket": (False, ["免费参观。"]),
        "links": [("深川不动堂", "https://fukagawafudou.gr.jp/"), ("富冈八幡宫", "https://www.tomiokahachimangu.or.jp/")],
        "tips": ["12:15 前回公寓收拾行李，13:00 专车来接。"],
    },
    "departure": {
        "title": "回程：退房，去[[narita]]",
        "when": "12月10日（周四）10:00 退房",
        "map": "成田空港 第1ターミナル",
        "summary": "公寓 10:00 退房，没办法延迟，所以退房后直接去机场。NH801 计划 18:20 从[[narita]][[t1]]起飞（ANA 在南翼，请以机票为准），时间很充裕，到机场后可以吃午饭、休息。去机场的交通还没订，12/8 晚上再决定。",
        "transit": [
            "选项 A：在 Klook 预订专车，公寓门口上车，约 1 小时直达[[t1]]出发层。行李多、有老人小孩，最省力。",
            "选项 B：打车约 10 分钟到[[tcat]]，在 3 楼柜台买票坐[[limo]]，约 1 小时到[[t1]]。不用提前订，班次很密。",
            "选项 C（最省钱）：[[morishita]]坐[[shinjukuline]] 2 站到[[bakuroyokoyama]]，走地下通道到[[higashinihombashi]]，坐开往成田机场（成田空港）的京成 Access 特急，约 1 小时到[[t1]]。上车前确认终点站；车上没有放大件行李的地方，10:00 后不是高峰，比较空。",
        ],
        "taxi": ["上车点：公寓门口。", "下车点：[[narita]][[t1]] 出发层南翼（专车），或[[tcat]] 1 楼（选项 B）。"],
        "open": ["公寓退房：10:00 前。", "[[limo]]每天运营，班次很密。"],
        "check": "⚠️ 去机场的交通未订（12/8 晚上决定）",
        "ticket": (True, ["选项 A：Klook 专车需预订。", "选项 B：[[limo]]成人 3,100 日元，儿童半价，现场买票（以官网为准）。", "选项 C：用交通卡刷卡乘车。"]),
        "links": [("利木津巴士官网", "https://www.limousinebus.co.jp/"), ("成田机场官网", "https://www.narita-airport.jp/")],
        "tips": ["退房前检查有没有落下充电器和药物。", "退税商品（消耗品）在出境前别拆封。"],
    },
}

DAYS = [
    ("12/2", "周三", "抵达[[tokyo]]", [("14:30", "arrival"), ("17:00", "hotel"), ("", "link:nearby:🏪 公寓附近的便利店、超市、餐厅"), ("21:00", "remind:skytree")]),
    ("12/3", "周四", "[[kiyosumi]] · [[skytree]]", [("09:15", "kiyosumi"), ("13:30", "skytree")]),
    ("12/4", "周五", "[[asakusa]] · [[rikugien]] · [[ueno]]", [("09:00", "asakusa"), ("11:30", "rikugien"), ("13:15", "note:[[uenost]]吃午饭，逛上野丸井（OIOI）商场"), ("回程", "note:从丸井步行约 5 分钟到[[uenookachimachi]]，坐[[oedo]]直达[[morishita]]（约 10 分钟）；或打车约 20 分钟")]),
    ("12/5", "周六", "[[meijijingu]] · [[roppongi]]", [("09:00", "meijijingu"), ("10:30", "note:在[[harajuku]]、[[omotesando]]一带吃午饭、慢慢逛，累了就找咖啡馆坐坐"), ("15:30", "roppongi"), ("17:30", "note:回公寓附近吃晚饭，早点休息")]),
    ("12/6", "周日", "[[ginza]]", [("10:00", "itoya"), ("中午", "ginzasix"), ("下午", "hakuhinkan")]),
    ("12/7", "周一", "[[disney]]", [("08:00", "disney")]),
    ("12/8", "周二", "坐新干线去[[yokohama]]一日游", [("09:30", "shinkansen"), ("11:00", "minatomirai"), ("13:45", "yamashita"), ("15:15", "chinatown"), ("21:00", "remind:departure")]),
    ("12/9", "周三", "[[harajuku]]猫咖与三丽鸥咖啡 · [[kinokuniya]] · 收拾行李", [("11:00", "sanriocafe"), ("12:30", "harajuku"), ("15:00", "kinokuniya"), ("17:00", "note:坐[[shinjukuline]]直达[[morishita]]回公寓，收拾行李，晚饭在公寓附近吃")]),
    ("12/10", "周四", "收拾行李 · 回程", [("上午", "note:在公寓收拾行李（10:00 前退房）"), ("10:00", "departure")]),
]


# 每页的地点：(名称, 简介, Google 地图搜索词, 可复制地址或None)
# 二选一的备选行程：首页在原行程下面显示“或者”
ALT_DAYS = {}

APT = "__APT__"  # 公寓：名称、地址、地图都加密，输入密码后显示
PLACES = {
    "arrival": [
        ("[[narita]][[t1]] [[hireplace]]", "从 1 楼[[minamiguchi]] S2 出去，过斑马线就到。", "成田空港 第1ターミナル", None),
        (APT, "专车直接送到门口。", None, None),
    ],
    "hotel": [
        (APT, "住处。", None, None),
        ("[[morishita]]", "[[oedo]]和[[shinjukuline]]都在这里，步行几分钟。", "森下駅", None),
    ],
    "kiyosumi": [
        ("[[norakuro]]", "从公寓往南走，第一段散步路线。", "高橋のらくろード", None),
        ("[[kiyosumigarden]]", "回游式日本庭园，池边有长椅。", "清澄庭園", None),
        ("[[fukagawaedo]]", "按实物大小重现江户街景，室内、平地。", "深川江戸資料館", None),
        ("Blue Bottle Coffee", "日本一号店，喝咖啡、吃午饭。", "ブルーボトルコーヒー 清澄白河フラッグシップカフェ", None),
        ("[[kiyosumist]]", "下午从这里坐[[hanzomon]]去押上。", "清澄白河駅", None),
    ],
    "skytree": [
        ("[[sumidaaq]]", "企鹅和水母，在[[solamachi]] 5–6 楼。", "すみだ水族館", None),
        ("[[solamachi]]", "商店和餐厅，晚饭可在 6–7 楼吃。", "東京ソラマチ", None),
        ("[[skytree]][[tembo]]", "16:00 左右上去看日落。", "東京スカイツリー", None),
    ],
    "asakusa": [
        ("[[kaminarimon]]", "早上 9 点前到，人少。", "雷門", None),
        ("[[nakamise]]", "约 250 米平路，通往本堂。", "仲見世通り", None),
        ("[[sensoji]][[hondo]]", "本堂旁有无障碍坡道。", "浅草寺", None),
    ],
    "kinokuniya": [
        ("[[kinokuniya]]", "6 楼童书，1 楼外文书。", "紀伊國屋書店 新宿本店", "東京都新宿区新宿3-17-7"),
        ("[[shinjukusanchome]]", "B7 出口地下直通书店。", "新宿三丁目駅", None),
    ],
    "cruise": [
        ("[[asakusapier]]", "[[azumabashi]]旁的乘船处。", "東京都観光汽船 浅草乗船場", None),
        ("[[odaibapark]]码头", "下船处。", "お台場海浜公園 水上バス乗り場", None),
    ],
    "odaiba": [
        ("[[liberty]]", "可以同时看到[[rainbow]]。", "自由の女神像 お台場", None),
        ("DiverCity Tokyo Plaza", "[[gundam]]在商场前的广场。", "ダイバーシティ東京 プラザ", None),
        ("[[daibast]]", "坐[[yurikamome]]去[[shiodome]]。", "台場駅", None),
    ],
    "caretta": [
        ("[[caretta]]", "[[kamehiroba]]的圣诞装饰，46 楼有免费观景台。", "カレッタ汐留", None),
        ("GINZA SIX 屋顶庭园", "替代方案：从[[hakuhinkan]]步行约 5 分钟，有溜冰场。", "GINZA SIX ガーデン", None),
        ("[[slplaza]]", "替代方案：从[[hakuhinkan]]步行约 5 分钟。", "新橋駅 SL広場", None),
        ("[[hibiyamidtown]]", "替代方案：从[[hakuhinkan]]步行约 10 分钟，圣诞树灯光表演。", "東京ミッドタウン日比谷 日比谷ステップ広場", None),
    ],
    "meijijingu": [
        ("[[nishisandoguchi]]", "打车在这里下车，离[[honden]]较近。", "明治神宮 西参道", None),
        ("[[meijijingu]][[honden]]", "参拜处。", "明治神宮", None),
        ("[[jingubashi]]", "离开时从这里出去，就是[[harajuku]]。", "神宮橋", None),
    ],
    "harajuku": [
        ("Cat Cafe MOCHA Harajuku", "4 楼，3 岁以上可进。", "猫カフェ MOCHA 原宿店", "東京都渋谷区神宮前1-14-25 クロスアベニュー原宿 4F"),
        ("[[yoyogi]]", "累了可以来休息。", "代々木公園", None),
    ],
    "sanriocafe": [
        ("SANRIO CAFE 原宿店", "Sanrio 原宿店 3 楼。", "SANRIO CAFE 原宿店", "東京都渋谷区神宮前1-16-4"),
    ],
    "roppongi": [
        ("[[cityview]]", "15:30 左右上去，看日落和[[tokyotower]]。", "東京シティビュー", None),
        ("[[roppongist]]", "坐[[oedo]]直达[[morishita]]。", "六本木駅", None),
    ],
    "eastgarden": [
        ("[[otemon]]", "入口，打车在此下车。", "皇居東御苑 大手門", None),
        ("[[ninomaru]]", "园内最平、最好走的一段。", "二の丸庭園", None),
    ],
    "tokyostation": [
        ("[[charastreet]]", "[[ichibangai]]地下 1 楼。", "東京キャラクターストリート", None),
        ("[[yaesuchuo]]", "出租车乘车处。", "東京駅 八重洲中央口", None),
    ],
    "nihonbashi": [
        ("[[nihonbashi]]", "日本道路的起点，桥上有麒麟铜像。", "日本橋 (橋)", None),
        ("[[mitsukoshi]]", "中庭有[[tennyo]]和圣诞装饰。", "日本橋三越本店", None),
    ],
    "itoya": [
        ("[[itoya]]", "从[[ginza1st]]出来就到。", "銀座 伊東屋", None),
        ("[[ginza1st]]", "去程下车站（[[yurakucho]]）。", "銀座一丁目駅", None),
    ],
    "ginzasix": [
        ("[[tsutaya]]", "GINZA SIX 6 楼，有咖啡馆。", "銀座 蔦屋書店", "東京都中央区銀座6-10-1 GINZA SIX 6F"),
        ("GINZA SIX 屋顶庭园", "电梯按「R」，7:00–23:00，免费。", "GINZA SIX ガーデン", None),
    ],
    "hakuhinkan": [
        ("[[hakuhinkan]]", "4 层都是玩具。", "博品館TOY PARK 銀座本店", None),
        ("[[shiodomest]]", "坐[[oedo]]直达[[morishita]]回公寓。", "汐留駅 都営大江戸線", None),
    ],
    "disney": [
        ("[[busterminal]]", "打车上下车处。", "東京ディズニーランド バスターミナル", None),
        ("[[disney]]", "入口附近可以租轮椅。", "東京ディズニーランド", None),
        ("[[maihama]]", "坐电车回程时用。", "舞浜駅", None),
    ],
    "puroland": [
        ("[[tamacenter]]", "下车后步行约 5 分钟。", "京王多摩センター駅", None),
        ("[[puroland]]", "全室内的三丽鸥主题乐园。", "サンリオピューロランド", None),
    ],
    "shinjuku": [
        ("[[shinjukust]]", "车站直连商场的餐厅层吃晚饭。", "新宿駅", None),
        ("[[tocho]]", "可选：免费看夜景。", "東京都庁 南展望室", None),
    ],
    "uenozoo": [
        ("[[uenozoo]][[omotemon]]", "正门，打车在附近下车。", "恩賜上野動物園 表門", None),
    ],
    "kahaku": [
        ("[[kahaku]]", "恐龙化石、[[chikyukan]]。", "国立科学博物館", None),
    ],
    "ameyoko": [
        ("[[ameyoko]]", "高架桥下约 400 米的商店街。", "アメ横商店街", None),
        ("[[uenookachimachi]]", "坐[[oedo]]直达[[morishita]]。", "上野御徒町駅", None),
    ],
    "rikugien": [
        ("[[rikugienshomon]]", "入口和售票处，打车在这里下车。", "六義園 正門", None),
        ("[[komagomest]]", "坐电车来回用，南口步行约 7 分钟。", "駒込駅", None),
    ],
    "shinkansen": [
        ("[[tokyost]][[yaesu]]", "打车在这里下车，进站坐新干线。", "東京駅 八重洲中央口", None),
        ("[[shinyokohama]]", "换乘[[blueline]]。", "新横浜駅", None),
        ("[[sakuragicho]]", "东口出来就是缆车站。", "桜木町駅", None),
    ],
    "minatomirai": [
        ("[[aircabin]]乘车处（[[sakuragicho]]前）", "在站前坐缆车。", "YOKOHAMA AIR CABIN 桜木町駅", None),
        ("[[akarenga]]", "午饭和逛街。", "横浜赤レンガ倉庫", None),
    ],
    "yamashita": [
        ("[[yamashitapark]]", "海边平路公园。", "山下公園", None),
        ("[[marinetower]]", "可选：观景台。", "横浜マリンタワー", None),
    ],
    "chinatown": [
        ("[[chukagai]]", "逛街和晚饭。", "横浜中華街", None),
        ("[[ishikawacho]]", "不坐新干线时从这里回东京。", "石川町駅", None),
    ],
    "monzen": [
        ("[[monzenst]]", "1 号出口。", "門前仲町駅", None),
        ("[[fudodo]]", "可以看[[goma]]。", "深川不動堂", None),
        ("[[tomioka]]", "就在旁边。", "富岡八幡宮", None),
    ],
    "departure": [
        (APT, "10:00 前退房，从这里出发。", None, None),
        ("[[narita]][[t1]]", "出发层南翼（ANA）。", "成田空港 第1ターミナル", None),
    ],
}


# 出发前行李清单：(层级, [(id, 文字), ...])
PACKING = [
    ("必须带", "must", [
        ("passport", "护照 ×4（检查有效期）"),
        ("flight", "机票 / 电子行程单（去程 NH802、回程 NH801）"),
        ("car", "接机专车预订确认（Klook）"),
        ("disney", "[[disney]] 12/7 门票（已绑定官方 App）"),
        ("cash", "日元现金（分开放）"),
        ("cards", "银行卡（已开通外币或海外使用）"),
        ("iccards", "交通卡（若有）"),
        ("phone", "手机和充电线"),
        ("plug", "转换插头：日本是 A 型两扁脚插座，电压 100V（大部分手机充电器都支持 100–240V）"),
        ("powerbank", "充电宝（只能随身带上飞机，每人最多 2 个）"),
        ("data", "手机上网：开通漫游或买好 eSIM"),
        ("meds", "药物（多带几天的量）"),
        ("insurance", "旅游保险资料（保单号、紧急联络电话）"),
        ("aptpw", "记住公寓密码（网站上查看名称和地址要用）"),
    ]),
    ("尽量带", "should", [
        ("coat", "保暖衣物：厚外套、帽子、手套、围巾（12 月约 5–13°C，河边和海边风大）"),
        ("kidwarm", "孩子的保暖衣物和一套备用衣服"),
        ("shoes", "好走、防滑的鞋（[[meijijingu]]是碎石路）"),
        ("knee", "护膝 ×2"),
        ("stick", "登山杖或手杖（膝盖不好的家人）"),
        ("bottle", "保温水壶（痛风患者要多喝水）"),
        ("kairo", "暖暖包（日本便利店也买得到）"),
        ("towel", "小毛巾或手帕（日本公厕常常没有擦手纸）"),
        ("coinpurse", "零钱包（日本硬币多）"),
    ]),
    ("能带更好", "nice", [
        ("bag", "折叠购物袋（日本商店的塑料袋要收费）"),
        ("wipes", "湿纸巾、口罩"),
        ("lipbalm", "润唇膏、护手霜（冬天干燥）"),
        ("kidfun", "孩子在飞机上和排队时玩的小玩具或绘本"),
        ("trash", "小垃圾袋（日本街上垃圾桶很少）"),
    ]),
    ("可选", "opt", [
        ("umbrella", "折叠伞"),
        ("camera", "相机、备用电池和充电器（电池随身带上飞机，接点要保护好）"),
        ("powerbank2", "第二个充电宝（12/4 和 12/7 是长天）"),
        ("slippers", "室内拖鞋（公寓可能已有）"),
        ("laundry", "晾衣夹、洗衣袋"),
        ("snack", "家乡零食（孩子饿时救急）"),
    ]),
]


def build_packing():
    out = head("出发前清单 · 东京亲子行程", "")
    out += """<header class="top"><a href="index.html" class="back">← 返回行程</a></header>
<main class="wrap">
<h1>🧳 出发前清单</h1>
<p class="lead">打勾的记录只保存在这部手机上，不会上传。<span id="packcount"></span></p>
"""
    for title, cls, items in PACKING:
        out += f'<section class="card pack {cls}"><h2>{title}</h2><ul class="checklist">'
        for iid, text in items:
            out += f'<li><label><input type="checkbox" data-id="{iid}"><span>{render(text)}</span></label></li>'
        out += "</ul></section>"
    out += """<p><button type="button" id="packreset" class="resetbtn">清除所有勾选</button></p>
</main>
"""
    out += foot("")
    return out


# 公寓附近（以すき家 森下店为中心约 500 米内）的店。资料整理自 Google 地图，营业时间以店家为准。
# (类别, 中文说明名, 日文名或None, 读音或None, 距离米, 营业时间, 备注, 地图搜索词)
# NEARBY_LL：地图搜索词 -> 经纬度（嵌入地图用经纬度定位，保证有标记）
NEARBY = [
    ("便利店", "FamilyMart", "ファミリーマート", None, 33, "24 小时", "", "ファミリーマート 江東区森下2-17-6"),
    ("便利店", "Lawson・Three-F", "ローソン・スリーエフ", None, 68, "24 小时", "有 ATM。", "ローソン スリーエフ 江東区森下2-23-2"),
    ("便利店", "Lawson", "ローソン", None, 126, "24 小时", "有 ATM。", "ローソン 江東区森下1-16-10"),
    ("便利店", "7-Eleven（森下站南）", "セブン-イレブン", None, 152, "24 小时", "", "セブンイレブン 江東区森下2-2-2"),
    ("便利店", "7-Eleven", "セブン-イレブン", None, 166, "24 小时", "离车站最近。", "セブンイレブン 江東区森下1-10-6"),
    ("超市", "My Basket 森下站南店", "まいばすけっと 森下駅南店", "まいばすけっと もりしたえきみなみてん", 249, "7:00–24:00", "小型超市，买水、水果、熟食很方便。", "まいばすけっと 森下駅南店"),
    ("超市", "Olympic 森下店", "オリンピック 森下店", "オリンピック もりしたてん", 443, "10:00–21:45", "较大的超市兼生活用品。", "オリンピック 森下店 江東区新大橋1-3-11"),
    ("超市", "My Basket 森下万年桥通店", "まいばすけっと 森下万年橋通り店", "まいばすけっと もりしたまんねんばしどおりてん", 483, "8:00–23:00", "", "まいばすけっと 森下万年橋通り店"),
    ("药妆店", "Kusuri no Fukutaro", "くすりの福太郎 森下駅前店", "くすりのふくたろう もりしたえきまえてん", 77, "10:00–22:30", "药品、日用品、零食。", "くすりの福太郎 森下駅前店"),
    ("快餐・定食", "すき家（牛肉饭）", "すき家", "すきや", 0, "4:00–次日 3:00", "本页的中心点。平板点餐，有中文和英文。", "すき家 江東区森下2-18-8"),
    ("快餐・定食", "松屋（牛肉饭・定食）", "松屋", "まつや", 67, "24 小时", "早餐、晚餐都方便。", "松屋 森下店 江東区森下2-17-1"),
    ("快餐・定食", "Kogane 制面所 森下店（讃岐乌冬）", "こがね製麺所 森下店", "こがねせいめんじょ もりしたてん", 210, "11:00–22:00", "自助式讃岐乌冬店：先选乌冬，再自己夹天妇罗，最后结账。", "こがね製麺所 森下店 江東区新大橋3-3-5"),
    ("快餐・定食", "Renge 食堂 Toshu（中华定食）", "れんげ食堂Toshu", "れんげしょくどうToshu", 295, "10:30–23:00（周末到 22:30）", "平板点餐，有图片；便宜、上菜快。", "れんげ食堂Toshu 森下店"),
    ("中华料理", "桃华", "桃華", "とうか", 50, "11:30–13:30、18:00–20:30（周六、周日休）", "小型家庭式中华料理。", "桃華 江東区森下2-17-3"),
    ("中华料理", "兴隆菜馆", "興隆菜館", "こうりゅうさいかん", 334, "11:00–14:30、17:00–23:30（周一休）", "店员会说中文。", "興隆菜館 江東区常盤2-12-11"),
    ("中华料理", "楽楽（有店猫）", "楽楽", "らくらく", 469, "11:00–14:00、17:30–21:00 最后点餐（周一、周二休；周一遇假日照常营业，该周改休周二、周三）", "1930 年创业的老字号中华料理，店里有两只猫；有半份菜可点。人多请先预约。", "楽楽 江東区森下3-13-2"),
    ("拉面", "Ramen 汉", "らーめん漢", "らーめんかん", 106, "11:00–14:00、18:00–23:00（周末到 22:00；周一休）", "痛风：别喝汤；招牌纯猪肝饭嘌呤很高，别点。只有柜台座位。", "らーめん漢 江東区森下2-2-5"),
    ("拉面", "拉面 吉田屋", "ラーメン 吉田屋", "ラーメン よしだや", 283, "24 小时", "早上 6:00–11:00 有限定「朝拉面」：中华荞麦面（中華そば）750 日元，附白饭、纳豆、渍物。痛风：别喝汤。", "ラーメン吉田屋 江東区常盤2-10-6"),
    ("和食・居酒屋", "寿司 Bar 小路小路", "すしBar 小路小路", "すしBar こうじこうじ", 116, "18:00–22:00（周三休；周日另有午餐）", "价位较高（约 1 万日元起），不能刷卡。", "すしBar 小路小路 江東区森下1-15-1"),
    ("和食・居酒屋", "大众鱼酒场 涩田（海鲜居酒屋，原 Kaito Seafood Bar）", "大衆《魚》酒場 渋田", "たいしゅう《うお》さかば しぶた", 45, "14:30–次日 2:00（每天）", "丰洲直送海鲜，有烤鱼、炸物、海鲜盖饭；17:00 前有限定优惠菜单。2 楼有 35 个座位，适合一家人。痛风：少点海胆、鱼子、白子，可以选烤鱼、炸物和定食。", "大衆魚酒場 渋田 江東区森下2-17-7"),
    ("和食・居酒屋", "杉", "杉", "すぎ", 163, "17:00–21:00（周日休）", "老夫妇经营的小居酒屋。", "杉 江東区森下1-5-7"),
    ("和食・居酒屋", "定食咖啡馆 Rahan", "定食カフェ ラハン", "ていしょくカフェ ラハン", 186, "12:00–15:00、18:00–22:00（周四、每月第 3 个周三休）", "定食、便当。", "定食カフェ ラハン 江東区森下2-4-5"),
    ("和食・居酒屋", "三代目 Maruten 森下店", "三代目まる天 森下店", "さんだいめまるてん もりしたてん", 197, "17:00–23:00（周三休）", "海鲜和东北地方日本酒；晚上较热门，可先打电话订位。", "三代目まる天 森下店"),
    ("和食・居酒屋", "Robou（天妇罗・生鱼片）", "居酒屋 ろぼう", "いざかや ろぼう", 280, "11:30–13:00、17:30–23:00（周末只有晚上；休息日各网站说法不一，周一或周二）", "座位约 10 个。", "居酒屋 ろぼう 江東区新大橋3-9-7"),
    ("和食・居酒屋", "麺打処いいじま（荞麦面）", "麺打処いいじま", "めんうちどころいいじま", 306, "17:30–22:00（周一、周日休）", "", "麺打処いいじま 江東区森下3-6-11"),
    ("和食・居酒屋", "三国屋（荞麦面）", "そば処 三国屋", "そばどころ みくにや", 418, "11:30–14:00、17:00–22:00（周日休）", "", "三国屋 江東区新大橋2-16-5"),
    ("西餐", "洋食屋 键", "洋食屋 鍵", "ようしょくや かぎ", 15, "11:30–14:00、17:00–21:00（周五、周六、周日休）", "家常洋食：蛋包饭、炸物、咖喱，午餐 650 日元起；可外带，也能用 Uber Eats 外送。", "洋食屋 鍵 江東区森下2-19-1"),
    ("西餐", "Mont Blanc 森下店（汉堡排）", "モンブラン 森下店", "モンブラン もりしたてん", 39, "11:00–14:30、17:00–21:00（周一、周二、周日休；遇公众假期照常营业，次日补休）", "1979 年创业的老字号洋食店，招牌是厚汉堡排，中午常排队。", "モンブラン 森下店"),
    ("西餐", "Aoneco（意大利菜）", None, None, 146, "17:00–23:30", "", "Aoneco 江東区森下1-10-7"),
    ("西餐", "Bistro Chipie（法国菜）", None, None, 170, "17:00–24:00（周一休）", "", "Bistro Chipie 江東区森下1-5-8"),
    ("面包・咖啡", "piquant（gonno bakery market）", None, None, 143, "8:00–16:00（周四休）", "早餐买面包很方便。", "piquant gonno bakery market 江東区森下1-11-7"),
    ("面包・咖啡", "Chigaya Bakery", None, None, 170, "10:00–18:00", "", "Chigaya Bakery 江東区森下3-5-11"),
    ("面包・咖啡", "Boulangerie MAISON NOBU", None, None, 462, "9:00–18:00（周一至周三休）", "", "Boulangerie MAISON NOBU 江東区森下3-14-1"),
    ("投币洗衣", "Aslaundry 森下店", "アスランドリー 森下店", "アスランドリー もりしたてん", 188, "24 小时", "可洗烘一体，约 50 分钟 1,000 日元。", "アスランドリー 森下店"),
    ("投币洗衣", "LiLLi Wash", None, None, 271, "24 小时", "", "LiLLi Wash 江東区菊川1-2-7"),
    ("投币洗衣", "Coin Laundry Pierrot 森下", None, None, 406, "24 小时", "可用信用卡，有中英文菜单。", "コインランドリー ピエロ 江東区森下3-11-12"),
]

# 有非红肉、非海鲜选择的店（只列有资料的）：zh 名 -> 说明
NONRED = {
    "すき家（牛肉饭）": "鸡肉碎盖饭（とりそぼろ丼），也有儿童版",
    "Renge 食堂 Toshu（中华定食）": "天津饭（蛋）；也常有炸鸡块类定食",
    "麺打処いいじま（荞麦面）": "荞麦面（汤底是鲣鱼高汤）",
    "三代目 Maruten 森下店": "盐烤青森土鸡（シャモロック）、岩手土鸡炸鸡块、日式煎蛋卷（出し巻き玉子），还有不少蔬菜小菜（官网菜单，龟户、森下两店共用）",
    "定食咖啡馆 Rahan": "午餐的鸡腿肉定食（若鶏もも肉のしょっつる焼き，用秋田鱼露腌的烤鸡）每个月都有；其他如季节蔬菜咖喱会更换。也可以加点纳豆、生鸡蛋",
    "楽楽（有店猫）": "鸡肉炒饭（チキンライス）、蛋包饭（オムライス）、蛋炒饭（玉子チャーハン）、蛋花汤（玉子スープ）、香菇汤（椎茸スープ）",
    "兴隆菜馆": "鸡肉：油淋鸡、炸子鸡、黑醋炸鸡、辣子炸鸡、白果鸡丁、腰果鸡丁（880–900 日元）；蛋、豆腐：番茄炒蛋、韭菜炒蛋、干烧炒蛋、红烧豆腐（800–880 日元）。麻婆豆腐和家常豆腐有肉末或猪肉",
    "桃华": "炸鸡块（鶏の唐揚げ）550 日元、香辣葱酱炸鸡（鶏唐揚げピリ辛ネギソース）730 日元、糖醋炸鸡（鶏唐揚げ甘酢あん）730 日元",
    "Kogane 制面所 森下店（讃岐乌冬）": "鸡肉天妇罗（鶏天）、釜玉乌冬（拌生蛋）、温泉蛋乌冬（温玉ぶっかけ）、卤蛋天妇罗、蔬菜天妇罗（野菜かき揚げ、なんきん）、甜豆皮（おあげさん）",
    "Aoneco（意大利菜）": "披萨（玛格丽特、四种奶酪）、番茄意面（ポモドーロ）、蔬菜沙拉、番茄奶酪（カプレーゼ）、奶酪拼盘、薯条等；另有烤鸭胸。痛风：鸡肝酱（鶏白レバーのペースト）嘌呤很高，别点。菜单按季节更换",
    "Bistro Chipie（法国菜）": "芥末烤鸡配奶油酱（大山鶏のマスタード焼き）1,350 日元；沙拉、胡萝卜丝沙拉、腌菜、三种薯类冻（お芋のテリーヌ）、奶酪拼盘",
    "洋食屋 键": "南蛮炸鸡（チキン南蛮）1 块 670、2 块 770 日元；蛋包饭（オムライス，番茄酱 770、半熟蛋配多蜜酱汁 870 日元）；蔬菜沙拉 480 日元",
    "三国屋（荞麦面）": "午餐套餐有亲子丼（親子丼）、炸鸡块（若鶏唐揚げのおろしポン酢）、南蛮炸鸡（若鶏南蛮唐揚げ），各 950 日元，附荞麦面或乌冬面和小菜",
}

# 店家官网 / 社媒：zh 名 -> [(标签, URL)]（只放查得到的）
NEAR_LINKS = {
    "FamilyMart": [("官网", "https://www.family.co.jp/")],
    "Lawson・Three-F": [("官网", "https://www.lawson.co.jp/")],
    "Lawson": [("官网", "https://www.lawson.co.jp/")],
    "7-Eleven（森下站南）": [("官网", "https://www.sej.co.jp/")],
    "7-Eleven": [("官网", "https://www.sej.co.jp/")],
    "My Basket 森下站南店": [("官网", "https://www.mybasket.co.jp/")],
    "My Basket 森下万年桥通店": [("官网", "https://www.mybasket.co.jp/")],
    "Kusuri no Fukutaro": [("官网", "https://www.kusurinofukutaro.co.jp/")],
    "すき家（牛肉饭）": [("官网", "https://www.sukiya.jp/")],
    "松屋（牛肉饭・定食）": [("官网", "https://www.matsuyafoods.co.jp/matsuya/")],
    "Renge 食堂 Toshu（中华定食）": [("官网", "https://www.toshu.co.jp/renge_toshu/index.html"), ("X", "https://x.com/renge_PR")],
    "三代目 Maruten 森下店": [("官网菜单", "https://www.maruten-3.com/sp/menu/")],
    "定食咖啡馆 Rahan": [("Instagram", "https://www.instagram.com/rahan_morishita/")],
    "Ramen 汉": [("Instagram", "https://www.instagram.com/ramenkan/")],
    "Kogane 制面所 森下店（讃岐乌冬）": [("官网菜单", "https://www.koganeseimensyo.com/meal.html")],
    "Bistro Chipie（法国菜）": [("官网", "https://bistro-chipie.com/"), ("Instagram", "https://www.instagram.com/bistro_chipie/")],
    "Mont Blanc 森下店（汉堡排）": [("官网", "https://monburan.co.jp/montblanc-morishita/"), ("LINE", "https://lin.ee/heRPNS9"), ("Instagram", "https://www.instagram.com/monburan_official/")],
    "Chigaya Bakery": [("Instagram", "https://www.instagram.com/chigaya_morishita/")],
    "Boulangerie MAISON NOBU": [("Instagram", "https://www.instagram.com/maison_nobu/")],
}

# 适合的鱼类（嘌呤较低或中等的鱼；不含虾蟹贝类、鱼卵）：zh 名 -> 说明
FISH = {
    "定食咖啡馆 Rahan": "静冈三文鱼西京烧定食（静岡サーモンの西京焼き）",
    "Kogane 制面所 森下店（讃岐乌冬）": "沙钻鱼天妇罗（キス天）",
    "三国屋（荞麦面）": "午餐的味噌煮鲭鱼套餐（サバの味噌煮）、迷你鳗鱼饭套餐（ミニうな丼）；这两种嘌呤属中等，偶尔吃可以",
    "三代目 Maruten 森下店": "三文鱼饭团、三文鱼茶泡饭（鮭のおにぎり・お茶漬け）；每月菜单常有烤鱼、炸鲽鱼等白身鱼",
    "洋食屋 键": "三文鱼油淋（サーモンのユーリンチー）710 日元，是店家原创招牌；炸竹荚鱼（アジフライ）520 日元，嘌呤中等，偶尔吃可以",
    "Bistro Chipie（法国菜）": "烟熏三文鱼塔塔（スモークサーモンのタルタル）、当日鲜鱼（本日の鮮魚）",
}

NEARBY_LL = {"洋食屋 鍵 江東区森下2-19-1": [35.6881982, 139.7988258], "大衆魚酒場 渋田 江東区森下2-17-7": [35.6878837, 139.798953], "らーめん漢 江東区森下2-2-5": [35.6872647, 139.7984919], "セブンイレブン 江東区森下1-10-6": [35.687816999999995, 139.79689109999998], "ローソン 江東区森下1-16-10": [35.6881511, 139.7972658], "ファミリーマート 江東区森下2-17-6": [35.687910800000004, 139.7986856], "ローソン スリーエフ 江東区森下2-23-2": [35.6887754, 139.7983679], "セブンイレブン 江東区森下2-2-2": [35.6868519, 139.79849339999998], "まいばすけっと 森下駅南店": [35.6859914, 139.7982537], "オリンピック 森下店 江東区新大橋1-3-11": [35.6874588, 139.79384729999998], "まいばすけっと 森下万年橋通り店": [35.6857536, 139.7942496], "くすりの福太郎 森下駅前店": [35.6877116, 139.7980738], "すき家 江東区森下2-18-8": [35.68821, 139.7986626], "松屋 森下店 江東区森下2-17-1": [35.68762, 139.798521], "れんげ食堂Toshu 森下店": [35.685556, 139.798689], "こがね製麺所 森下店 江東区新大橋3-3-5": [35.6876783, 139.7964269], "興隆菜館 江東区常盤2-12-11": [35.6852156, 139.7983236], "桃華 江東区森下2-17-3": [35.6877936, 139.7984428], "楽楽 江東区森下3-13-2": [35.685513, 139.802653], "ラーメン吉田屋 江東区常盤2-10-6": [35.6856821, 139.7982874], "居酒屋 ろぼう 江東区新大橋3-9-7": [35.6881103, 139.7955678], "三代目まる天 森下店": [35.6898626, 139.79787], "Kaito Seafood Bar 江東区森下2-17-7": [35.6878837, 139.798953], "杉 江東区森下1-5-7": [35.6867891, 139.7982047], "すしBar 小路小路 江東区森下1-15-1": [35.688496, 139.797426], "三国屋 江東区新大橋2-16-5": [35.689651, 139.794392], "麺打処いいじま 江東区森下3-6-11": [35.687775699999996, 139.8020082], "定食カフェ ラハン 江東区森下2-4-5": [35.6865484, 139.7989378], "モンブラン 森下店": [35.6881975, 139.7990958], "Aoneco 江東区森下1-10-7": [35.687852299999996, 139.79711179999998], "Bistro Chipie 江東区森下1-5-8": [35.6867302, 139.79820469999999], "piquant gonno bakery market 江東区森下1-11-7": [35.6875096, 139.7973388], "Chigaya Bakery 江東区森下3-5-11": [35.6876619, 139.8004159], "Boulangerie MAISON NOBU 江東区森下3-14-1": [35.6857153, 139.80275269999998], "アスランドリー 森下店": [35.6897896, 139.7979341], "LiLLi Wash 江東区菊川1-2-7": [35.6901237, 139.8005197], "コインランドリー ピエロ 江東区森下3-11-12": [35.6856776, 139.8018983]}


def name_html(zh, ja, kana):
    if not ja or ja == zh:
        if ja and kana and KANJI_RUN.search(ja):
            segs = mono_segments(ja, kana)
            return ruby_html(segs) if segs else ja
        return html.escape(zh)
    if kana and KANJI_RUN.search(ja):
        segs = mono_segments(ja, kana)
        jp = ruby_html(segs) if segs else f"{ja}・{kana}"
    else:
        jp = ja
    return f'<span class="zh">{html.escape(zh)}</span><span class="jp">（{jp}）</span>'


def build_nearby():
    out = head("公寓附近的店 · 东京亲子行程", "../")
    out += render("""<header class="top"><a href="../index.html#d12-2" class="back">← 返回行程</a></header>
<main class="wrap">
<h1>🏪 公寓附近的店</h1>
<p class="lead">以「@SUKIYA@」为中心，约 500 米内的便利店、超市、药妆店、餐厅和投币洗衣店。距离是从すき家算起的直线距离，营业时间以店家为准（资料整理自 Google 地图）。标 🐔 的店已确认有不是红肉、也不是海鲜的选择（例如鸡肉、蛋）；没有标的店不代表没有，只是还没有资料。🐟 是嘌呤较低或中等、比较适合痛风的鱼类菜（不含虾、蟹、贝类和鱼卵）。</p>
<section class="card"><h2>一览</h2><div class="tablewrap"><table class="near"><thead><tr><th>名称</th><th>类型</th><th>距离</th><th>营业时间</th></tr></thead><tbody>
""")
    out = out.replace("@SUKIYA@", name_html("すき家 森下店", "すき家 森下店", "すきや もりしたてん"))
    for i, (cat, zh, ja, kana, dist, hours, note, q) in enumerate(NEARBY):
        mark = ' <span class="nr" title="确认有非红肉、非海鲜选择">🐔</span>' if zh in NONRED else ''
        out += f'<tr><td><a href="#n{i}">{name_html(zh, ja, kana)}</a>{mark}</td><td>{cat}</td><td>{dist} 米</td><td>{html.escape(hours)}</td></tr>'
    out += "</tbody></table></div></section>"
    cur = None
    for i, (cat, zh, ja, kana, dist, hours, note, q) in enumerate(NEARBY):
        if cat != cur:
            if cur is not None:
                out += "</section>"
            out += f'<section class="card"><h2>{cat}</h2>'
            cur = cat
        qq = quote(q)
        lat, lng = NEARBY_LL[q]
        ll = f"{lat:.6f},{lng:.6f}"
        out += f"""<div class="place" id="n{i}"><h3>{name_html(zh, ja, kana)}</h3>
<p>距离约 {dist} 米 · {html.escape(hours)}{('<br>🐔 <b>确认有非红肉、非海鲜选择</b>：' + html.escape(NONRED[zh])) if zh in NONRED else ''}{('<br>🐟 <b>适合的鱼类</b>：' + html.escape(FISH[zh])) if zh in FISH else ''}{('<br>' + render(note)) if note else ''}</p>
<div class="map"><iframe src="https://maps.google.com/maps?q={ll}&hl=zh-CN&z=17&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="地图：{html.escape(zh)}"></iframe></div>
<p class="maplinks"><a href="https://www.google.com/maps/search/?api=1&query={qq}" target="_blank" rel="noopener">在 Google 地图打开</a> · <a href="https://www.google.com/maps/dir/?api=1&destination={qq}&travelmode=walking" target="_blank" rel="noopener">步行导航</a>{''.join(f' · <a href="{u}" target="_blank" rel="noopener">{l}</a>' for l, u in NEAR_LINKS.get(zh, []))}</p></div>"""
    out += "</section>"
    out += render("""<section class="card tips"><h2>💡 提示</h2><ul>
<li>痛风：居酒屋、寿司、海鲜店多生鱼片、海胆、鱼子，少点这些；拉面别喝汤。牛肉饭、定食、中华料理比较容易选。</li>
<li>很多小店周一或周日休息，出门前在 Google 地图上再确认。</li>
<li>便利店和超市的熟食、饭团、水果，适合当早餐或宵夜。</li>
</ul></section>
</main>
""")
    out += foot("../")
    return out

# 前一晚买票提醒：key -> 提醒文字
REMINDERS = {
    "skytree": "🎫 买明天的票：[[skytree]][[tembo]] 16:00 左右的时段票（官网）。不买也行，当天 4 楼有当日票。",
    "cruise": "🎫 买明天的票：在官网查 13:00 左右[[asakusa]]→[[odaiba]]的船有没有空位，有就订；也可以明早到码头再买。",
    "departure": "🚕 考虑预订 12/10 专车（公寓 → [[narita]]，10:00 退房后出发），或决定改坐巴士、电车。",
    "sanriocafe": "🍰 在 TableCheck 订 12/9（周三）11:00 SANRIO CAFE 原宿店 4 人的位子（每人座位费 800 日元）。",
}

# ---------------------------------------------------------------------------
GA = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>"""


def asset_ver(rel):
    """静态文件版本号（内容哈希），避免手机用旧缓存。"""
    import hashlib
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def head(title, prefix):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>{html.escape(title)}</title>
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="manifest" href="{prefix}manifest.webmanifest">
<link rel="apple-touch-icon" href="{prefix}icons/apple-touch-icon.png">
<meta name="theme-color" content="#c8102e">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="东京行程">
<script>try{{var f=localStorage.getItem("fs");if(f)document.documentElement.style.fontSize=f+"px";}}catch(e){{}}</script>
<link rel="stylesheet" href="{prefix}style.css?v={asset_ver('style.css')}">
{GA}
</head>
<body>
"""


def foot(prefix):
    return f"""<div class="fontctl" role="group" aria-label="字体大小"><button type="button" data-fs="-1" aria-label="字体变小">A−</button><button type="button" data-fs="1" aria-label="字体变大">A+</button></div>
<footer class="foot">2026 东京亲子行程 · 开放时间和票价以各官网为准</footer>
<script src="{prefix}js/main.js?v={asset_ver('js/main.js')}" data-root="{prefix}"></script>
</body>
</html>
"""


def spot_order():
    order = []
    for date, wd, theme, items in DAYS:
        for t, key in items:
            if key.startswith(("remind:", "note:", "link:", "same:", "opt:")):
                continue
            order.append((date, wd, t, key))
        for t, key in ALT_DAYS.get(date, (None, []))[1]:
            order.append((date, wd, t, key))
    return order


_ENC_CACHE = {}


def enc_blob(name):
    """加密资料（公寓 apartment、专车 car）。明文放在仓库外的目录（环境变量 TOKYO_SECRET_DIR），
    密码取自其中 apartment.json 的 password。PBKDF2-SHA256（60 万次）派生 AES-256-GCM 密钥。
    仓库里只存加密结果 tools/<name>.enc.json。"""
    if name in _ENC_CACHE:
        return _ENC_CACHE[name]
    enc_path = os.path.join(ROOT, "tools", f"{name}.enc.json")
    sdir = os.environ.get("TOKYO_SECRET_DIR")
    if sdir and (os.environ.get("TOKYO_REENCRYPT") or not os.path.exists(enc_path)):
        import base64
        import json
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        pw = json.load(open(os.path.join(sdir, "apartment.json"), encoding="utf-8"))["password"]
        sec = json.load(open(os.path.join(sdir, f"{name}.json"), encoding="utf-8"))
        sec.pop("password", None)
        if sec.get("photo"):
            with open(sec["photo"], "rb") as fh:
                sec["photo"] = "data:image/jpeg;base64," + base64.b64encode(fh.read()).decode()
        salt, iv, it = os.urandom(16), os.urandom(12), 600000
        key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=it).derive(pw.encode())
        ct = AESGCM(key).encrypt(iv, json.dumps(sec, ensure_ascii=False).encode(), None)
        b64 = lambda b: base64.b64encode(b).decode()
        with open(enc_path, "w", encoding="utf-8") as f:
            json.dump({"salt": b64(salt), "iv": b64(iv), "iter": it, "ct": b64(ct)}, f)
    with open(enc_path, encoding="utf-8") as f:
        _ENC_CACHE[name] = f.read().strip()
    return _ENC_CACHE[name]


def lock_form(name, hint):
    return (f'<div class="lockbox" data-name="{name}"><form class="unlockform"><input type="password" placeholder="{hint}" '
            'autocomplete="current-password" aria-label="密码"><button type="submit">查看</button></form>'
            '<p class="apterr" hidden>密码不对，请再试一次。</p></div>')


def build_spot(key, idx, order):
    s = SPOTS[key]
    date, wd, t, _ = order[idx]
    def ul(items):
        return "<ul>" + "".join(f"<li>{render(i)}</li>" for i in items) + "</ul>"

    need, tnotes = s["ticket"]
    badge = '<span class="badge buy">需要买票</span>' if need else '<span class="badge free">免费 / 无需买票</span>'
    links = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{render(n)} ↗</a></li>' for n, u in s["links"]) or "<li>—</li>"
    blocks = []
    has_apt = False
    for n, (pname, pdesc, pq, paddr) in enumerate(PLACES[key], 1):
        if pname == APT:
            has_apt = True
            blocks.append(f"""<div class="place apt"><h3><span class="num">{n}</span>🔒 公寓</h3>
<p>{render(pdesc)}</p>
{lock_form("apt", "输入密码查看名称和地址")}</div>""")
            continue
        q = quote(pq)
        embed = f"https://maps.google.com/maps?q={q}&hl=zh-CN&z=16&output=embed"
        nav_url = f"https://www.google.com/maps/dir/?api=1&destination={q}&travelmode=transit"
        search_url = f"https://www.google.com/maps/search/?api=1&query={q}"
        addr_html = f'<p class="addr">日文地址：{paddr} <button class="copy" data-copy="{paddr}">复制</button></p>' if paddr else ""
        blocks.append(f"""<div class="place"><h3><span class="num">{n}</span>{render(pname)}</h3>
<p>{render(pdesc)}</p>
<div class="map"><iframe src="{embed}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="地图：{html.escape(plain(pname))}"></iframe></div>
{addr_html}<p class="maplinks"><a href="{search_url}" target="_blank" rel="noopener">在 Google 地图打开</a> · <a href="{nav_url}" target="_blank" rel="noopener">导航到这里</a></p></div>""")
    extra_html = "".join(f'<section class="card"><h2>{render(t)}</h2><ol class="steps">' + "".join(f"<li>{render(x)}</li>" for x in items) + "</ol></section>" for t, items in s.get("extra", []))
    img_html = ""
    for iu, ia in s.get("images", []):
        img_html += f'<section class="card"><h2>🖼️ {render(ia)}</h2><a href="../{iu}" target="_blank" rel="noopener"><img class="photo" src="../{iu}" alt="{html.escape(plain(ia))}" loading="lazy"></a><p class="note-small">点图片可放大。图片来自 Klook。</p></section>'
    places_html = '<section class="card"><h2>📍 地点</h2>' + "".join(blocks) + "</section>"
    used = (["apt"] if has_apt else []) + [n for n, _ in s.get("locked", [])]
    locked_html = "".join(f'<section class="card"><h2>🔒 {t}</h2>{lock_form(n, "输入密码查看")}</section>' for n, t in s.get("locked", []))
    places_html = locked_html + places_html + "".join(
        f'<script type="application/json" class="enc" data-name="{n}">{enc_blob("apartment" if n == "apt" else n)}</script>' for n in used)

    remind_html = ""
    for d_date, d_wd, d_theme, d_items in DAYS:
        keys = [k for _, k in d_items]
        if key in keys:
            later = keys[keys.index(key) + 1:]
            spots_after = [k for k in later if not k.startswith(("remind:", "note:", "link:", "opt:"))]
            rems = [k.split(":", 1)[1] for k in later if k.startswith("remind:")]
            if rems and not spots_after:
                remind_html = '<section class="card remindcard"><h2>🎫 今晚提醒</h2><ul>' + "".join(
                    f'<li><a href="{r}.html">{render(REMINDERS[r])}</a></li>' for r in rems) + "</ul></section>"
    alt_html = ""
    if s.get("alt"):
        alt_html = f'<section class="card alt"><h2>🔁 替代方案</h2>{ul(s["alt"])}</section>'

    prev_html = next_html = ""
    if idx > 0:
        pk = order[idx - 1][3]
        prev_html = f'<a class="pn" href="{pk}.html">← {plain(SPOTS[pk]["title"])}</a>'
    if idx < len(order) - 1:
        nk = order[idx + 1][3]
        next_html = f'<a class="pn next" href="{nk}.html">{plain(SPOTS[nk]["title"])} →</a>'

    also = [f"{d}（{w}）" for d, w, _, its in DAYS if any(k == "same:" + key for _, k in its)]
    also_html = f'<p class="note-small">也可能改在 {"、".join(also)}：12/6 没选这个方案的话，就放到这一天。</p>' if also else ""
    body = head(plain(s["title"]) + " · 东京亲子行程", "../")
    body += f"""<header class="top"><a href="../index.html#d{date.replace('/', '-')}" class="back">← 返回行程</a></header>
<main class="wrap">
<p class="when">{date}（{wd}）· {s['when'].split('）', 1)[-1] if '）' in s['when'] else s['when']}</p>{also_html}
<h1>{render(s['title'])}</h1>
<p class="lead">{render(s['summary'])}</p>
{extra_html}
{img_html}
{places_html}
<section class="card"><h2>🚇 换乘指引</h2>{ul(s['transit'])}</section>
<section class="card"><h2>🚕 出租车上下车点</h2>{ul(s['taxi'])}</section>
<section class="card"><h2>🕘 开放时间 / 休息日</h2><p class="check">{render(s['check'])}</p>{ul(s['open'])}</section>
<section class="card"><h2>🎫 门票</h2><p>{badge}</p>{ul(tnotes)}</section>
<section class="card"><h2>🔗 官网</h2><ul class="links">{links}</ul></section>
{alt_html}
{remind_html}
<section class="card tips"><h2>💡 膝盖 / 痛风 / 亲子提示</h2>{ul(s['tips'])}</section>
<nav class="prevnext">{prev_html}{next_html}</nav>
</main>
"""
    body += foot("../")
    return body


def build_index(order):
    out = head("东京亲子行程 2026/12/2–12/10", "")
    out += render("""<header class="hero">
<h1>东京亲子行程</h1>
<p>2026 年 12 月 2 日 – 12 月 10 日 · 两大一小一老</p>
<div class="facts">
<div><b>去程</b>NH802 · 12/2 14:30 抵达[[narita]][[t1]] · 16:00 专车接机（Klook）</div>
<div><b>回程</b>NH801 · 12/10 约 18:20 从[[narita]][[t1]]起飞 · 10:00 退房</div>
<div><b>公寓</b><a href="spots/hotel.html">森下站附近</a>（名称和地址在详情页，需密码）</div>
</div>
<p id="countdown" class="countdown"></p>
<p class="packlink"><a href="packing.html">🧳 出发前清单</a></p>
<div id="install" class="install" hidden>
<button id="installBtn" type="button" hidden>📲 安装到手机</button>
<p id="iosHint" hidden>📲 安装：在 Safari 点底部「分享」按钮，再选「添加到主屏幕」。</p>
</div>
</header>
<main class="wrap">
""")
    # 东京时间过了当天 23:59 的行程，不再写进主页（详情页照常生成）。
    # TOKYO_NOW=2026-12-05T00:10 可用于测试。
    now = os.environ.get("TOKYO_NOW")
    now = (datetime.datetime.fromisoformat(now) if now else
           datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).replace(tzinfo=None))
    for date, wd, theme, items in DAYS:
        mm, dd = (int(x) for x in date.split("/"))
        if now >= datetime.datetime(2026, mm, dd, 23, 59):
            continue
        did = "d" + date.replace("/", "-")
        out += f'<section class="day" id="{did}" data-date="2026-{int(date.split("/")[0]):02d}-{int(date.split("/")[1]):02d}">'
        out += f'<h2><span class="date">{date}</span><span class="wd">{wd}</span>{render(theme)}</h2><ol class="items">'
        rows = list(items)
        if date in ALT_DAYS:
            rows.append(("", "or:" + ALT_DAYS[date][0]))
            rows += ALT_DAYS[date][1]
        for t, key in rows:
            if key.startswith("opt:"):
                badge, text = key[4:].split("|", 1)
                out += f'<li class="orrow"><div><span class="or">{badge}</span>{render(text)}</div></li>'
                continue
            if key.startswith("same:"):
                key = key[5:]
            if key.startswith("or:"):
                out += f'<li class="orrow"><div><span class="or">或者</span>{render(key[3:])}</div></li>'
                continue
            if key.startswith("link:"):
                _, page, label = key.split(":", 2)
                out += f'<li class="linkrow"><a href="spots/{page}.html"><span class="time">{t}</span><span class="name">{render(label)}</span><span class="arrow">›</span></a></li>'
                continue
            if key.startswith("note:"):
                out += f'<li class="note"><div><span class="time">{t}</span><span class="name">{render(key[5:])}</span><span class="arrow" aria-hidden="true"></span></div></li>'
                continue
            if key.startswith("remind:"):
                target = key.split(":", 1)[1]
                out += f'<li class="remind"><a href="spots/{target}.html"><span class="time">{t}</span><span class="name">{render(REMINDERS[target])}</span><span class="arrow">›</span></a></li>'
                continue
            s = SPOTS[key]
            flag = ""
            if s["check"].startswith("⚠️"):
                flag = '<span class="warn">需确认</span>'
            out += f'<li><a href="spots/{key}.html"><span class="time">{t}</span><span class="name">{render(s["title"])}{flag}</span><span class="arrow">›</span></a></li>'
        out += "</ol></section>"
    out += render("""
<section class="card">
<h2>🏪 公寓附近</h2>
<ul>
<li><a href="spots/nearby.html">公寓附近的便利店、超市、餐厅</a>（500 米内；🐔 标出有非红肉、非海鲜选择的餐厅）</li>
</ul>
</section>
<section class="card">
<h2>🎫 门票</h2>
<ul>
<li>✅ <a href="spots/disney.html">[[disney]] 12/7 门票</a>（已购买）</li>
<li><a href="spots/skytree.html">[[skytree]][[tembo]] 12/3 时段票</a>（12/2 晚上买）</li>
<li>✅ <a href="spots/sanriocafe.html">SANRIO CAFE 原宿店 12/9 11:00 午饭</a>（已订位）</li>
</ul>
<p>前一晚 21:00 前买好，买之前看清取消规定。</p>
</section>
<section class="card">
<h2>⚠️ 出发前再确认</h2>
<ul>
<li>[[disney]] 12/7 的开园时间</li>
<li>回程航班起飞时间（以机票为准）</li>
</ul>
</section>
<section class="card">
<h2>🩺 健康与体力</h2>
<ul>
<li><b>痛风：</b>每天喝约 2 升水；少喝啤酒和清酒；避开动物内脏、鮟鱇鱼肝、白子、海胆、鱼子、沙丁鱼、鱼干熬的高汤；吃拉面别喝汤。药物多带几天的量。</li>
<li><b>膝盖：</b>带上护膝和登山杖；车站多走电梯；走路超过 15 分钟就打车（GO / Uber 应用）；每天安排一次坐下休息。</li>
<li><b>孩子：</b>日本铁路规定 6 岁但还没上小学的孩子可以免费乘车（每名成人可带 2 名）；巴士 6 岁以上买儿童票。</li>
<li><b>天气：</b>12 月[[tokyo]]约 5–13°C，早晚冷，河边和海边风大。</li>
<li><b>交通卡：</b>日本各地的交通卡（如 Suica、PASMO、ICOCA）在东京的地铁、JR、巴士和便利店都通用，可以在车站售票机用现金充值。没有的话，在车站售票机买一张就行。孩子还没上小学的话，坐电车免费，不需要卡。</li>
</ul>
</section>
</main>
""")
    out += foot("")
    return out


def write_pwa(order):
    import hashlib
    import json
    manifest = {
        "name": "东京亲子行程 2026",
        "short_name": "东京行程",
        "description": "2026/12/2–12/10 东京亲子行程",
        "lang": "zh-CN",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "background_color": "#f7f4ef",
        "theme_color": "#c8102e",
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    with open(os.path.join(ROOT, "manifest.webmanifest"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    files = ["./", "index.html", "packing.html", "spots/nearby.html", "style.css", "js/main.js", "favicon.svg", "manifest.webmanifest",
             "img/t1-pickup-guide.jpg", "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/apple-touch-icon.png"]
    files += sorted({f"spots/{k}.html" for _, _, _, k in order})
    h = hashlib.sha1()
    for fn in files:
        fp = os.path.join(ROOT, fn)
        if os.path.isfile(fp):
            with open(fp, "rb") as fh:
                h.update(fh.read())
    version = h.hexdigest()[:10]
    sw = f"""// 自动生成：tools/build.py
const CACHE = "tokyo-{version}";
const FILES = {json.dumps(files, ensure_ascii=False)};
self.addEventListener("install", (e) => {{
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting()));
}});
self.addEventListener("activate", (e) => {{
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
}});
self.addEventListener("fetch", (e) => {{
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  // 先上网取最新；没信号时用缓存
  e.respondWith(
    fetch(req).then((res) => {{
      const copy = res.clone();
      caches.open(CACHE).then((c) => c.put(req, copy));
      return res;
    }}).catch(() => caches.match(req, {{ ignoreSearch: true }}).then((r) => r || caches.match("index.html")))
  );
}});
"""
    with open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8") as f:
        f.write(sw)


def main():
    order = spot_order()
    os.makedirs(os.path.join(ROOT, "spots"), exist_ok=True)
    for i, (_, _, _, key) in enumerate(order):
        with open(os.path.join(ROOT, "spots", f"{key}.html"), "w", encoding="utf-8") as f:
            f.write(build_spot(key, i, order))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_index(order))
    with open(os.path.join(ROOT, "packing.html"), "w", encoding="utf-8") as f:
        f.write(build_packing())
    with open(os.path.join(ROOT, "spots", "nearby.html"), "w", encoding="utf-8") as f:
        f.write(build_nearby())
    write_pwa(order)
    print(f"built index + {len(order)} spot pages")


if __name__ == "__main__":
    main()
