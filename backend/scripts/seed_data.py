# -*- coding: utf-8 -*-
"""灌入示例数据：常见猫狗品种 + 宠物店（真实图片 + 人工录入示例）。

用法：
    python -m scripts.seed_data

说明：
  - 物种/宠物图片来自 Dog CEO（狗）与 TheCatAPI（猫）的公开图片，品种对应。
  - 宠物店坐标以【上海】为例，可按目标城市修改经纬度。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import PetStore, Species, SpeciesImage, StorePet

# ---- 品种真实图片（中文全名 -> URL） ----
IMG = {
    "英国短毛猫": "https://cdn2.thecatapi.com/images/as2.jpg",
    "美国短毛猫": "https://cdn2.thecatapi.com/images/a2r.jpg",
    "布偶猫": "https://cdn2.thecatapi.com/images/da0.jpg",
    "缅因猫": "https://cdn2.thecatapi.com/images/80kGxlgR1.jpg",
    "暹罗猫": "https://cdn2.thecatapi.com/images/b3q.jpg",
    "波斯猫": "https://cdn2.thecatapi.com/images/MTc5MTk1Mw.jpg",
    "苏格兰折耳猫": "https://cdn2.thecatapi.com/images/b7u.jpg",
    "异国短毛猫": "https://cdn2.thecatapi.com/images/b77.jpg",
    "狸花猫": "https://cdn2.thecatapi.com/images/q7izjTTa4.jpg",
    "橘猫": "https://cdn2.thecatapi.com/images/9ot.jpg",
    "俄罗斯蓝猫": "https://cdn2.thecatapi.com/images/MTkyMTgxMA.jpg",
    "斯芬克斯猫": "https://cdn2.thecatapi.com/images/dsv.jpg",
    "金毛寻回犬": "https://images.dog.ceo/breeds/retriever-golden/n02099601_5679.jpg",
    "拉布拉多寻回犬": "https://images.dog.ceo/breeds/labrador/n02099712_7179.jpg",
    "威尔士柯基犬": "https://images.dog.ceo/breeds/corgi-cardigan/n02113186_4536.jpg",
    "贵宾犬": "https://images.dog.ceo/breeds/poodle-standard/n02113799_5973.jpg",
    "边境牧羊犬": "https://images.dog.ceo/breeds/collie-border/n02106166_2419.jpg",
    "西伯利亚雪橇犬": "https://images.dog.ceo/breeds/husky/n02110185_5716.jpg",
    "萨摩耶犬": "https://images.dog.ceo/breeds/samoyed/n02111889_2410.jpg",
    "柴犬": "https://images.dog.ceo/breeds/shiba/kurosuke01.jpg",
    "博美犬": "https://images.dog.ceo/breeds/pomeranian/n02112018_5367.jpg",
    "吉娃娃": "https://images.dog.ceo/breeds/chihuahua/n02085620_13151.jpg",
    "比熊犬": "https://images.dog.ceo/breeds/frise-bichon/7.jpg",
    "法国斗牛犬": "https://images.dog.ceo/breeds/bulldog-french/n02108915_1871.jpg",
    "德国牧羊犬": "https://images.dog.ceo/breeds/german-shepherd/n02106662_16817.jpg",
}


# ---- 常见猫狗品种（category: 1=猫 2=狗） ----
SPECIES = [
    # ===== 猫 =====
    dict(species_name="英国短毛猫", category=1, alias="英短,蓝猫,蓝白",
         appearance_desc="体态圆润敦实，被毛短而浓密，呈绒毛质感；常见蓝灰色、蓝白、银渐层等毛色，大圆脸、大而圆的眼睛，四肢粗短。",
         characteristics="性格温顺沉稳、安静不闹，适应力强，亲人但不过分黏人，对儿童友好，是典型的陪伴型猫咪。",
         habits="喜欢安静环境，不爱剧烈运动，易发胖；作息规律，喜欢晒太阳和固定位置休息。",
         suitable_owner="适合上班族、有小孩的家庭、养猫新手；对想养安静陪伴型宠物的独居者也很友好。",
         care_tips="注意控制饮食防肥胖，定期梳毛；英短易有心肌病风险，建议定期体检。",
         image_url=IMG["英国短毛猫"]),
    dict(species_name="美国短毛猫", category=1, alias="美短,虎斑猫",
         appearance_desc="体格结实健壮，被毛短而硬挺，经典银虎斑纹，绿色或金色大眼，脸部圆润，肌肉发达。",
         characteristics="活泼好动、聪明机敏，亲人温顺，善与人和其它宠物相处，捕猎本能强。",
         habits="精力较充沛，喜欢玩耍和攀爬，适应力强，容易训练。",
         suitable_owner="适合喜欢互动、愿意陪玩的主人，也适合多宠家庭和带孩子的家庭。",
         care_tips="需提供玩具和活动空间消耗精力；短毛打理简单，每周梳毛一次即可。",
         image_url=IMG["美国短毛猫"]),
    dict(species_name="布偶猫", category=1, alias="布偶,仙女猫,Ragdoll",
         appearance_desc="体型大而修长，半长毛被毛柔滑，蓝眼为标志，重点色（海豹色、蓝色等）为主，四肢和脸部颜色较深。",
         characteristics="性格温顺黏人、忍耐力极强，被抱时如布偶般放松，对人友善，喜欢跟随主人。",
         habits="安静慵懒，喜欢卧在主人身边，不喜高处，动作优雅。",
         suitable_owner="适合居家时间较多、喜欢黏人伴侣猫的主人；对老人和安静家庭尤其合适。",
         care_tips="长毛需每天梳毛防打结；肠胃相对敏感，注意饮食稳定。",
         image_url=IMG["布偶猫"]),
    dict(species_name="缅因猫", category=1, alias="缅因,温柔巨人",
         appearance_desc="体型巨大，属大型猫；长毛蓬松，颈部有围脖状毛发，耳尖有饰毛，尾大蓬松，多色毛色。",
         characteristics="性格温和友善、聪明忠诚，被称为温柔巨人，对家人亲近，喜欢参与家庭活动。",
         habits="精力较好，喜欢玩耍和攀爬，有些缅因猫喜欢水，叫声轻柔。",
         suitable_owner="适合空间较大、能接受大体型和长毛打理的家庭；对多宠家庭友好。",
         care_tips="长毛需定期梳毛；大体型对髋关节有压力，注意体重控制与关节保健。",
         image_url=IMG["缅因猫"]),
    dict(species_name="暹罗猫", category=1, alias="暹罗,挖煤猫,泰国猫",
         appearance_desc="体型修长苗条，短毛，重点色（海豹色、蓝色等）分布在脸、耳、四肢和尾，蓝眼杏仁形，脸部呈V形。",
         characteristics="聪明活泼、爱交流，叫声响亮，非常黏人，对主人忠诚，学习能力强。",
         habits="精力旺盛，喜欢互动和探索，需要陪伴，讨厌长时间独处。",
         suitable_owner="适合有时间陪伴、喜欢活泼黏人猫的主人；不适合长期不在家者。",
         care_tips="需充分互动和玩具，防分离焦虑；短毛易打理。",
         image_url=IMG["暹罗猫"]),
    dict(species_name="波斯猫", category=1, alias="波斯,扁脸猫",
         appearance_desc="脸圆扁平、鼻子短，长毛丰厚柔顺，圆眼，体型中等，毛色多样，气质优雅。",
         characteristics="性格安静温和、慵懒，不太爱动，喜欢安静陪伴，对陌生环境较谨慎。",
         habits="喜欢安静躺卧，运动量小，需要较多美容护理。",
         suitable_owner="适合喜欢安静优雅猫咪、且能接受每日梳毛护理的主人。",
         care_tips="长毛需每日梳理防打结；扁脸易流泪，需定期清洁眼部。",
         image_url=IMG["波斯猫"]),
    dict(species_name="苏格兰折耳猫", category=1, alias="折耳,苏格兰猫",
         appearance_desc="最显著特征是耳朵向前向下折叠，圆脸圆眼，体型圆润，被毛有短毛和长毛两种。",
         characteristics="性格温和安静、亲人，喜欢陪伴主人，脾气好，能与其他宠物相处。",
         habits="安静，喜欢坐在主人身边，运动量适中。",
         suitable_owner="适合居家陪伴型主人；需注意其基因相关的骨骼健康问题，建议从正规繁育渠道获取。",
         care_tips="折耳基因可能带来软骨发育异常，需定期关注关节健康，避免过度繁育。",
         image_url=IMG["苏格兰折耳猫"]),
    dict(species_name="异国短毛猫", category=1, alias="加菲猫,异短",
         appearance_desc="脸圆扁平如波斯猫，但被毛短而密，圆眼，体型敦实，表情憨厚可爱。",
         characteristics="性格温顺安静、亲人，比波斯猫稍活泼，喜欢陪伴但不吵闹。",
         habits="喜欢安静环境，运动量小，易亲近人。",
         suitable_owner="适合喜欢扁脸可爱长相、又想省去长毛护理麻烦的主人。",
         care_tips="扁脸易流泪需定期擦眼；短毛打理简单。",
         image_url=IMG["异国短毛猫"]),
    dict(species_name="狸花猫", category=1, alias="中华田园猫,狸花",
         appearance_desc="中国本土猫，被毛短而密，典型棕色或灰色虎斑纹，体型矫健，动作敏捷。",
         characteristics="独立机警、聪明勇敢，捕鼠能力强，对家人忠诚，性格鲜明。",
         habits="精力充沛，喜欢攀爬和探索，适应力强，身体健壮。",
         suitable_owner="适合喜欢独立、少打理宠物的主人，也适合农村或院落环境。",
         care_tips="体质好少生病；需提供爬架等活动空间，定期驱虫。",
         image_url=IMG["狸花猫"]),
    dict(species_name="橘猫", category=1, alias="中华田园猫,大橘,橘座",
         appearance_desc="以橘色/姜黄色被毛著称，多为虎斑纹，体型易偏胖，圆润可爱，公猫居多。",
         characteristics="性格随和亲人、贪吃懒散，性格开朗，号称十橘九胖。",
         habits="爱吃爱睡，运动量偏少，容易发胖。",
         suitable_owner="适合喜欢憨厚亲人、能接受猫咪偏胖的主人。",
         care_tips="严格控制饮食和食量，防止肥胖及相关疾病。",
         image_url=IMG["橘猫"]),
    dict(species_name="俄罗斯蓝猫", category=1, alias="俄蓝,蓝猫",
         appearance_desc="被毛短而浓密，蓝灰色带银色光泽，翠绿色杏仁眼，体型修长优雅，双耳大而直立。",
         characteristics="性格安静内敛、对主人忠诚温柔，较怕生，与熟人亲近后很黏人。",
         habits="喜欢安静规律的生活，爱干净，运动量适中。",
         suitable_owner="适合安静、规律生活的家庭，适合喜欢优雅猫种的主人。",
         care_tips="短毛易打理，对陌生环境敏感，注意提供稳定环境。",
         image_url=IMG["俄罗斯蓝猫"]),
    dict(species_name="斯芬克斯猫", category=1, alias="无毛猫,斯芬克斯",
         appearance_desc="几乎无毛，皮肤有褶皱，大耳大眼，体型中等，肌肉线条明显，体温较高。",
         characteristics="性格活泼黏人、聪明好奇，非常亲人，喜欢与人互动，性格像狗。",
         habits="怕冷怕晒，需要保暖，精力较好，喜欢钻被窝取暖。",
         suitable_owner="适合能接受特殊长相、且愿意悉心护理的主人；对猫毛过敏者可考虑。",
         care_tips="需定期洗澡去油、保暖防晒；皮肤易出油，需勤护理。",
         image_url=IMG["斯芬克斯猫"]),

    # ===== 狗 =====
    dict(species_name="金毛寻回犬", category=2, alias="金毛,黄金猎犬",
         appearance_desc="中型偏大型犬，被毛金黄色、长而呈波浪状，耳朵下垂，表情友善，体格匀称。",
         characteristics="性格温顺友善、忠诚可靠，对人极友好，耐心好，是公认的暖心陪伴犬。",
         habits="精力较充沛，喜欢运动、游泳和捡球，需要每日遛狗。",
         suitable_owner="适合有活动空间和时间遛狗的家庭，尤其适合有小孩的家庭。",
         care_tips="长毛需勤梳理，易掉毛；注意髋关节健康，控制体重。",
         image_url=IMG["金毛寻回犬"]),
    dict(species_name="拉布拉多寻回犬", category=2, alias="拉布拉多,拉多",
         appearance_desc="中型犬，被毛短而浓密，有黑、黄、巧克力三色，头宽、尾粗如水獭尾。",
         characteristics="性格友善活泼、聪明易训，服从性好，对人和善，精力旺盛。",
         habits="非常贪吃，精力充沛，喜欢游泳和衔取，需要大量运动。",
         suitable_owner="适合喜欢户外、有时间训练和运动的家庭，是优秀的伴侣犬和工作犬。",
         care_tips="易肥胖需控制饮食；掉毛较多，需定期梳理和运动消耗精力。",
         image_url=IMG["拉布拉多寻回犬"]),
    dict(species_name="威尔士柯基犬", category=2, alias="柯基,彭布罗克柯基",
         appearance_desc="小型犬，腿短身长，屁股圆润，大立耳，被毛短，常见红白色、三色。",
         characteristics="性格活泼开朗、聪明机灵，警惕性高，爱叫爱闹，亲人。",
         habits="精力好，喜欢奔跑和玩耍，需适量运动。",
         suitable_owner="适合喜欢活泼小型犬、能每天遛狗的家庭，对公寓生活也较适应。",
         care_tips="短腿易有脊椎问题，避免频繁上下楼梯和跳跃；注意控制体重。",
         image_url=IMG["威尔士柯基犬"]),
    dict(species_name="贵宾犬", category=2, alias="泰迪,贵宾,玩具贵宾",
         appearance_desc="卷毛浓密，有标准、迷你、玩具多种体型，毛色多样，常修剪成各种造型。",
         characteristics="性格聪明活泼、粘人，学习能力极强，活泼亲人，是智商很高的犬种。",
         habits="精力较好，喜欢互动和散步，不掉毛。",
         suitable_owner="适合喜欢小型伴侣犬、且能接受定期美容的主人，对公寓很友好。",
         care_tips="卷毛需定期美容修剪；几乎不掉毛但需护理，注意泪痕。",
         image_url=IMG["贵宾犬"]),
    dict(species_name="边境牧羊犬", category=2, alias="边牧,边境",
         appearance_desc="中型犬，被毛中等长度，常见黑白、红白等配色，眼神专注聪慧，动作敏捷。",
         characteristics="智商极高，活泼机敏、服从性好，精力极其旺盛，工作欲强。",
         habits="需要大量运动和精神刺激，喜欢奔跑、放牧和益智游戏。",
         suitable_owner="适合有经验、时间充裕、能提供大量运动的主人；不适合懒人。",
         care_tips="需充足运动和脑力活动防拆家；定期梳毛，注意关节健康。",
         image_url=IMG["边境牧羊犬"]),
    dict(species_name="西伯利亚雪橇犬", category=2, alias="哈士奇,二哈",
         appearance_desc="中型犬，被毛厚实双层，常见黑白、灰白配色，蓝眼或异色眼，表情呆萌。",
         characteristics="性格活泼好动、友好调皮，独立性强，爱拆家，叫声似狼嚎。",
         habits="精力极其旺盛，耐力好，喜欢奔跑，需要大量运动。",
         suitable_owner="适合有院子或大空间、能承受高活动量和高调皮的年轻主人。",
         care_tips="掉毛严重，换季需勤梳；需高强度运动，否则拆家。",
         image_url=IMG["西伯利亚雪橇犬"]),
    dict(species_name="萨摩耶犬", category=2, alias="萨摩耶,微笑天使",
         appearance_desc="中型犬，被毛纯白、厚密蓬松，嘴角上扬呈标志性微笑，气质优雅。",
         characteristics="性格温和友善、活泼亲人，对人和动物都很友好，喜欢引人注意。",
         habits="精力较好，喜欢活动，叫声较多，需要陪伴。",
         suitable_owner="适合喜欢大型白色犬、有时间梳毛和遛狗的家庭。",
         care_tips="白色长毛极易脏，需频繁梳毛和清洁；注意防暑。",
         image_url=IMG["萨摩耶犬"]),
    dict(species_name="柴犬", category=2, alias="柴犬,日本柴",
         appearance_desc="中小型犬，立耳卷尾，被毛短而硬，常见赤色、黑色、胡麻色，表情机警可爱。",
         characteristics="性格独立固执、忠诚机警，爱干净，对主人忠诚但有时倔强。",
         habits="精力适中，喜欢散步，领地意识较强。",
         suitable_owner="适合喜欢中型犬、能接受其独立性格的主人，适合公寓。",
         care_tips="掉毛较严重；需从小做好社会化训练，注意牵引防爆冲。",
         image_url=IMG["柴犬"]),
    dict(species_name="博美犬", category=2, alias="博美,波美拉尼亚犬",
         appearance_desc="小型玩具犬，被毛蓬松丰厚，尾巴翻卷到背上，圆脸大眼，毛色多样。",
         characteristics="性格活泼机灵、亲人粘人，警惕性高，爱叫，忠诚。",
         habits="精力较好，喜欢玩耍，适合室内。",
         suitable_owner="适合喜欢小型伴侣犬、能接受其爱叫性格的主人，适合公寓。",
         care_tips="蓬松长毛需定期梳理；注意关节和髌骨健康。",
         image_url=IMG["博美犬"]),
    dict(species_name="吉娃娃", category=2, alias="吉娃娃,芝娃娃",
         appearance_desc="世界上最小的犬种之一，头部呈苹果形，大眼大耳，被毛有短毛和长毛两种。",
         characteristics="性格机警大胆、忠诚粘人，对主人极忠诚，有时对外人警惕。",
         habits="运动量小，适合室内，怕冷。",
         suitable_owner="适合空间有限、喜欢超小型犬的主人，适合独居者和公寓。",
         care_tips="体型小易受伤，注意防寒保暖和避免摔伤。",
         image_url=IMG["吉娃娃"]),
    dict(species_name="比熊犬", category=2, alias="比熊,卷毛比熊",
         appearance_desc="小型犬，全身白色卷毛蓬松，圆头圆眼，形似棉花糖，表情可爱。",
         characteristics="性格活泼开朗、温顺亲人，对人和动物友善，适应力强。",
         habits="精力适中，喜欢互动，几乎不掉毛。",
         suitable_owner="适合喜欢白色小型伴侣犬、能接受定期美容的主人，适合公寓。",
         care_tips="白色卷毛易脏需勤美容，注意泪痕清洁。",
         image_url=IMG["比熊犬"]),
    dict(species_name="法国斗牛犬", category=2, alias="法斗,法斗犬",
         appearance_desc="小型犬，肌肉结实，蝙蝠耳，短鼻扁平脸，被毛短，常见奶油色、虎斑色。",
         characteristics="性格温顺友善、安静亲人，不太爱叫，喜欢陪伴主人，偶尔固执。",
         habits="运动量小，怕热，喜欢躺着，适合室内生活。",
         suitable_owner="适合公寓、喜欢安静陪伴犬的主人，适合上班族。",
         care_tips="短鼻怕热，夏季注意防暑；易有皮肤和呼吸道问题，注意清洁。",
         image_url=IMG["法国斗牛犬"]),
    dict(species_name="德国牧羊犬", category=2, alias="德牧,黑背,狼狗",
         appearance_desc="大型犬，体格强壮，被毛黑褐相间，耳朵直立，姿态威严，气质稳重。",
         characteristics="性格忠诚勇敢、聪明服从，护卫性强，对家人忠诚。",
         habits="精力旺盛，需要大量运动和训练，适合工作。",
         suitable_owner="适合有经验、有空间和时间训练的主人，是优秀的护卫犬和工作犬。",
         care_tips="需从小严格训练和社会化；注意髋关节健康，定期体检。",
         image_url=IMG["德国牧羊犬"]),
]

# ---- 宠物店示例（人工录入，坐标以上海为例） ----
STORES = [
    dict(name="萌宠之家宠物生活馆", address="上海市浦东新区世纪大道100号",
         longitude=121.5063, latitude=31.2451, phone="021-68888888",
         rating=4.8, business_hours="10:00-21:00", cover_url=IMG["金毛寻回犬"],
         intro="经营猫狗多年，注重宠物健康与售后，店内宠物均有疫苗记录。"),
    dict(name="汪星人宠物店", address="上海市黄浦区南京东路200号",
         longitude=121.4800, latitude=31.2380, phone="021-63222222",
         rating=4.6, business_hours="09:30-22:00", cover_url=IMG["威尔士柯基犬"],
         intro="专注犬类繁育与销售，提供犬粮、玩具及洗护服务。"),
    dict(name="喵星球猫咪咖啡馆·宠物店", address="上海市徐汇区衡山路88号",
         longitude=121.4500, latitude=31.2100, phone="021-64333333",
         rating=4.9, business_hours="11:00-23:00", cover_url=IMG["布偶猫"],
         intro="猫咪主题店，兼顾品种猫销售与撸猫体验，猫咪均健康有保障。"),
    dict(name="爱宠乐园", address="上海市静安区愚园路50号",
         longitude=121.4400, latitude=31.2250, phone="021-62144444",
         rating=4.5, business_hours="10:00-20:30", cover_url=IMG["柴犬"],
         intro="综合宠物店，猫狗均有，提供终身健康咨询与寄养服务。"),
    dict(name="猫狗一家亲宠物店", address="上海市长宁区虹桥路100号",
         longitude=121.4246, latitude=31.2204, phone="021-62011111",
         rating=4.7, business_hours="10:00-21:30", cover_url=IMG["德国牧羊犬"],
         intro="猫狗双修的老店，品种齐全，支持同城上门看宠，售后有保障。"),
    dict(name="暖窝宠物生活馆", address="上海市普陀区中山北路200号",
         longitude=121.3970, latitude=31.2496, phone="021-62732222",
         rating=4.8, business_hours="09:00-20:00", cover_url=IMG["比熊犬"],
         intro="主打中小型犬与陪伴猫，环境温馨，提供美容洗护与寄养。"),
    dict(name="汪喵星球宠物超市", address="上海市杨浦区五角场300号",
         longitude=121.5260, latitude=31.2595, phone="021-65553333",
         rating=4.4, business_hours="09:30-22:00", cover_url=IMG["拉布拉多寻回犬"],
         intro="宠物用品超市兼售活体，犬猫粮、玩具、用品一站购齐。"),
    dict(name="萌宠乐园", address="上海市闵行区莘庄400号",
         longitude=121.3817, latitude=31.1123, phone="021-64924444",
         rating=4.6, business_hours="10:00-21:00", cover_url=IMG["西伯利亚雪橇犬"],
         intro="大型萌宠乐园，室内外活动区，专业繁育团队，健康可溯源。"),
]

# ---- 店铺宠物示例（(store_idx, pet)，species_name 用全名以关联物种） ----
STORE_PETS = [
    (0, dict(species_name="英国短毛猫", pet_name="小蓝", age="3个月", gender=1,
             price=3200, image_urls=[IMG["英国短毛猫"]],
             owner_comment="性格超好，圆脸蓝猫，疫苗齐全，亲人不怕生，适合新手家庭。")),
    (0, dict(species_name="金毛寻回犬", pet_name="大黄", age="4个月", gender=2,
             price=4500, image_urls=[IMG["金毛寻回犬"]],
             owner_comment="血统纯正，活泼健康，已驱虫，是陪伴孩子的理想犬。")),
    (1, dict(species_name="威尔士柯基犬", pet_name="短腿", age="2个月", gender=1,
             price=3800, image_urls=[IMG["威尔士柯基犬"]],
             owner_comment="屁股超圆，性格活泼亲人，骨架好，同城可看狗。")),
    (1, dict(species_name="贵宾犬", pet_name="奶茶", age="5个月", gender=2,
             price=2600, image_urls=[IMG["贵宾犬"]],
             owner_comment="小体香槟色泰迪，黏人乖巧，会定点，不掉毛。")),
    (2, dict(species_name="布偶猫", pet_name="仙女", age="3个月", gender=2,
             price=6000, image_urls=[IMG["布偶猫"]],
             owner_comment="海豹双色布偶，蓝眼貌美，性格温顺，适合当陪伴猫。")),
    (2, dict(species_name="暹罗猫", pet_name="小煤球", age="4个月", gender=1,
             price=2800, image_urls=[IMG["暹罗猫"]],
             owner_comment="活泼话痨小暹罗，聪明黏人，互动性极强。")),
    (3, dict(species_name="柴犬", pet_name="阿柴", age="3个月", gender=1,
             price=4200, image_urls=[IMG["柴犬"]],
             owner_comment="赤色柴犬，笑容治愈，已做基础训练，亲人。")),
    (3, dict(species_name="美国短毛猫", pet_name="虎子", age="2个月", gender=1,
             price=3000, image_urls=[IMG["美国短毛猫"]],
             owner_comment="银虎斑美短，健康活泼，适应力强，好养活。")),
    (4, dict(species_name="德国牧羊犬", pet_name="阿德", age="5个月", gender=1,
             price=5200, image_urls=[IMG["德国牧羊犬"]],
             owner_comment="纯种德牧幼犬，骨架大、性格稳，适合看家护院。")),
    (4, dict(species_name="橘猫", pet_name="大橘", age="6个月", gender=1,
             price=1500, image_urls=[IMG["橘猫"]],
             owner_comment="正宗大橘，贪吃亲人，性格开朗，领回家就是团宠。")),
    (5, dict(species_name="波斯猫", pet_name="白雪", age="4个月", gender=2,
             price=5500, image_urls=[IMG["波斯猫"]],
             owner_comment="长毛波斯，气质优雅，安静亲人，适合喜欢安静的家庭。")),
    (5, dict(species_name="比熊犬", pet_name="棉花糖", age="3个月", gender=2,
             price=3400, image_urls=[IMG["比熊犬"]],
             owner_comment="白色卷毛小比熊，活泼亲人，几乎不掉毛，很适合公寓。")),
    (6, dict(species_name="拉布拉多寻回犬", pet_name="拉奇", age="4个月", gender=1,
             price=4200, image_urls=[IMG["拉布拉多寻回犬"]],
             owner_comment="巧克力色拉布拉多，聪明好训，性格温和，适合家庭。")),
    (6, dict(species_name="美国短毛猫", pet_name="银仔", age="3个月", gender=1,
             price=3100, image_urls=[IMG["美国短毛猫"]],
             owner_comment="银虎斑美短，健康活泼，适应力强，适合新手。")),
    (7, dict(species_name="西伯利亚雪橇犬", pet_name="二哈", age="4个月", gender=1,
             price=3600, image_urls=[IMG["西伯利亚雪橇犬"]],
             owner_comment="蓝眼哈士奇，活泼好动，性格呆萌，需要大空间。")),
    (7, dict(species_name="缅因猫", pet_name="大猫", age="5个月", gender=1,
             price=6800, image_urls=[IMG["缅因猫"]],
             owner_comment="温柔巨人大缅因，体型超大，性格温和，气场十足。")),
]


def seed(db: Session) -> None:
    # 物种（幂等：同名已存在则复用其 id，不重复插入）
    name_to_id = {}
    for s in SPECIES:
        existing = (
            db.query(Species)
            .filter(Species.species_name == s["species_name"])
            .first()
        )
        if existing:
            name_to_id[s["species_name"]] = existing.id
            continue
        obj = Species(**s)
        db.add(obj)
        db.flush()
        name_to_id[s["species_name"]] = obj.id
        # 给每个物种建一条封面图记录
        db.add(SpeciesImage(species_id=obj.id, image_url=s["image_url"],
                            image_desc=s["species_name"], is_cover=1, sort_order=0))

    # 宠物店（幂等：按店名去重）
    store_ids = []
    for st in STORES:
        existing = db.query(PetStore).filter(PetStore.name == st["name"]).first()
        if existing:
            store_ids.append(existing.id)
            continue
        obj = PetStore(**st)
        db.add(obj)
        db.flush()
        store_ids.append(obj.id)

    # 店铺宠物（幂等：按 store_id + pet_name 去重）
    for store_idx, p in STORE_PETS:
        store_id = store_ids[store_idx]
        existing = (
            db.query(StorePet)
            .filter(StorePet.store_id == store_id, StorePet.pet_name == p["pet_name"])
            .first()
        )
        if existing:
            continue
        db.add(StorePet(
            store_id=store_id,
            species_id=name_to_id.get(p["species_name"]),
            pet_name=p["pet_name"], age=p["age"], gender=p["gender"],
            price=p["price"], image_urls=p["image_urls"],
            owner_comment=p["owner_comment"], status=1,
        ))

    db.commit()
    print(f"完成：物种 {len(SPECIES)} 个，宠物店 {len(STORES)} 家，"
          f"店铺宠物 {len(STORE_PETS)} 只（已存在则跳过）")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
