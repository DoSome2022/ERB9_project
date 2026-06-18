# report/management/commands/generate_eastern_han_data.py

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
import random
from datetime import datetime, timedelta

from report.models import Report, Category, ProductionType, ProductionMonth
from dynamic_table.models import TableDefinition, FieldDefinition, Record
from custom_dashboard.models import Department, FormDefinition, FormField, FormRecord

fake = Faker('zh_CN')

# ============================================================
# 東漢末年官府部門（對應 Department）
# ============================================================
DEPARTMENTS = [
    # === 三公府 ===
    {"name": "太尉府", "code": "TAIWEI", "desc": "掌四方兵事，為三公之首，東漢末年軍權最重"},
    {"name": "司徒府", "code": "SITU", "desc": "掌民事、教化、考課官吏，位次太尉"},
    {"name": "司空府", "code": "SIKONG", "desc": "掌水土工程、城池修築、度量衡"},
    
    # === 九卿寺 ===
    {"name": "太常寺", "code": "TAICHANG", "desc": "掌宗廟祭祀、禮儀、文化教育"},
    {"name": "光祿勳", "code": "GUANGLUXUN", "desc": "掌宮殿警衛、侍從宿衛，內朝核心"},
    {"name": "衛尉府", "code": "WEIWEI", "desc": "掌宮門屯兵、皇宮保衛"},
    {"name": "太僕寺", "code": "TAIPU", "desc": "掌天子車馬、全國馬政"},
    {"name": "廷尉府", "code": "TINGWEI", "desc": "掌司法審判、刑獄，為最高司法機關"},
    {"name": "大鴻臚", "code": "DAHONGLU", "desc": "掌諸侯王與四方夷狄朝聘、外交禮儀"},
    {"name": "宗正府", "code": "ZONGZHENG", "desc": "掌皇族宗室事務、皇室譜牒"},
    {"name": "大司農", "code": "DASINONG", "desc": "掌國家財政、鹽鐵專賣、糧食儲備"},
    {"name": "少府", "code": "SHAOFU", "desc": "掌皇室私財、手工業、宮廷供應"},
    
    # === 尚書台（東漢實際權力中樞） ===
    {"name": "尚書台", "code": "SHANGSHU", "desc": "東漢實際政務中樞，皇帝秘書機構，權重於三公"},
    
    # === 御史系統 ===
    {"name": "御史台", "code": "YUSHITAI", "desc": "掌監察百官、彈劾不法、整肅吏治"},
    
    # === 地方州郡 ===
    {"name": "司隸校尉部", "code": "SILI", "desc": "掌京師洛陽及周邊七郡監察與治安"},
    {"name": "州牧府", "code": "ZHOUMU", "desc": "東漢末年地方最高行政長官，掌一州軍政大權"},
]

