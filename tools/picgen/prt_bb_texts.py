# pic: (jp, en) for the profile strips, in display order
LIM = dict(x.split(':') for x in "BA0058:0-161 BA0059:0-163 BA0060:0-177 BA0061:0-176 BA0062:1-176 BA0063:0-50 BA0064:0-71 BA0065:0-176 BA0066:0-131 BA0067:0-175 BA0068:1-175 BA0069:0-83 BA0070:0-55 BA0071:0-174 BA0072:1-162 BA0073:0-169 BA0074:0-171 BA0075:0-176 BA0076:0-123 BA0077:0-78 BA0078:1-168 BA0079:0-141 BA0080:0-131 BA0081:0-155 BA0082:0-147 BA0083:1-175 BA0084:0-171 BA0085:0-165 BA0086:0-163 BA0087:1-99 BA0088:1-152 BA0089:0-173 BA0090:0-165 BA0091:0-164 BA0092:0-163 BA0093:0-83 BA0094:0-55 BA0095:1-175 BA0096:0-176 BA0097:0-167 BA0098:0-155 BA0099:1-175 BA0100:0-167 BA0101:0-34 BA106:0-103 BA107:0-175 BA108:1-169 BA109:1-41 BA113:0-171 BA114:0-77 BA115:0-155 BA116:0-44 BA120:0-169 BA121:0-176 BA122:0-178 BA123:0-168 BA124:0-169 BA125:0-74 BA150:0-170 BA151:0-120 BA152:0-131 BA153:34-98".split())
STRIPS = [
 # Dr. Nambu
 ("BA0058", "国際科学技術開発機構（ISO）の日本支部長。", "Head of the Japan branch of the ISO"),
 ("BA0059", "オックスフォード、ケンブリッジ大学を卒業。", "(Intl. Science Org.). Oxford and"),
 ("BA0060", "東大名誉教授も務める。宇宙航空力学の最高権威", "Cambridge grad, Tokyo U. prof. emeritus."),
 ("BA0061", "者で名高いだけでなく、物理、化学、天文、医学", "A top aerospace expert versed in physics,"),
 ("BA0062", "とあらゆる方面に精通、政治力や、軍事的指揮権", "chemistry, astronomy, medicine. Political"),
 ("BA0063", "も持っている。", "& army clout."),
 ("BA0064", "本名、南部考三郎。", "Kozaburo Nambu."),
 # Ken
 ("BA0065", "父の残してくれた飛行場で、テストパイロットや", "Lives at the airfield his father left him,"),
 ("BA0066", "郵便物配達などをして生活している。", "as a test pilot and mail courier."),
 ("BA0067", "身長180cm、体重60kg、科学忍者隊のリーダー", "180 cm, 60 kg. The 18-year-old leader of"),
 ("BA0068", "を務める18歳の少年。エアーライセンスとA級", "the Science Ninja Team. Has pilot and"),
 ("BA0069", "カーライセンスを所有。", "A-class car licences."),
 ("BA0070", "本名、鷲尾健。", "Ken Washio."),
 # Joe
 ("BA0071", "トレーラーハウスに住み、プライベートレーサー", "Lives in a trailer home and races as a"),
 ("BA0072", "を職業にしている。身長185cm、体重60kg、", "privateer. 185 cm, 60 kg. A crack shot"),
 ("BA0073", "射撃やナイフ投げの名手であり、羽根手裏剣が", "and knife thrower; his weapon is the"),
 ("BA0074", "彼の武器。18歳の少年。イタリアのシシリー島", "feather shuriken. 18 years old, from"),
 ("BA0075", "出身で、両親は彼の幼い頃、眼前でギャラクター", "Sicily, Italy. As a boy he saw his parents"),
 ("BA0076", "の女暗殺者の手によって葬られる。", "killed by a Galactor hitwoman."),
 ("BA0077", "本名、ジョージ浅倉。", "George Asakura."),
 # Jun
 ("BA0078", "ロックやバイクなどに興味を示す快活で明るい", "A lively, cheerful 16-year-old girl who"),
 ("BA0079", "16歳の少女。身長160cm、体重45kg。", "likes rock & bikes. 160 cm, 45 kg."),
 ("BA0080", "健に対して、ほのかな思いを寄せる。", "Has a crush on Ken. Raised by"),
 ("BA0081", "祖母に育てられたので、両親の記憶はない。", "her grandma; can't recall her parents."),
 ("BA0082", "手先が器用で爆発物の処理を得意とする。", "Deft hands; a bomb-defusing ace."),
 # Jinpei
 ("BA0083", "ジュンに拾われ、弟として育てられる。身長120", "Taken in by Jun and raised as her brother."),
 ("BA0084", "cm、体重30kg、見栄坊ではったり屋であるが、", "120 cm, 30 kg. A show-off and a bluffer,"),
 ("BA0085", "愛敬があり、隊員からも可愛がられる10歳の", "but charming; a 10-year-old the team"),
 ("BA0086", "少年。ジュンを本当の姉のように慕っている。", "adores. Loves Jun like a real big sister."),
 ("BA0087", "自称伊賀忍者の末裔である。", "Claims Iga ninja descent."),
 # Ryu
 ("BA0088", "ヨットハーバーの管理人をしている。身長", "Runs a yacht harbour. 170 cm, 80 kg."),
 ("BA0089", "170cm、体重80kg、世界ヘビー級重量あげ優勝", "A 17-year-old strongman, ex-world heavy-"),
 ("BA0090", "の経歴を持つ力自慢の17歳の少年。生まれは", "weight lifting champ. From a Tohoku"),
 ("BA0091", "東北の漁村。科学忍者隊で唯一両親が健在で、", "fishing village; the only one with living"),
 ("BA0092", "弟もいる。情にもろく直情的で泣き上戸だが、", "parents; has a brother. Soft, rash, teary,"),
 ("BA0093", "芯はしっかりしている。", "but solid at heart."),
 ("BA0094", "本名、中西竜。", "Ryu Nakanishi."),
 # Berg Katse
 ("BA0095", "自らの意思によって体を老若男女に使い分けが可能", "Can be young or old, man or woman at will;"),
 ("BA0096", "で、不可思議な魅力に包まれた人物である。総裁X", "a figure of strange charm. By Leader X's"),
 ("BA0097", "の遺伝子操作により双生児として誕生する予定の", "gene splicing, boy and girl twins-to-be"),
 ("BA0098", "男女の子供が、一つの肉体に宿ってしまった。", "ended up in a single body."),
 ("BA0099", "フルートの名手で、逃げることにかけては天才的な", "A master flautist and a genius at fleeing"),
 ("BA0100", "早業を発揮。普段は男としてギャラクターの首領", "fast. Usually commands Galactor as"),
 ("BA0101", "を務める。", "a man."),
 # Galactor soldier
 ("BA106", "悪の組織ギャラクターの兵士。", "Soldiers of evil Galactor."),
 ("BA107", "任務よりも命が大切なので統率力はイマイチ弱い。", "Life before mission, so discipline is lax."),
 ("BA108", "コスチュームから察するに長髪を義務づけていた", "Judging by the uniform, long hair seems"),
 ("BA109", "と思われる。", "required."),
 # Science Ninja Team
 ("BA113", "悪の組織ギャラクターの野望を打ち砕くために", "A secret team formed to crush the evil"),
 ("BA114", "結成された影の組織。", "Galactor's plans."),
 ("BA115", "南部博士指令のもと、世界中を縦横無尽に", "Led by Dr. Nambu, they roam the"),
 ("BA116", "駆けめぐる。", "globe."),
 # Leader X
 ("BA120", "地球から200万光年の彼方、アンドロメダ星雲に", "A mysterious being from planet Selecto,"),
 ("BA121", "あるセレクト星から地球侵略を目論んで来訪した", "2 million light years away in Andromeda,"),
 ("BA122", "謎の存在。おそらく宇宙人と思われるが、その正体", "come to conquer Earth. Likely an alien, but"),
 ("BA123", "は一切が謎に包まれ、ギャラクターの首領である", "its nature is all mystery. Even Galactor"),
 ("BA124", "ベルクカッツェでさえ、最期まで本当の姿を目に", "chief Berg Katse never saw its true form"),
 ("BA125", "することはなかった。", "to the end."),
 # trivia
 ("BA150", "ギャラクターの名前は、「ギャラ」に由来するとも", "Galactor's name may come from \"gala\""),
 ("BA151", "言われているが、その真相は不明。", "(galaxy), but no one knows."),
 ("BA152", "必殺技：科学忍法 竜巻ファイター", "Specials: Tornado Fighter"),
 ("BA153", "科学忍法 火の鳥", "Firebird"),
]