# ============================================================
# 東漢官職體系（對應職位名稱）
# ============================================================
OFFICIAL_RANKS = {
    "太尉府": [
        "太尉（三公）", "長史（千石）", "掾屬（四百石）",
        "東曹掾（主二千石長吏遷除）", "西曹掾（主公府吏員）",
        "戶曹掾（主戶籍）", "奏曹掾（主奏議）", "辭曹掾（主辭訟）",
        "法曹掾（主郵驛科程）", "尉曹掾（主卒徒轉運）", "兵曹掾（主兵事）",
    ],
    "司徒府": [
        "司徒（三公）", "長史（千石）", "掾屬（四百石）",
        "戶曹掾", "田曹掾（主墾田）", "水曹掾（主水利）",
        "辭曹掾", "奏曹掾", "議曹掾",
    ],
    "司空府": [
        "司空（三公）", "長史（千石）", "掾屬（四百石）",
        "橋梁掾", "城門掾", "水利掾", "度量衡掾",
    ],
    "太常寺": [
        "太常（九卿，中二千石）", "太常丞（比千石）", "太祝令（六百石）",
        "太宰令（六百石）", "博士祭酒（六百石）", "博士（比六百石）",
        "大樂令（六百石）", "高廟令（六百石）",
    ],
    "光祿勳": [
        "光祿勳（九卿，中二千石）", "光祿丞（比千石）",
        "五官中郎將（比二千石）", "左中郎將（比二千石）", "右中郎將（比二千石）",
        "虎賁中郎將（比二千石）", "羽林中郎將（比二千石）",
        "奉車都尉（比二千石）", "駙馬都尉（比二千石）", "騎都尉（比二千石）",
        "諫議大夫（六百石）", "議郎（六百石）",
    ],
    "衛尉府": [
        "衛尉（九卿，中二千石）", "衛尉丞（比千石）",
        "公車司馬令（六百石）", "南宮衛士令（六百石）", "北宮衛士令（六百石）",
        "左都候（六百石）", "右都候（六百石）",
    ],
    "太僕寺": [
        "太僕（九卿，中二千石）", "太僕丞（比千石）",
        "考工令（六百石）", "車府令（六百石）", "未央廄令（六百石）",
    ],
    "廷尉府": [
        "廷尉（九卿，中二千石）", "廷尉丞（比千石）",
        "廷尉正（六百石）", "廷尉監（六百石）", "廷尉平（六百石）",
    ],
    "大鴻臚": [
        "大鴻臚（九卿，中二千石）", "大鴻臚丞（比千石）",
        "大行令（六百石）", "行人（四百石）", "譯官令（六百石）",
    ],
    "宗正府": [
        "宗正（九卿，中二千石）", "宗正丞（比千石）",
        "公主家令（六百石）", "宗室醫長",
    ],
    "大司農": [
        "大司農（九卿，中二千石）", "大司農丞（比千石）",
        "太倉令（六百石）", "平準令（六百石）", "導官令（六百石）",
        "鹽鐵官", "均輸官",
    ],
    "少府": [
        "少府（九卿，中二千石）", "少府丞（比千石）",
        "尚書令（千石）", "尚書僕射（六百石）", "尚書（六百石）",
        "符節令（六百石）", "太醫令（六百石）", "太官令（六百石）",
        "樂府令（六百石）", "中藏府令（六百石）",
    ],
    "尚書台": [
        "尚書令（千石，實權極重）", "尚書僕射（六百石）",
        "尚書左丞（四百石）", "尚書右丞（四百石）",
        "吏部尚書（六百石）", "戶部尚書（六百石）", "禮部尚書（六百石）",
        "兵部尚書（六百石）", "刑部尚書（六百石）", "工部尚書（六百石）",
        "尚書郎（四百石）", "令史（二百石）",
    ],
    "御史台": [
        "御史中丞（千石，實權極大）", "治書侍御史（六百石）",
        "侍御史（六百石）", "殿中侍御史", "監察御史",
    ],
    "司隸校尉部": [
        "司隸校尉（比二千石）", "司隸從事", "都官從事",
        "別駕從事", "簿曹從事", "兵曹從事", "部郡從事",
    ],
    "州牧府": [
        "州牧（二千石，實同諸侯）", "別駕從事", "治中從事",
        "簿曹從事", "兵曹從事", "議曹從事", "郡太守（二千石）",
        "郡丞（六百石）", "縣令（千石至六百石）", "縣長（四百石至三百石）",
    ],
}

# ============================================================
# 公文／奏章類型（對應 Report）
# ============================================================
REPORTS = [
    "奏疏", "制書", "詔書", "章奏", "表文", "議狀",
    "移文", "牒文", "刺書", "露布", "軍報", "獄狀",
]

# 各公文的分類
CATEGORIES_MAP = {
    "奏疏": ["進言奏", "謝恩疏", "請罪疏", "辭官疏"],
    "制書": ["任命制", "封爵制", "赦免制"],
    "詔書": ["即位詔", "改元詔", "徵賢詔", "罪己詔"],
    "章奏": ["慶賀章", "貢物章", "薦賢章"],
    "表文": ["勸進表", "讓爵表", "陳情表"],
    "議狀": ["軍議狀", "朝議狀", "刑議狀"],
    "移文": ["州郡移文", "軍情移文"],
    "牒文": ["戶籍牒", "田契牒", "任官牒"],
    "刺書": ["考績刺", "監察刺"],
    "露布": ["捷報露布", "征討露布"],
    "軍報": ["邊關軍報", "屯田軍報"],
    "獄狀": ["審訊狀", "判決狀", "申訴狀"],
}

# ============================================================
# 東漢月份（沿用漢代農曆月名）
# ============================================================
HAN_MONTHS = [
    "正月", "二月", "三月", "四月", "五月", "六月",
    "七月", "八月", "九月", "十月", "十一月", "臘月",
]

# ============================================================
# 年號對照表（東漢末年 real）
# ============================================================
HAN_ERA_YEARS = [
    "中平元年（184年）", "中平二年（185年）", "中平三年（186年）", "中平四年（187年）", "中平五年（188年）", "中平六年（189年）",
    "初平元年（190年）", "初平二年（191年）", "初平三年（192年）", "初平四年（193年）",
    "興平元年（194年）", "興平二年（195年）",
    "建安元年（196年）", "建安二年（197年）", "建安三年（198年）", "建安四年（199年）",
    "建安五年（200年）", "建安六年（201年）", "建安七年（202年）", "建安八年（203年）",
    "建安九年（204年）", "建安十年（205年）", "建安十一年（206年）", "建安十二年（207年）",
    "建安十三年（208年）", "建安十四年（209年）", "建安十五年（210年）", "建安十六年（211年）",
    "建安十七年（212年）", "建安十八年（213年）", "建安十九年（214年）", "建安二十年（215年）",
    "建安二十一年（216年）", "建安二十二年（217年）", "建安二十三年（218年）", "建安二十四年（219年）",
    "延康元年（220年）",
]

# ============================================================
# 自定義表格（東漢官府人事／檔案用）
# ============================================================
TABLE_DEFINITIONS = [
    {"name": "百官名籍", "desc": "記錄朝廷各部門官員之姓名、字、官職、秩俸、任職年月"},
    {"name": "俸祿冊", "desc": "記錄各級官員俸祿發放數額（粟米、錢幣）"},
    {"name": "考績簿", "desc": "記錄各部門官員年度考核結果（優、良、中、下）"},
    {"name": "刑獄錄", "desc": "記錄廷尉府審理之案件、判決結果"},
    {"name": "戶籍田畝冊", "desc": "記錄各州郡戶口數、田畝數、賦稅徵收"},
]

TABLE_FIELDS = {
    "百官名籍": [
        {"name": "name", "label": "姓名", "type": "char"},
        {"name": "zi", "label": "字", "type": "char"},
        {"name": "hometown", "label": "籍貫（郡縣）", "type": "char"},
        {"name": "department", "label": "所屬官署", "type": "char"},
        {"name": "title", "label": "官職", "type": "char"},
        {"name": "rank_salary", "label": "秩俸（石/年）", "type": "integer"},
        {"name": "appoint_year", "label": "任職年號", "type": "char"},
        {"name": "age", "label": "年齡", "type": "integer"},
    ],
    "俸祿冊": [
        {"name": "department", "label": "官署名", "type": "char"},
        {"name": "official_name", "label": "官員姓名", "type": "char"},
        {"name": "title", "label": "官職", "type": "char"},
        {"name": "rank", "label": "秩級", "type": "char"},
        {"name": "grain", "label": "粟米俸祿（石）", "type": "integer"},
        {"name": "cash", "label": "錢幣俸祿（貫）", "type": "integer"},
        {"name": "year", "label": "年度", "type": "char"},
    ],
    "考績簿": [
        {"name": "official_name", "label": "官員姓名", "type": "char"},
        {"name": "department", "label": "所屬官署", "type": "char"},
        {"name": "title", "label": "官職", "type": "char"},
        {"name": "grade", "label": "考核等第", "type": "char"},
        {"name": "comment", "label": "考語", "type": "text"},
        {"name": "year", "label": "考核年度", "type": "char"},
    ],
    "刑獄錄": [
        {"name": "case_number", "label": "案號", "type": "char"},
        {"name": "defendant", "label": "被告姓名", "type": "char"},
        {"name": "crime", "label": "罪名", "type": "char"},
        {"name": "prosecutor", "label": "主審官", "type": "char"},
        {"name": "verdict", "label": "判決結果", "type": "char"},
        {"name": "year", "label": "審判年號", "type": "char"},
    ],
    "戶籍田畝冊": [
        {"name": "province", "label": "州名", "type": "char"},
        {"name": "county", "label": "郡名", "type": "char"},
        {"name": "households", "label": "戶數", "type": "integer"},
        {"name": "population", "label": "口數", "type": "integer"},
        {"name": "farmland", "label": "田畝數（頃）", "type": "integer"},
        {"name": "tax_grain", "label": "田租（石）", "type": "integer"},
        {"name": "year", "label": "統計年度", "type": "char"},
    ],
}

# ============================================================
# 表單定義（東漢官府內部文書用）
# ============================================================
FORM_DEFINITIONS = [
    {"name": "任官敕令", "slug": "appointment", "desc": "尚書台頒發之官員任命文書"},
    {"name": "辭官呈狀", "slug": "resignation", "desc": "官員申請致仕（退休）或辭官之文書"},
    {"name": "彈劾奏章", "slug": "impeach", "desc": "御史台上奏彈劾不法官員之公文"},
    {"name": "獄案移文", "slug": "case-transfer", "desc": "廷尉府與州郡之間移送案件之公文"},
    {"name": "戶籍移牒", "slug": "census", "desc": "州郡上報戶籍田畝數據之公文"},
]

FORM_FIELDS = {
    "任官敕令": [
        {"label": "被任命者姓名", "type": "char"},
        {"label": "被任命者籍貫", "type": "char"},
        {"label": "新任官職", "type": "char"},
        {"label": "所屬官署", "type": "char"},
        {"label": "秩俸（石/年）", "type": "integer"},
        {"label": "敕令頒布者", "type": "char"},
        {"label": "生效日期", "type": "date"},
    ],
    "辭官呈狀": [
        {"label": "辭官者姓名", "type": "char"},
        {"label": "現任官職", "type": "char"},
        {"label": "辭官理由", "type": "text"},
        {"label": "是否獲准", "type": "select", "options": ["准", "不准", "待議"]},
        {"label": "批覆日期", "type": "date"},
    ],
    "彈劾奏章": [
        {"label": "被彈劾者姓名", "type": "char"},
        {"label": "被彈劾者官職", "type": "char"},
        {"label": "彈劾罪名", "type": "select", "options": ["貪瀆", "失職", "結黨", "欺君", "濫權", "不孝", "瀆職"]},
        {"label": "彈劾事由", "type": "text"},
        {"label": "彈劾者姓名", "type": "char"},
        {"label": "彈劾者官職", "type": "char"},
        {"label": "上奏日期", "type": "date"},
    ],
    "獄案移文": [
        {"label": "案件編號", "type": "char"},
        {"label": "涉案人姓名", "type": "char"},
        {"label": "罪名", "type": "char"},
        {"label": "移送自（州郡）", "type": "char"},
        {"label": "移送至（官署）", "type": "char"},
        {"label": "移送原因", "type": "text"},
        {"label": "移送日期", "type": "date"},
    ],
    "戶籍移牒": [
        {"label": "上報州名", "type": "char"},
        {"label": "上報郡名", "type": "char"},
        {"label": "戶數", "type": "integer"},
        {"label": "口數", "type": "integer"},
        {"label": "田畝數（頃）", "type": "integer"},
        {"label": "上報官吏姓名", "type": "char"},
        {"label": "上報日期", "type": "date"},
    ],
}

# ============================================================
# 人名庫（隨機生成用）
# ============================================================
SURNAMES = [
    "李", "張", "王", "劉", "陳", "楊", "趙", "黃", "周", "吳",
    "徐", "孫", "馬", "朱", "胡", "郭", "何", "高", "林", "羅",
    "鄭", "梁", "謝", "宋", "唐", "韓", "曹", "許", "鄧", "蕭",
    "馮", "曾", "程", "蔡", "彭", "潘", "袁", "于", "董", "余",
    "蘇", "葉", "呂", "魏", "蔣", "田", "杜", "丁", "沈", "范",
]

GIVEN_NAMES = [
    "仲", "文", "伯", "叔", "季", "公", "子", "元", "長", "幼",
    "景", "昭", "敬", "孝", "仁", "義", "禮", "智", "信", "德",
    "武", "威", "明", "平", "安", "定", "國", "邦", "方", "剛",
]

ZI_PREFIXES = ["仲", "文", "伯", "叔", "季", "公", "子", "元", "長", "幼"]
ZI_SUFFIXES = [
    "遠", "昌", "達", "明", "德", "仁", "義", "禮", "智", "信",
    "和", "平", "安", "寧", "康", "興", "盛", "茂", "華", "章",
    "文", "武", "才", "良", "善", "正", "直", "方", "剛", "毅",
]

COUNTIES = [
    "潁川郡", "汝南郡", "南陽郡", "河內郡", "河東郡", "弘農郡",
    "京兆尹", "扶風郡", "馮翊郡", "陳留郡", "東郡", "濟陰郡",
    "山陽郡", "泰山郡", "濟南郡", "平原郡", "琅琊郡", "東海郡",
    "臨淮郡", "下邳郡", "廣陵郡", "會稽郡", "吳郡", "丹陽郡",
    "豫章郡", "廬江郡", "九江郡", "江夏郡", "南郡", "武陵郡",
    "零陵郡", "桂陽郡", "長沙郡", "巴郡", "蜀郡", "廣漢郡",
    "犍為郡", "牂牁郡", "益州郡", "漢中郡", "隴西郡", "天水郡",
    "武威郡", "張掖郡", "酒泉郡", "敦煌郡", "安定郡", "北地郡",
    "上郡", "西河郡", "朔方郡", "五原郡", "雲中郡", "定襄郡",
    "雁門郡", "代郡", "上谷郡", "涿郡", "漁陽郡", "右北平郡",
    "遼西郡", "遼東郡", "樂浪郡", "玄菟郡",
]


class Command(BaseCommand):
    help = '生成東漢末年官僚體制背景的假數據（官府部門 + 官職體系 + 公文系統）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--scale',
            type=str,
            default='small',
            choices=['small', 'medium', 'large'],
            help='數據規模: small(少量), medium(中等), large(大量)',
        )

    def handle(self, *args, **options):
        scale = options['scale']
        scales = {'small': 3, 'medium': 8, 'large': 20}
        repeat = scales[scale]

        self.stdout.write(self.style.WARNING(f'▶ 開始生成東漢末年官府體制數據（規模: {scale}）...'))

        # 創建管理員（模擬尚書令）
        admin, created = User.objects.get_or_create(
            username='shangshuling',
            defaults={
                'is_superuser': True,
                'is_staff': True,
                'email': 'shangshu@han.gov'
            }
        )
        if created:
            admin.set_password('123456')
            admin.save()
            self.stdout.write(f'  ✅ 創建管理用戶: {admin.username}（模擬尚書令，密碼: 123456）')

        # ============================================================
        # 1. ⚙️ custom_dashboard 的 Department → 東漢官府部門
        # ============================================================
        self.stdout.write(self.style.SUCCESS('\n📌 創建東漢官府部門（Department）...'))
        dept_map = {}
        for d in DEPARTMENTS:
            dept, created = Department.objects.get_or_create(
                code=d["code"],
                defaults={
                    "name": d["name"],
                    "description": d["desc"],
                }
            )
            dept_map[d["code"]] = dept
            if created:
                self.stdout.write(f'  ✅ 新增部門: {d["name"]}')
        self.stdout.write(f'  → 共 {len(dept_map)} 個官府部門')

        # ============================================================
        # 2. report app → 公文類型（Report → Category）
        # ============================================================
        self.stdout.write(self.style.SUCCESS('\n📌 創建東漢公文類型（Report / Category）...'))
        for report_name in REPORTS:
            report, _ = Report.objects.get_or_create(name=report_name)
            categories = CATEGORIES_MAP.get(report_name, [f"{report_name}類"])
            for cat_name in categories:
                Category.objects.get_or_create(report=report, name=cat_name)
        self.stdout.write(f'  → {len(REPORTS)} 種公文類型已建立')

        # ============================================================
        # 3. report app → 官職體系（ProductionType / ProductionMonth）
        # ============================================================
        self.stdout.write(self.style.SUCCESS('\n📌 創建官職體系數據（ProductionType / ProductionMonth）...'))
        for dept_name, ranks in OFFICIAL_RANKS.items():
            # 每個部門作為一個 Category（利用現有 Category）
            cat, _ = Category.objects.get_or_create(
                report=Report.objects.first(),
                name=f"{dept_name}官職"
            )
            for rank_title in ranks:
                ptype, _ = ProductionType.objects.get_or_create(
                    category=cat,
                    name=rank_title
                )
                # 為每個官職生成各月份的數據（例如每月俸祿或編制人數）
                for month_name in HAN_MONTHS:
                    era = random.choice(HAN_ERA_YEARS)
                    value = random.randint(100, 10000)
                    ProductionMonth.objects.get_or_create(
                        p_type=ptype,
                        month_name=month_name,
                        defaults={
                            'value': value,
                            'content': f"{era}{month_name}，{dept_name}之【{rank_title}】編制/俸祿數據：{value}。",
                        }
                    )
        self.stdout.write(f'  → 官職體系數據建立完成')

        # ============================================================
        # 4. dynamic_table → 東漢官府檔案表格
        # ============================================================
        self.stdout.write(self.style.SUCCESS('\n📌 創建東漢官府檔案表格（TableDefinition / Record）...'))
        for td_def in TABLE_DEFINITIONS:
            table, _ = TableDefinition.objects.get_or_create(
                name=td_def["name"],
                defaults={"description": td_def["desc"]}
            )
            # 建立字段
            fields_conf = TABLE_FIELDS[td_def["name"]]
            for idx, f_def in enumerate(fields_conf):
                FieldDefinition.objects.get_or_create(
                    table=table,
                    name=f_def["name"],
                    defaults={
                        "label": f_def["label"],
                        "field_type": f_def["type"],
                        "required": False,
                        "order": idx,
                    }
                )

            # 生成記錄
            for _ in range(repeat * 2):
                data = {}
                if td_def["name"] == "百官名籍":
                    surname = random.choice(SURNAMES)
                    given = random.choice(GIVEN_NAMES) + random.choice(["", "之", "世"])
                    zi = f"{random.choice(ZI_PREFIXES)}{random.choice(ZI_SUFFIXES)}"
                    dept_obj = random.choice(list(dept_map.values()))
                    ranks_list = OFFICIAL_RANKS.get(dept_obj.name, ["未置官"])
                    data = {
                        "name": surname + given,
                        "zi": zi,
                        "hometown": random.choice(COUNTIES),
                        "department": dept_obj.name,
                        "title": random.choice(ranks_list),
                        "rank_salary": random.choice([2000, 1800, 1200, 1000, 800, 600, 400, 300, 200, 100]),
                        "appoint_year": random.choice(HAN_ERA_YEARS),
                        "age": random.randint(25, 70),
                    }
                elif td_def["name"] == "俸祿冊":
                    data = {
                        "department": random.choice(list(dept_map.values())).name,
                        "official_name": fake.name(),
                        "title": random.choice(random.choice(list(OFFICIAL_RANKS.values()))),
                        "rank": f"{random.choice(['中二千石', '二千石', '比二千石', '千石', '比千石', '六百石', '比六百石', '四百石', '三百石', '二百石'])}",
                        "grain": random.randint(200, 2000),
                        "cash": random.randint(100, 5000),
                        "year": random.choice(HAN_ERA_YEARS),
                    }
                elif td_def["name"] == "考績簿":
                    data = {
                        "official_name": fake.name(),
                        "department": random.choice(list(dept_map.values())).name,
                        "title": random.choice(random.choice(list(OFFICIAL_RANKS.values()))),
                        "grade": random.choice(["優（上上）", "良（上中）", "中（上下）", "中中", "中下", "下"]),
                        "comment": f"該員{random.choice(['勤勉奉公', '才幹出眾', '中規中矩', '怠惰失職', '貪墨被劾'])}，{random.choice(['宜加擢升', '留任原職', '降級調用', '免職查辦'])}。",
                        "year": random.choice(HAN_ERA_YEARS),
                    }
                elif td_def["name"] == "刑獄錄":
                    data = {
                        "case_number": f"延尉{random.choice(['建安', '中平', '初平', '興平'])}{random.randint(1, 24)}年字第{random.randint(1, 999)}號",
                        "defendant": fake.name(),
                        "crime": random.choice(["貪污受賄", "矯詔欺君", "玩忽職守", "結黨營私", "盜用公款", "毆打上官", "洩露機密", "強佔民田"]),
                        "prosecutor": fake.name(),
                        "verdict": random.choice(["斬立決", "腰斬", "棄市", "流放三千里", "髡鉗為城旦", "免官削爵", "罰俸一年", "申斥釋放"]),
                        "year": random.choice(HAN_ERA_YEARS),
                    }
                elif td_def["name"] == "戶籍田畝冊":
                    data = {
                        "province": random.choice(["豫州", "兗州", "徐州", "青州", "涼州", "并州", "冀州", "荊州", "揚州", "益州"]),
                        "county": random.choice(COUNTIES),
                        "households": random.randint(5000, 200000),
                        "population": random.randint(20000, 800000),
                        "farmland": random.randint(1000, 50000),
                        "tax_grain": random.randint(2000, 100000),
                        "year": random.choice(HAN_ERA_YEARS),
                    }

                Record.objects.get_or_create(
                    table=table,
                    created_by=admin,
                    data=data,
                )
        self.stdout.write(f'  → 官府檔案表格數據建立完成')

        # ============================================================
        # 5. custom_dashboard → 東漢官府公文表單
        # ============================================================
        self.stdout.write(self.style.SUCCESS('\n📌 創建東漢官府公文表單（FormDefinition / FormRecord）...'))
        for fd_def in FORM_DEFINITIONS:
            form, _ = FormDefinition.objects.get_or_create(
                slug=fd_def["slug"],
                defaults={
                    "department": random.choice(list(dept_map.values())),
                    "name": fd_def["name"],
                    "description": fd_def["desc"],
                }
            )
            fields_conf = FORM_FIELDS[fd_def["name"]]
            for idx, ff_def in enumerate(fields_conf):
                opts = ff_def.get("options")
                FormField.objects.get_or_create(
                    form=form,
                    label=ff_def["label"],
                    defaults={
                        "field_type": ff_def["type"],
                        "required": random.choice([True, False]),
                        "options": opts if opts else None,
                        "order": idx,
                    }
                )
            # 生成記錄
            for _ in range(repeat * 3):
                record_data = {}
                for ff_def in fields_conf:
                    label = ff_def["label"]
                    ftype = ff_def["type"]
                    if ftype == "char":
                        record_data[label] = fake.name() if "姓名" in label else random.choice(COUNTIES)
                    elif ftype == "integer":
                        record_data[label] = random.randint(100, 50000)
                    elif ftype == "text":
                        record_data[label] = f"伏惟聖裁。臣{random.choice(['竊以為', '謹按', '伏查'])}，{fake.sentence()}。"
                    elif ftype == "date":
                        record_data[label] = f"建安{random.randint(1, 24)}年{random.choice(['正', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '臘'])}月"
                    elif ftype == "select":
                        opts = ff_def.get("options", [])
                        record_data[label] = random.choice(opts) if opts else "無"

                FormRecord.objects.create(
                    form=form,
                    department=random.choice(list(dept_map.values())),
                    created_by=admin,
                    data=record_data,
                    status=random.choice(['draft', 'submitted', 'approved']),
                )

        self.stdout.write(self.style.SUCCESS('\n✅ 所有東漢末年官府體制數據生成完成！'))
        self.stdout.write(self.style.WARNING('💡 想刪除這些數據，請執行: python manage.py delete_generated_data'))
