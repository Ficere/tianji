#!/usr/bin/env python3
"""
天机 · 综合命理测算计算脚本 v8.3
支持：八字五行、四柱自动计算、袁天罡称骨、紫微排盘（14主星+四化+大限）、
      西洋星座（太阳/月亮/上升）、三才五格姓名测算、多人合盘评分

主要能力：
  - P1-A: 星座精确化 —— 用太阳黄经精确判断太阳星座，消除固定边界错判
  - P1-B: 紫微14主星安星 —— 紫微系+天府系完整落宫，12颗常用辅星
  - P2-A: 月亮星座 —— Meeus简化月球黄经，边界±3°时给出提示
  - P2-B: 四化飞星 —— 按年干安化禄/化权/化科/化忌；大限推算序列
  - P2-C: 上升星座 —— 基于出生地经纬度+恒星时计算上升点（用户选填城市）

用法：
  python fortune_calc.py --input data.json --output result.json

输入JSON格式（v5.0不变，无需bazi字段）：
{
  "members": [
    {
      "name": "张三",
      "gender": "男",
      "solar_date": "1990-05-20",
      "birth_time": "08:30",
      "lunar": {"month": 4, "day": 26},
      "surname_len": 1,
      "birth_city": "北京"   // 可选，用于上升星座计算
    }
  ]
}
"""

import json
import sys
import argparse
import math
import datetime

# 公历→农历转换（lunar-lite库，pip install lunar-lite）
try:
    from lunar_lite import solar_to_lunar as _solar_to_lunar
    LUNAR_LITE_AVAILABLE = True
    def solar_to_lunar(year, month, day):
        """公历转农历，返回 (lunar_month, lunar_day)。
        依赖 lunar-lite 库。若库不可用则返回 (1, 1) 并打印警告。
        """
        d = _solar_to_lunar(datetime.date(year, month, day))
        return d.month, d.day
except ImportError:
    LUNAR_LITE_AVAILABLE = False
    def solar_to_lunar(year, month, day):
        print("⚠️ 警告：lunar-lite库未安装，无法自动转换农历，称骨计算将不准确。请运行: pip install lunar-lite", file=sys.stderr)
        return 1, 1

# ============================================================
# 基础数据
# ============================================================

TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
SHENG_XIAO = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

WU_XING_GAN = {"甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土", "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"}
WU_XING_ZHI = {"子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火", "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水"}
YIN_YANG_GAN = {"甲": "阳", "乙": "阴", "丙": "阳", "丁": "阴", "戊": "阳", "己": "阴", "庚": "阳", "辛": "阴", "壬": "阳", "癸": "阴"}

NA_YIN = {
    "甲子": "海中金", "乙丑": "海中金", "丙寅": "炉中火", "丁卯": "炉中火",
    "戊辰": "大林木", "己巳": "大林木", "庚午": "路旁土", "辛未": "路旁土",
    "壬申": "剑锋金", "癸酉": "剑锋金", "甲戌": "山头火", "乙亥": "山头火",
    "丙子": "涧下水", "丁丑": "涧下水", "戊寅": "城头土", "己卯": "城头土",
    "庚辰": "白蜡金", "辛巳": "白蜡金", "壬午": "杨柳木", "癸未": "杨柳木",
    "甲申": "泉中水", "乙酉": "泉中水", "丙戌": "屋上土", "丁亥": "屋上土",
    "戊子": "霹雳火", "己丑": "霹雳火", "庚寅": "松柏木", "辛卯": "松柏木",
    "壬辰": "长流水", "癸巳": "长流水", "甲午": "沙中金", "乙未": "沙中金",
    "丙申": "山下火", "丁酉": "山下火", "戊戌": "平地木", "己亥": "平地木",
    "庚子": "壁上土", "辛丑": "壁上土", "壬寅": "金箔金", "癸卯": "金箔金",
    "甲辰": "覆灯火", "乙巳": "覆灯火", "丙午": "天河水", "丁未": "天河水",
    "戊申": "大驿土", "己酉": "大驿土", "庚戌": "钗钏金", "辛亥": "钗钏金",
    "壬子": "桑柘木", "癸丑": "桑柘木", "甲寅": "大溪水", "乙卯": "大溪水",
    "丙辰": "沙中土", "丁巳": "沙中土", "戊午": "天上火", "己未": "天上火",
    "庚申": "石榴木", "辛酉": "石榴木", "壬戌": "大海水", "癸亥": "大海水",
}

CANG_GAN = {
    "子": ["癸"], "丑": ["己", "癸", "辛"], "寅": ["甲", "丙", "戊"],
    "卯": ["乙"], "辰": ["戊", "乙", "癸"], "巳": ["丙", "庚", "戊"],
    "午": ["丁", "己"], "未": ["己", "丁", "乙"], "申": ["庚", "壬", "戊"],
    "酉": ["辛"], "戌": ["戊", "辛", "丁"], "亥": ["壬", "甲"],
}

SEASON_MAP = {
    "寅": "春", "卯": "春", "辰": "春",
    "巳": "夏", "午": "夏", "未": "夏",
    "申": "秋", "酉": "秋", "戌": "秋",
    "亥": "冬", "子": "冬", "丑": "冬",
}

LUNAR_DAY_NAME = [
    "", "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
    "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
    "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"
]

LUNAR_MONTH_NAME = [
    "", "正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "冬", "腊"
]


# ============================================================
# 儒略日与日期转换
# ============================================================

def gregorian_to_jdn(year, month, day):
    """格里历日期转儒略日编号 (Julian Day Number)。"""
    if month <= 2:
        year -= 1
        month += 12
    A = year // 100
    B = 2 - A + A // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + B - 1524


def gregorian_to_jd(year, month, day, hour=0, minute=0):
    """公历日期时间转儒略日（浮点数）。"""
    y, m = year, month
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + A // 4
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + day + B - 1524.5
    jd += (hour + minute / 60.0) / 24.0
    return jd


# ============================================================
# 太阳黄经与节气计算
# ============================================================

def _solar_longitude(jde):
    """
    计算给定儒略日(力学时)的太阳视黄经（简化VSOP87）。
    参考：Jean Meeus《天文算法》第25章
    精度约0.01度，节气时刻误差 < 10分钟。
    """
    T = (jde - 2451545.0) / 36525.0
    L0 = (280.46646 + 36000.76983 * T + 0.0003032 * T * T) % 360
    M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360
    M_rad = math.radians(M)
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M_rad) \
      + (0.019993 - 0.000101 * T) * math.sin(2 * M_rad) \
      + 0.000289 * math.sin(3 * M_rad)
    sun_lon = L0 + C
    omega = 125.04 - 1934.136 * T
    sun_lon = sun_lon - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    return sun_lon % 360


# 节气对应太阳黄经度数 → 大致公历(月, 日)
_JIEQI_APPROX = {
    285: (1, 6), 300: (1, 20), 315: (2, 4), 330: (2, 19),
    345: (3, 6), 0: (3, 21), 15: (4, 5), 30: (4, 20),
    45: (5, 6), 60: (5, 21), 75: (6, 6), 90: (6, 21),
    105: (7, 7), 120: (7, 23), 135: (8, 7), 150: (8, 23),
    165: (9, 8), 180: (9, 23), 195: (10, 8), 210: (10, 23),
    225: (11, 7), 240: (11, 22), 255: (12, 7), 270: (12, 22),
}


def _find_solar_term_jde(year, target_lon):
    """
    精确计算指定年份太阳黄经到达target_lon的时刻(JDE)。
    使用牛顿迭代法，初始估算基于节气的近似公历日期。
    """
    m, d = _JIEQI_APPROX.get(target_lon, (3, 21))
    jde_est = gregorian_to_jd(year, m, d, 12, 0)
    for _ in range(50):
        lon = _solar_longitude(jde_est)
        diff = target_lon - lon
        if diff > 180:
            diff -= 360
        elif diff < -180:
            diff += 360
        if abs(diff) < 0.00001:
            break
        jde_est += diff / 360.0 * 365.25
    return jde_est


def _jde_to_beijing(jde):
    """JDE(≈UT) 转北京时间 (year, month, day, hour, minute)。"""
    jd_bj = jde + 8.0 / 24.0
    z = jd_bj + 0.5
    Z = int(z)
    F = z - Z
    if Z < 2299161:
        A = Z
    else:
        alpha = int((Z - 1867216.25) / 36524.25)
        A = Z + 1 + alpha - alpha // 4
    B = A + 1524
    C = int((B - 122.1) / 365.25)
    D = int(365.25 * C)
    E = int((B - D) / 30.6001)
    day = B - D - int(30.6001 * E)
    month = E - 1 if E < 14 else E - 13
    year = C - 4716 if month > 2 else C - 4715
    hf = F * 24.0
    hour = int(hf)
    minute = int((hf - hour) * 60)
    return year, month, day, hour, minute


# 月建节气表：(节气名, 太阳黄经, 月支index in DI_ZHI)
_MONTH_JIEQI = [
    ("小寒", 285, 1),   # 丑月
    ("立春", 315, 2),   # 寅月
    ("惊蛰", 345, 3),   # 卯月
    ("清明", 15, 4),    # 辰月
    ("立夏", 45, 5),    # 巳月
    ("芒种", 75, 6),    # 午月
    ("小暑", 105, 7),   # 未月
    ("立秋", 135, 8),   # 申月
    ("白露", 165, 9),   # 酉月
    ("寒露", 195, 10),  # 戌月
    ("立冬", 225, 11),  # 亥月
    ("大雪", 255, 0),   # 子月
]


def _get_month_jieqi_dates(year):
    """
    获取覆盖指定公历年份的所有月建节气时刻（北京时间）。
    返回按时间排序的列表: [(solar_year, month, day, hour, minute, zhi_index, jieqi_name), ...]
    包含前一年12月的大雪、当年1月的小寒，以及当年所有节气直到下一年小寒。
    """
    results = []
    # 上一年大雪
    jde = _find_solar_term_jde(year - 1, 255)
    dt = _jde_to_beijing(jde)
    results.append((*dt, 0, "大雪"))
    # 当年小寒
    jde = _find_solar_term_jde(year, 285)
    dt = _jde_to_beijing(jde)
    results.append((*dt, 1, "小寒"))
    # 当年立春到大雪
    for name, lon, zhi_idx in _MONTH_JIEQI:
        if name in ("小寒",):
            continue
        jde = _find_solar_term_jde(year, lon)
        dt = _jde_to_beijing(jde)
        results.append((*dt, zhi_idx, name))
    # 下一年小寒
    jde = _find_solar_term_jde(year + 1, 285)
    dt = _jde_to_beijing(jde)
    results.append((*dt, 1, "小寒"))
    results.sort(key=lambda x: (x[0], x[1], x[2], x[3], x[4]))
    return results


# ============================================================
# 年柱计算
# ============================================================

def calc_year_pillar(year, month, day, hour=0, minute=0):
    """
    根据公历日期时间计算年柱天干地支。
    以立春为年的分界：立春前属上一年，立春后（含）属当年。
    hour/minute 为北京时间。
    """
    jde = _find_solar_term_jde(year, 315)
    lc_y, lc_m, lc_d, lc_h, lc_mi = _jde_to_beijing(jde)
    birth_val = (month, day, hour, minute)
    lichun_val = (lc_m, lc_d, lc_h, lc_mi)
    if birth_val < lichun_val:
        gz_year = year - 1
    else:
        gz_year = year
    gan_idx = (gz_year - 4) % 10
    zhi_idx = (gz_year - 4) % 12
    return TIAN_GAN[gan_idx] + DI_ZHI[zhi_idx]


# ============================================================
# 月柱计算
# ============================================================

_WUHU_DUN = {
    "甲": "丙", "己": "丙",
    "乙": "戊", "庚": "戊",
    "丙": "庚", "辛": "庚",
    "丁": "壬", "壬": "壬",
    "戊": "甲", "癸": "甲",
}


def calc_month_pillar(year, month, day, hour=0, minute=0):
    """
    根据公历日期时间计算月柱天干地支。
    月支由节气决定（每月以节气为界，非公历月初）。
    月干由五虎遁推算。
    """
    jieqi_dates = _get_month_jieqi_dates(year)
    birth_val = (year, month, day, hour, minute)
    zhi_idx = None
    for i in range(len(jieqi_dates) - 1):
        cur = jieqi_dates[i]
        nxt = jieqi_dates[i + 1]
        cur_val = (cur[0], cur[1], cur[2], cur[3], cur[4])
        nxt_val = (nxt[0], nxt[1], nxt[2], nxt[3], nxt[4])
        if cur_val <= birth_val < nxt_val:
            zhi_idx = cur[5]
            break
    if zhi_idx is None:
        zhi_idx = jieqi_dates[-1][5]
    month_zhi = DI_ZHI[zhi_idx]
    year_gz = calc_year_pillar(year, month, day, hour, minute)
    year_gan = year_gz[0]
    yin_gan = _WUHU_DUN[year_gan]
    yin_gan_idx = TIAN_GAN.index(yin_gan)
    offset = (zhi_idx - 2) % 12
    month_gan_idx = (yin_gan_idx + offset) % 10
    month_gan = TIAN_GAN[month_gan_idx]
    return month_gan + month_zhi


# ============================================================
# 时柱计算
# ============================================================

_WUSHU_DUN = {
    "甲": "甲", "己": "甲",
    "乙": "丙", "庚": "丙",
    "丙": "戊", "辛": "戊",
    "丁": "庚", "壬": "庚",
    "戊": "壬", "癸": "壬",
}


def calc_hour_pillar(day_gan, hour_float):
    """根据日干和出生时间（小时数）计算时柱。"""
    shichen_idx = get_shichen(hour_float)
    hour_zhi = DI_ZHI[shichen_idx]
    zi_gan = _WUSHU_DUN[day_gan]
    zi_gan_idx = TIAN_GAN.index(zi_gan)
    hour_gan_idx = (zi_gan_idx + shichen_idx) % 10
    hour_gan = TIAN_GAN[hour_gan_idx]
    return hour_gan + hour_zhi


# ============================================================
# 日柱计算（儒略日算法）
# ============================================================

def calc_day_pillar(year, month, day):
    """
    根据公历日期计算日柱天干地支。
    基准：2000-01-01 = JDN 2451545 = 戊午日
    """
    jdn = gregorian_to_jdn(year, month, day)
    base_jdn = 2451545
    base_gan = 4
    base_zhi = 6
    diff = jdn - base_jdn
    gan_idx = (base_gan + diff) % 10
    zhi_idx = (base_zhi + diff) % 12
    return TIAN_GAN[gan_idx] + DI_ZHI[zhi_idx]


def days_since_jieling(year, month, day, hour=0, minute=0):
    """
    自本月节令（立春/惊蛰/清明…）起算到出生时刻已过的天数（浮点）。

    人元司令分野需要这个日差才能定出当令藏干；
    取不到时返回 None，深层分析会退回本气并下调置信度。
    """
    try:
        jieqi_dates = _get_month_jieqi_dates(year)
        birth_val = (year, month, day, hour, minute)
        cur = None
        for i in range(len(jieqi_dates) - 1):
            a, b = jieqi_dates[i], jieqi_dates[i + 1]
            if (a[0], a[1], a[2], a[3], a[4]) <= birth_val < (b[0], b[1], b[2], b[3], b[4]):
                cur = a
                break
        if cur is None:
            return None
        jd_term = gregorian_to_jd(cur[0], cur[1], cur[2], cur[3], cur[4])
        jd_birth = gregorian_to_jd(year, month, day, hour, minute)
        delta = jd_birth - jd_term
        return round(delta, 3) if delta >= 0 else None
    except Exception:
        return None


def days_to_next_jieling(year, month, day, hour=0, minute=0):
    """
    自出生时刻到「下一个节令」的天数（浮点）。

    与 days_since_jieling 配对：起运数顺行数未来节、逆行数过去节，
    两者共用同一套节气时刻，精度一致。取不到返回 None。
    """
    try:
        jieqi_dates = _get_month_jieqi_dates(year)
        birth_val = (year, month, day, hour, minute)
        nxt = None
        for i in range(len(jieqi_dates) - 1):
            a, b = jieqi_dates[i], jieqi_dates[i + 1]
            if (a[0], a[1], a[2], a[3], a[4]) <= birth_val < (b[0], b[1], b[2], b[3], b[4]):
                nxt = b
                break
        if nxt is None:
            return None
        jd_term = gregorian_to_jd(nxt[0], nxt[1], nxt[2], nxt[3], nxt[4])
        jd_birth = gregorian_to_jd(year, month, day, hour, minute)
        delta = jd_term - jd_birth
        return round(delta, 3) if delta >= 0 else None
    except Exception:
        return None


def calc_four_pillars_split(instant_bjt, pillar_local):
    """
    分别用两个时钟计算四柱：
      - instant_bjt：出生瞬间换算成的北京时间 (y, m, d, h, mi)，用于与节气时刻比较，
        决定年柱（立春）和月柱（节令）。节气是天文瞬间，与出生地经度无关。
      - pillar_local：排盘时钟 (y, m, d, h, mi)，通常为出生地真太阳时，决定日柱与时柱。
    子时处理：晚子时不换日柱（23:00-00:00 仍用当日日柱）。
    """
    y, mo, d, h, mi = instant_bjt
    py, pmo, pd, ph, pmi = pillar_local
    year_pillar = calc_year_pillar(y, mo, d, h, mi)
    month_pillar = calc_month_pillar(y, mo, d, h, mi)
    day_pillar = calc_day_pillar(py, pmo, pd)
    hour_pillar = calc_hour_pillar(day_pillar[0], ph + pmi / 60.0)
    return [year_pillar, month_pillar, day_pillar, hour_pillar]


def calc_four_pillars(year, month, day, hour=0, minute=0):
    """
    一次性计算完整四柱八字（输入即排盘时钟，且按北京时间与节气比较）。
    子时处理：晚子时不换日柱（23:00-00:00 仍用当日日柱）。
    """
    hour_float = hour + minute / 60.0
    year_pillar = calc_year_pillar(year, month, day, hour, minute)
    month_pillar = calc_month_pillar(year, month, day, hour, minute)
    day_pillar = calc_day_pillar(year, month, day)
    hour_pillar = calc_hour_pillar(day_pillar[0], hour_float)
    return [year_pillar, month_pillar, day_pillar, hour_pillar]


# ============================================================
# 十神计算
# ============================================================

def get_shishen(day_gan, other_gan):
    day_wx = WU_XING_GAN[day_gan]
    other_wx = WU_XING_GAN[other_gan]
    same_yy = (YIN_YANG_GAN[day_gan] == YIN_YANG_GAN[other_gan])
    sheng = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    ke = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    if day_wx == other_wx:
        return "比肩" if same_yy else "劫财"
    elif sheng[day_wx] == other_wx:
        return "食神" if same_yy else "伤官"
    elif sheng[other_wx] == day_wx:
        return "偏印" if same_yy else "正印"
    elif ke[day_wx] == other_wx:
        return "偏财" if same_yy else "正财"
    elif ke[other_wx] == day_wx:
        return "七杀" if same_yy else "正官"
    return "未知"


def get_shichen(hour_float):
    h = hour_float
    if h >= 23 or h < 1: return 0
    elif h < 3: return 1
    elif h < 5: return 2
    elif h < 7: return 3
    elif h < 9: return 4
    elif h < 11: return 5
    elif h < 13: return 6
    elif h < 15: return 7
    elif h < 17: return 8
    elif h < 19: return 9
    elif h < 21: return 10
    else: return 11


# ============================================================
# 五行分析
# ============================================================

def analyze_wuxing(bazi):
    counts = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
    for pillar in bazi:
        counts[WU_XING_GAN[pillar[0]]] += 1
        counts[WU_XING_ZHI[pillar[1]]] += 1
    return counts


def analyze_wuxing_with_canggan(bazi):
    counts = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
    for pillar in bazi:
        counts[WU_XING_GAN[pillar[0]]] += 1
        for cg in CANG_GAN.get(pillar[1], []):
            counts[WU_XING_GAN[cg]] += 0.5
    return counts


# ============================================================
# 袁天罡称骨
# ============================================================

YEAR_WEIGHT = {
    "甲子": 12, "丙子": 16, "戊子": 15, "庚子": 7, "壬子": 5,
    "乙丑": 9, "丁丑": 8, "己丑": 7, "辛丑": 7, "癸丑": 7,
    "丙寅": 6, "戊寅": 8, "庚寅": 9, "壬寅": 9, "甲寅": 12,
    "丁卯": 7, "己卯": 19, "辛卯": 12, "癸卯": 12, "乙卯": 8,
    "戊辰": 12, "庚辰": 12, "壬辰": 10, "甲辰": 8, "丙辰": 8,
    "己巳": 5, "辛巳": 6, "癸巳": 7, "乙巳": 7, "丁巳": 6,
    "庚午": 9, "壬午": 8, "甲午": 15, "丙午": 13, "戊午": 19,
    "辛未": 8, "癸未": 7, "乙未": 6, "丁未": 5, "己未": 6,
    "壬申": 7, "甲申": 5, "丙申": 5, "戊申": 14, "庚申": 8,
    "癸酉": 8, "乙酉": 15, "丁酉": 14, "己酉": 5, "辛酉": 16,
    "甲戌": 15, "丙戌": 6, "戊戌": 14, "庚戌": 9, "壬戌": 10,
    "乙亥": 9, "丁亥": 16, "己亥": 9, "辛亥": 17, "癸亥": 6,
}

MONTH_WEIGHT = {1: 6, 2: 7, 3: 18, 4: 9, 5: 5, 6: 16, 7: 9, 8: 15, 9: 18, 10: 8, 11: 9, 12: 5}

DAY_WEIGHT = {
    1: 5, 2: 10, 3: 8, 4: 15, 5: 16, 6: 15, 7: 8, 8: 16, 9: 8, 10: 16,
    11: 9, 12: 17, 13: 8, 14: 17, 15: 10, 16: 8, 17: 9, 18: 18, 19: 5, 20: 15,
    21: 10, 22: 9, 23: 8, 24: 9, 25: 15, 26: 18, 27: 7, 28: 8, 29: 16, 30: 6
}

HOUR_WEIGHT = {0: 16, 1: 6, 2: 7, 3: 10, 4: 9, 5: 16, 6: 10, 7: 8, 8: 8, 9: 9, 10: 6, 11: 6}

CHENGGU_POEM = {
    21: ("短命非业谓大凶，平生灾难事重重，凶祸频临限逆境，终世困苦事不成。", "命极薄"),
    22: ("身寒骨冷苦伶仃，此命推来行乞人，劳劳碌碌无度日，中年打拱过平生。", "命薄"),
    23: ("此命推来骨轻轻，求谋做事事难成，妻儿兄弟应难许，别处他乡作散人。", "命薄"),
    24: ("此命推来福禄无，门庭困苦总难荣，六亲骨肉皆无靠，流到他乡作老人。", "命薄"),
    25: ("此命推来祖业微，门庭营度似希奇，六亲骨肉如水炭，一世勤劳自把持。", "命轻"),
    26: ("平生一路苦中求，独自营谋事不休，离祖出门宜早计，晚来衣禄自无忧。", "命轻"),
    27: ("一生做事少商量，难靠祖宗作主张，独马单枪空作去，早年晚岁总无长。", "命轻"),
    28: ("一生作事似飘蓬，祖宗产业在梦中，若不过房并改姓，也当移徒二三通。", "命轻"),
    29: ("初年运限未曾亨，纵有功名在后成，须过四旬方可上，移居改姓使为良。", "中等偏下"),
    30: ("劳劳碌碌苦中求，东走西奔何日休，若能终身勤与俭，老来稍可免忧愁。", "中等偏下"),
    31: ("忙忙碌碌苦中求，何日云开见日头，难得祖基家可立，中年衣食渐无忧。", "中等"),
    32: ("初年运错事难谋，渐有财源如水流，到的中年衣食旺，那时名利一齐来。", "中等"),
    33: ("早年做事事难成，百计徒劳枉费心，半世自如流水去，后来运到始得金。", "中等"),
    34: ("此命福气果如何，僧道门中衣禄多，离祖出家方得妙，终朝拜佛念弥陀。", "中等"),
    35: ("生平福量不周全，祖业根基觉少传，营事生涯宜守旧，时来衣食胜从前。", "中等"),
    36: ("不须劳碌过平生，独自成家福不轻，早有福星常照命，任君行去百般成。", "中等偏上"),
    37: ("此命般般事不成，弟兄少力自孤成，虽然祖业须微有，来的明时去的暗。", "中等"),
    38: ("一生骨肉最清高，早入学门姓名标，待看年将三十六，蓝衣脱去换红袍。", "中等偏上"),
    39: ("此命终身运不通，劳劳做事尽皆空，苦心竭力成家计，到得那时在梦中。", "中等偏下"),
    40: ("平生衣禄是绵长，件件心中自主张，前面风霜都受过，从来必定享安泰。", "中上"),
    41: ("此命推来事不同，为人能干异凡庸，中年还有逍遥福，不比前年云未通。", "中上"),
    42: ("得宽怀处且宽怀，何用双眉总不开，若使中年命运济，那时名利一齐来。", "中上"),
    43: ("为人心性最聪明，做事轩昂近贵人，衣禄一生天数定，不须劳碌是丰亨。", "中上"),
    44: ("来事由天莫苦求，须知福禄胜前途，当年财帛难如意，晚景欣然便不忧。", "中上"),
    45: ("福中取贵格求真，明敏才华志自伸，福禄寿全家道吉，桂兰毓秀晚荣臻。", "上等"),
    46: ("东西南北尽皆通，出姓移名更觉隆，衣禄无亏天数定，中年晚景一般同。", "上等"),
    47: ("此命推来旺末年，妻荣子贵自怡然，平生原有滔滔福，可有财源如水流。", "上等"),
    48: ("幼年运道未曾享，苦是蹉跎再不兴，兄弟六亲皆无靠，一身事业晚年成。", "中上"),
    49: ("此命推来福不轻，自立自成显门庭，从来富贵人亲近，使婢差奴过一生。", "上等"),
    50: ("为利为名终日劳，中年福禄也多遭，老来是有财星照，不比前番目下高。", "上等"),
    51: ("一世荣华事事通，不须劳碌自亨通，兄弟叔侄皆如意，家业成时福禄宏。", "上等"),
    52: ("一世亨通事事能，不须劳思自然能，宗施欣然心皆好，家业丰亨自称心。", "上等"),
    53: ("此格推来气象真，兴家发达在其中，一生福禄安排定，却是人间一富翁。", "上等"),
    54: ("此命推来厚且清，诗书满腹看功成，丰衣足食自然稳，正是人间有福人。", "上等"),
    55: ("走马扬鞭争名利，少年做事废筹论，一朝福禄源源至，富贵荣华显六亲。", "上上"),
    56: ("此格推来礼仪通，一生福禄用无穷，甜酸苦辣皆尝过，财源滚滚稳且丰。", "上上"),
    57: ("福禄盈盈万事全，一生荣耀显双亲，名扬威震人钦敬，处世逍遥似遇春。", "上上"),
    58: ("平生福禄自然来，名利兼全福禄偕，雁塔提名为贵客，紫袍金带走金鞋。", "上上"),
    59: ("细推此格妙且清，必定才高礼仪通，甲第之中应有分，扬鞭走马显威荣。", "极佳"),
    60: ("一朝金榜快题名，显祖荣宗立大功，衣食定然原欲足，田园财帛更丰盈。", "极佳"),
    61: ("不做朝中金榜客，定为世上一财翁，聪明天赋经书熟，名显高克自是荣。", "极佳"),
    62: ("此名生来福不穷，读书必定显亲荣，紫衣金带为卿相，富贵荣华皆可同。", "极佳"),
    63: ("命主为官福禄长，得来富贵定非常，名题金塔传金榜，定中高科天下扬。", "极佳"),
    64: ("此格权威不可当，紫袍金带坐高堂，荣华富贵谁能及，积玉堆金满储仓。", "极佳"),
    65: ("细推此命福不轻，安国安邦极品人，文绣雕梁政富贵，威声照耀四方闻。", "极佳"),
    66: ("此格人间一福人，堆金积玉满堂春，从来富贵由天定，正笏垂绅谒圣君。", "极佳"),
    67: ("此名生来福自宏，田园家业最高隆，平生衣禄丰盈足，一世荣华万事通。", "极佳"),
    68: ("富贵由天莫苦求，万金家计不须谋，十年不比前番事，祖业根基水上舟。", "极佳"),
    69: ("君是人间衣禄星，一生福贵众人钦，纵然福禄由天定，安享荣华过一生。", "极佳"),
    70: ("此命推来福不轻，不须愁虑苦劳心，一生天定衣与禄，富贵荣华过一生。", "极佳"),
    71: ("此命生来大不同，公侯卿相在其中，一生自有逍遥福，富贵荣华极品隆。", "极佳"),
    72: ("此格世界罕有生，十代积善产此人，天上紫微来照命，统治万民乐太平。", "极佳"),
}


def weight_str(w):
    if w >= 10:
        return f"{w // 10}两{w % 10}钱"
    return f"{w}钱"


def calc_chenggu(year_gz, lunar_month, lunar_day, hour):
    hour_idx = get_shichen(hour)
    year_w = YEAR_WEIGHT.get(year_gz, 0)
    month_w = MONTH_WEIGHT.get(lunar_month, 0)
    day_w = DAY_WEIGHT.get(lunar_day, 0)
    hour_w = HOUR_WEIGHT.get(hour_idx, 0)
    total = year_w + month_w + day_w + hour_w
    poem, level = CHENGGU_POEM.get(total, ("此骨重不在常规歌诀范围内", ""))
    return {
        "年": weight_str(year_w), "月": weight_str(month_w),
        "日": weight_str(day_w), "时": weight_str(hour_w),
        "总重": weight_str(total), "总重数": total,
        "歌诀": poem, "等级": level,
    }


# ============================================================
# P1-A: 星座精确化 —— 太阳黄经精确判断
# ============================================================

ZODIAC_INFO = {
    "白羊座": {
        "元素": "火", "守护星": "火星", "模式": "开创",
        "特质": "勇敢、冲动、直率、热情、好胜",
        "优势": "行动力强、充满热忱、敢于开拓、领导力天然",
        "挑战": "容易冲动、缺乏耐心、难以收尾、自我中心",
        "人际": "朋友眼中的发起者，不擅长维系但擅长点燃",
        "核心需求": "自由与挑战，拒绝停滞",
    },
    "金牛座": {
        "元素": "土", "守护星": "金星", "模式": "固定",
        "特质": "稳重、务实、固执、享受、忠诚",
        "优势": "耐心持久、可靠踏实、审美出众、情感专一",
        "挑战": "抗拒变化、固执己见、行动迟缓、过于依赖稳定",
        "人际": "可信赖的老友型，难以发展但极为忠诚",
        "核心需求": "物质安全感与感官愉悦",
    },
    "双子座": {
        "元素": "风", "守护星": "水星", "模式": "变动",
        "特质": "聪明、善变、沟通、好奇、灵活",
        "优势": "思维敏捷、口才出众、学习快、适应性强",
        "挑战": "注意力分散、表里不一、难以深入、优柔寡断",
        "人际": "社交蝴蝶，认识的人多但深交的少",
        "核心需求": "信息刺激与多元体验",
    },
    "巨蟹座": {
        "元素": "水", "守护星": "月亮", "模式": "开创",
        "特质": "温柔、顾家、敏感、保护、多情",
        "优势": "情感丰富、直觉敏锐、照顾他人、忠于家庭",
        "挑战": "情绪化、记仇、过度保护、依赖感重",
        "人际": "小圈子极深情，陌生人面前筑起壳",
        "核心需求": "情感安全感与归属感",
    },
    "狮子座": {
        "元素": "火", "守护星": "太阳", "模式": "固定",
        "特质": "自信、慷慨、热情、领导、骄傲",
        "优势": "领袖魅力、创造力强、慷慨大方、忠于承诺",
        "挑战": "自我为中心、需要被认可、骄傲不易妥协",
        "人际": "舞台中心型，吸引追随者但需要真诚回应",
        "核心需求": "被看见、被欣赏、被尊重",
    },
    "处女座": {
        "元素": "土", "守护星": "水星", "模式": "变动",
        "特质": "细致、完美、分析、服务、挑剔",
        "优势": "严谨细心、分析力强、可靠务实、服务意识强",
        "挑战": "过度苛求、自我批评、优柔寡断、焦虑倾向",
        "人际": "默默付出型，不善于表达需求",
        "核心需求": "秩序感与被需要感",
    },
    "天秤座": {
        "元素": "风", "守护星": "金星", "模式": "开创",
        "特质": "和谐、优雅、犹豫、公正、社交",
        "优势": "外交手腕强、审美高雅、善于合作、追求公平",
        "挑战": "优柔寡断、回避冲突、讨好倾向、不易表达真实立场",
        "人际": "天生社交家，但真实自我常被和谐外表遮盖",
        "核心需求": "平衡、美感与伴侣关系",
    },
    "天蝎座": {
        "元素": "水", "守护星": "冥王星", "模式": "固定",
        "特质": "深邃、神秘、执着、洞察、占有",
        "优势": "洞察力强、意志坚定、感情深厚、擅长危机应对",
        "挑战": "控制欲强、记恨、妒忌、难以信任他人",
        "人际": "要么极深要么极远，鲜有中间状态",
        "核心需求": "真实的深度连接与掌控感",
    },
    "射手座": {
        "元素": "火", "守护星": "木星", "模式": "变动",
        "特质": "自由、乐观、冒险、直言、哲思",
        "优势": "乐观开阔、哲学思维、行动力、探索欲强",
        "挑战": "不负责任、过于直接、回避承诺、虎头蛇尾",
        "人际": "广博却浅淡，重自由轻稳定",
        "核心需求": "自由、意义感与无限可能",
    },
    "摩羯座": {
        "元素": "土", "守护星": "土星", "模式": "开创",
        "特质": "严谨、上进、坚韧、务实、保守",
        "优势": "野心勃勃、自律极强、长期规划、责任感重",
        "挑战": "过于功利、压抑情感、悲观倾向、与人有距离感",
        "人际": "慢热型，值得信赖但需要时间建立",
        "核心需求": "成就感、地位与长期安全",
    },
    "水瓶座": {
        "元素": "风", "守护星": "天王星", "模式": "固定",
        "特质": "独立、创新、博爱、叛逆、理性",
        "优势": "思维前卫、人道主义、客观理性、原创力强",
        "挑战": "情感疏离、固执于理念、叛逆为叛逆、过于理性",
        "人际": "爱全人类却难以亲近个体",
        "核心需求": "独立、理想与与众不同",
    },
    "双鱼座": {
        "元素": "水", "守护星": "海王星", "模式": "变动",
        "特质": "浪漫、直觉、同情、梦幻、牺牲",
        "优势": "同理心强、艺术天分、直觉敏锐、包容力大",
        "挑战": "界限模糊、逃避现实、容易受影响、自我牺牲过度",
        "人际": "感同身受型，容易被他人情绪淹没",
        "核心需求": "超越与灵性连接，逃离粗粝现实",
    },
}

ZODIAC_ORDER = ["白羊座", "金牛座", "双子座", "巨蟹座", "狮子座", "处女座",
                "天秤座", "天蝎座", "射手座", "摩羯座", "水瓶座", "双鱼座"]

# 星座与黄经：白羊 0°，金牛 30°，...，双鱼 330°
# 上升星座/月亮解读补充
_MOON_SIGN_KEYWORDS = {
    "白羊座": "情绪直接爆发、需要即时回应、内心渴望冲锋",
    "金牛座": "情绪稳定如山、需要物质与感官安慰、记情绪账",
    "双子座": "情绪通过语言宣泄、理性化感受、内心矛盾频繁",
    "巨蟹座": "情绪如潮汐、极度敏感、保护外壳下有无限柔情",
    "狮子座": "情绪需要被看见、容易因被忽视而受伤、戏剧化",
    "处女座": "情绪内化为焦虑、担心出错、用行动代替情感表达",
    "天秤座": "情绪追求和谐、回避冲突、难以表达真实不满",
    "天蝎座": "情绪如暗流、不轻易示人、伤了就记一辈子",
    "射手座": "情绪乐观快速、不愿深陷悲伤、需要自由消化",
    "摩羯座": "情绪压抑克制、用工作逃避感受、渴望被理解",
    "水瓶座": "情绪理性化、拒绝被情绪控制、保持超然距离",
    "双鱼座": "情绪如海绵吸收周围一切、边界模糊、直觉超强",
}

_RISING_SIGN_KEYWORDS = {
    "白羊座": "第一印象：精力充沛、直接、有点好斗，充满活力",
    "金牛座": "第一印象：稳重可靠、有品味、不慌不忙，给人安全感",
    "双子座": "第一印象：机灵健谈、反应快、表情丰富，善于打破沉默",
    "巨蟹座": "第一印象：温柔体贴、略显腼腆、有家庭气息，让人舒适",
    "狮子座": "第一印象：自信闪耀、有存在感、喜欢被注意，天生领袖气场",
    "处女座": "第一印象：整洁有条理、谨慎观察、话不多但精准",
    "天秤座": "第一印象：优雅迷人、和善礼貌、重视外表，让人如沐春风",
    "天蝎座": "第一印象：神秘深沉、目光锐利、沉默中带压迫感",
    "射手座": "第一印象：开朗爽直、大大咧咧、充满冒险精神",
    "摩羯座": "第一印象：成熟稳重、专业可信、保持距离，老成持重",
    "水瓶座": "第一印象：与众不同、独立特行、有点冷淡但极有个性",
    "双鱼座": "第一印象：温柔飘逸、眼神迷离、有种难以捉摸的梦幻感",
}


def get_zodiac_precise(year, month, day, hour=12, minute=0, tz_offset_hours=8.0):
    """
    P1-A: 使用太阳黄经精确判断太阳星座。
    消除固定月/日边界的错判（边界附近生日每年切换时刻不同）。
    返回: (星座名, 星座信息dict, 黄经度数, 是否边界附近)
    """
    jd = gregorian_to_jd(year, month, day, hour, minute)
    # 出生地当地钟表时间转 UT。默认 +8 保持中国用户的向后兼容行为。
    jd_ut = jd - tz_offset_hours / 24.0
    lon = _solar_longitude(jd_ut)
    sign_idx = int(lon // 30) % 12
    degree_in_sign = lon % 30
    # 边界±2°（约±2天）时发出提示
    near_boundary = degree_in_sign < 2.0 or degree_in_sign > 28.0
    sign_name = ZODIAC_ORDER[sign_idx]
    return sign_name, ZODIAC_INFO.get(sign_name, {}), round(lon, 2), near_boundary


def get_zodiac(month, day):
    """
    向后兼容接口（旧版固定边界）。
    新代码请使用 get_zodiac_precise()。
    """
    # 用当年正午计算，year 影响不大只差±1度
    sign, info, lon, near = get_zodiac_precise(2000, month, day, 12, 0)
    return sign, info


def zodiac_angle(z1, z2):
    idx1 = ZODIAC_ORDER.index(z1)
    idx2 = ZODIAC_ORDER.index(z2)
    diff = abs(idx2 - idx1)
    if diff > 6:
        diff = 12 - diff
    return diff * 30


# ============================================================
# P2-A: 月亮星座 —— Meeus 简化月球黄经
# ============================================================

def _moon_longitude(jd_ut):
    """
    简化月球黄经计算（Meeus《天文算法》第47章 ELP2000-82B 主要项）。
    精度约 ±1°（对应月亮移动时间约 ±2小时）。
    在星座边界±3°以内时应提示不确定性。
    """
    T = (jd_ut - 2451545.0) / 36525.0
    # 月亮平黄经
    L0 = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T + T * T * T / 538841.0
    # 太阳平近点角
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T * T
    # 月亮平近点角
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T * T + T * T * T / 69699.0
    # 月亮纬度参数
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T * T
    # 月日距角（elongation）
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T * T + T * T * T / 545868.0

    # 转为弧度
    M_r = math.radians(M % 360)
    Mp_r = math.radians(Mp % 360)
    F_r = math.radians(F % 360)
    D_r = math.radians(D % 360)

    # 主要经度修正项（取前20项，单位：0.000001°）
    corrections = [
        6288774 * math.sin(Mp_r),
        1274027 * math.sin(2 * D_r - Mp_r),
        658314  * math.sin(2 * D_r),
        213618  * math.sin(2 * Mp_r),
        -185116 * math.sin(M_r),
        -114332 * math.sin(2 * F_r),
        58793   * math.sin(2 * D_r - 2 * Mp_r),
        57066   * math.sin(2 * D_r - M_r - Mp_r),
        53322   * math.sin(2 * D_r + Mp_r),
        45758   * math.sin(2 * D_r - M_r),
        -40923  * math.sin(M_r - Mp_r),
        -34720  * math.sin(D_r),
        -30383  * math.sin(M_r + Mp_r),
        15327   * math.sin(2 * D_r - 2 * F_r),
        -12528  * math.sin(Mp_r + 2 * F_r),
        10980   * math.sin(Mp_r - 2 * F_r),
        10675   * math.sin(4 * D_r - Mp_r),
        10034   * math.sin(3 * Mp_r),
        8548    * math.sin(4 * D_r - 2 * Mp_r),
        -7888   * math.sin(2 * D_r + M_r - Mp_r),
    ]
    lon_correction = sum(corrections) / 1000000.0  # 转换为度

    moon_lon = (L0 + lon_correction) % 360
    return moon_lon


def get_moon_sign(year, month, day, hour=12, minute=0, tz_offset_hours=8.0):
    """
    P2-A: 计算月亮星座。
    返回: (星座名, 星座内度数, 是否边界附近, 月球黄经)
    边界附近（±3°）时建议提示"建议用专业软件确认"。
    """
    jd = gregorian_to_jd(year, month, day, hour, minute)
    jd_ut = jd - tz_offset_hours / 24.0
    lon = _moon_longitude(jd_ut)
    sign_idx = int(lon // 30) % 12
    degree_in_sign = lon % 30
    near_boundary = degree_in_sign < 3.0 or degree_in_sign > 27.0
    sign_name = ZODIAC_ORDER[sign_idx]
    return sign_name, round(degree_in_sign, 1), near_boundary, round(lon, 2)


# ============================================================
# 全球城市坐标库 + 真太阳时校正 + 上升星座
# ============================================================

import os as _os

_CITY_COORDS_PATH = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "references", "city_coords.json")


def _load_city_coords():
    """加载全球城市坐标库（references/city_coords.json）。
    覆盖中国全部地级市/自治州 + 全球350+主要城市，中文名为主键。
    若文件缺失，回退到内置的精简城市表，保证脚本可用。
    """
    try:
        with open(_CITY_COORDS_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return {k: tuple(v) for k, v in raw.items() if not k.startswith("_")}
    except Exception:
        return {
            "北京": (39.9042, 116.4074), "上海": (31.2304, 121.4737),
            "广州": (23.1291, 113.2644), "深圳": (22.5431, 114.0579),
            "成都": (30.5728, 104.0668), "重庆": (29.5630, 106.5516),
            "杭州": (30.2741, 120.1551), "南京": (32.0603, 118.7969),
            "武汉": (30.5928, 114.3055), "西安": (34.3416, 108.9398),
            "纽约": (40.7128, -74.0060), "伦敦": (51.5074, -0.1278),
            "东京": (35.6762, 139.6503), "巴黎": (48.8566, 2.3522),
            "悉尼": (-33.8688, 151.2093),
        }


CITY_COORDS = _load_city_coords()

# timezonefinder：离线经纬度→IANA时区名查询（可选依赖，缺失时回退固定时区估算）
try:
    from timezonefinder import TimezoneFinder as _TimezoneFinder
    _TF_INSTANCE = _TimezoneFinder()
except Exception:
    # 包缺失、数据文件不兼容或初始化失败时都安全降级到经度估算。
    _TF_INSTANCE = None

# pytz：离线时区→UTC偏移查询，正确处理历史时区变更和夏令时（可选依赖）
try:
    import pytz as _pytz
except ImportError:
    _pytz = None


def parse_city_or_coords(city_input):
    """
    解析出生地输入，支持三种形式：
    1. 内置城市库中的中文/别名城市名，如 "普洱"、"纽约"
    2. 直接经纬度字符串 "纬度,经度"，如 "22.78,100.98"
    3. (lat, lon) 元组/列表

    返回: (lat, lon, resolved_name) 或 (None, None, None) 如果无法解析
    """
    if city_input is None:
        return None, None, None
    if isinstance(city_input, (tuple, list)) and len(city_input) == 2:
        try:
            return float(city_input[0]), float(city_input[1]), f"{city_input[0]},{city_input[1]}"
        except (TypeError, ValueError):
            return None, None, None
    if isinstance(city_input, str):
        city_input = city_input.strip()
        if not city_input:
            return None, None, None
        # 直接经纬度字符串："22.78,100.98" 或 "22.78, 100.98"
        if "," in city_input:
            parts = [p.strip() for p in city_input.split(",")]
            if len(parts) == 2:
                try:
                    lat = float(parts[0])
                    lon = float(parts[1])
                    return lat, lon, f"{lat},{lon}"
                except ValueError:
                    pass
        # 城市名精确匹配
        if city_input in CITY_COORDS:
            lat, lon = CITY_COORDS[city_input]
            return lat, lon, city_input
        # 城市名模糊匹配（去掉"市/州/自治州/特别行政区"等后缀）
        stripped = city_input
        for suffix in ("特别行政区", "自治州", "地区", "市", "州", "县", "区"):
            if stripped.endswith(suffix) and len(stripped) > len(suffix):
                candidate = stripped[: -len(suffix)]
                if candidate in CITY_COORDS:
                    lat, lon = CITY_COORDS[candidate]
                    return lat, lon, candidate
        # 包含匹配（如用户输入"美国纽约"匹配到"纽约"）
        for name, coords in CITY_COORDS.items():
            if name in city_input or city_input in name:
                return coords[0], coords[1], name
        return None, None, None
    return None, None, None


# 中国大陆/港澳台全境法定报时统一使用北京时间（UTC+8），
# 即使地理经度落在乌鲁木齐等实际时区（如 Asia/Urumqi=UTC+6）范围内，
# 出生证明/户口登记上的钟表时刻仍是北京时间。
# 经纬度范围框（宽松包含中国全境+港澳台，用于判断是否应强制UTC+8）：
_CHINA_BBOX = (17.0, 55.0, 72.0, 135.5)  # (lat_min, lat_max, lon_min, lon_max)


def _is_china_region(lat, lon):
    lat_min, lat_max, lon_min, lon_max = _CHINA_BBOX
    return lat_min <= lat <= lat_max and lon_min <= lon <= lon_max


# 中国大陆 1986–1991 年实行夏令时（UTC+9）。出生证明记录的是当时的钟表时间，
# 因此这些区间内必须按 UTC+9 换算，否则真太阳时、时柱和上升星座都会偏 1 小时。
# 区间为当地钟表时间 [开始, 结束)：开始日 02:00 拨快到 03:00，结束日 02:00(夏令) 拨回 01:00。
_CN_DST_PERIODS = (
    ((1986, 5, 4), (1986, 9, 14)),
    ((1987, 4, 12), (1987, 9, 13)),
    ((1988, 4, 17), (1988, 9, 11)),
    ((1989, 4, 16), (1989, 9, 17)),
    ((1990, 4, 15), (1990, 9, 16)),
    ((1991, 4, 14), (1991, 9, 15)),
)
_CN_LOCAL_ZONES = {"Asia/Shanghai", "Asia/Hong_Kong", "Asia/Macau", "Asia/Taipei"}
# timezonefinder 对中国大陆可能返回的地理时区：法定报时仍为北京时间
_CN_MAINLAND_GEO_ZONES = {"Asia/Shanghai", "Asia/Urumqi", "Asia/Kashgar", "Asia/Chongqing",
                          "Asia/Chungking", "Asia/Harbin", "PRC"}


def _cn_builtin_dst(year, month, day, hour, minute):
    clock = (year, month, day, hour, minute)
    for start, end in _CN_DST_PERIODS:
        if (*start, 2, 0) <= clock < (*end, 2, 0):
            return True
    return False


def _china_offset_hours(lat, lon, year, month, day, hour, minute):
    """中国境内统一按法定时区，但保留各地历史夏令时。

    新疆、西藏等地理时区不同的地区仍按北京时间登记；港澳台使用各自的
    IANA 时区（标准时同为 UTC+8，但夏令时历史不同）。
    """
    zone, estimated = None, False
    if _TF_INSTANCE is not None:
        try:
            found = _TF_INSTANCE.timezone_at(lat=lat, lng=lon)
        except Exception:
            found = None
        if found in _CN_LOCAL_ZONES:
            zone = found
        elif found in _CN_MAINLAND_GEO_ZONES:
            zone = "Asia/Shanghai"
        elif found:
            # 矩形框内的邻国（首尔、福冈、河内、德里、阿拉木图等）：交给通用时区逻辑
            return None
    if zone is None:
        # timezonefinder 不可用：按港澳台陆地范围近似判断，避免把港澳台套用大陆夏令时
        zone, estimated = _cn_zone_by_bbox(lat, lon), True
    if _pytz is not None:
        try:
            localized = _pytz.timezone(zone).localize(
                datetime.datetime(year, month, day, hour, minute), is_dst=None)
            return localized.utcoffset().total_seconds() / 3600.0, zone, estimated
        except (_pytz.exceptions.AmbiguousTimeError, _pytz.exceptions.NonExistentTimeError):
            localized = _pytz.timezone(zone).localize(
                datetime.datetime(year, month, day, hour, minute), is_dst=False)
            return localized.utcoffset().total_seconds() / 3600.0, zone + "（夏令时切换时刻，按标准时处理）", estimated
        except Exception:
            pass
    if zone == "Asia/Shanghai":
        return (9.0 if _cn_builtin_dst(year, month, day, hour, minute) else 8.0), zone, estimated
    # 港澳台自 1980 年起不再实行夏令时；更早年份缺少历史表时只能按标准时估算
    return 8.0, zone, estimated or year < 1980


# 港澳台近似陆地范围（仅在 timezonefinder 不可用时使用）
_CN_ZONE_BOXES = (
    ("Asia/Macau", 22.10, 22.22, 113.52, 113.61),
    ("Asia/Hong_Kong", 22.13, 22.57, 113.83, 114.45),
    ("Asia/Taipei", 21.85, 25.35, 119.95, 122.10),   # 台湾本岛
    ("Asia/Taipei", 23.10, 23.85, 119.30, 119.75),   # 澎湖
    ("Asia/Taipei", 24.35, 24.55, 118.20, 118.50),   # 金门
)


def _cn_zone_by_bbox(lat, lon):
    for zone, lat_min, lat_max, lon_min, lon_max in _CN_ZONE_BOXES:
        if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
            return zone
    return "Asia/Shanghai"


def get_timezone_offset_hours(lat, lon, year=2000, month=1, day=1, hour=12, minute=0):
    """
    根据经纬度+日期，离线查询当地标准时区相对UTC的偏移小时数。
    使用 timezonefinder 定位 IANA 时区名，再用 pytz 结合具体日期计算偏移
    （自动处理历史时区变更/夏令时；出生地在推荐使用出生当天日期计算）。
    若两个库都不可用，回退到经度粗略估算（每15°=1小时，不校正夏令时/历史时区）。

    特殊规则：中国大陆全境（包括新疆、西藏等地理时区非UTC+8的地区）法定报时统一使用
    北京时间——用户提供的出生时刻钟表数字就是按北京时间记录的，因此不采用
    timezonefinder 给出的地理时区（如 Asia/Urumqi），并保留 1986–1991 年夏令时；
    港澳台使用各自 IANA 时区。中国矩形框内的邻国按其实际时区处理。

    返回: (偏移小时数, 时区名或None, 是否为估算值)
    """
    if _is_china_region(lat, lon):
        cn = _china_offset_hours(lat, lon, year, month, day, hour, minute)
        if cn is not None:
            return cn

    if _TF_INSTANCE is not None and _pytz is not None:
        try:
            tz_name = _TF_INSTANCE.timezone_at(lat=lat, lng=lon)
            if tz_name:
                tz = _pytz.timezone(tz_name)
                naive_dt = datetime.datetime(year, month, day, hour, minute)
                localized = tz.localize(naive_dt)
                offset_hours = localized.utcoffset().total_seconds() / 3600.0
                return offset_hours, tz_name, False
        except Exception:
            pass
    # 回退：经度粗略估算标准时区（不含夏令时/历史校正）
    offset_hours = round(lon / 15.0)
    return offset_hours, None, True


def calc_true_solar_time(year, month, day, hour, minute, lat, lon_deg,
                          input_is_beijing_time=True, tz_offset_hours=None):
    """
    计算真太阳时（Apparent Solar Time）校正。

    真太阳时 = 标准时间 + 经度时差（出生地经度与所在时区中央经线之差）+ 均时差（地球轨道偏心率与地轴倾角导致的修正）

    参数：
      input_is_beijing_time: True 表示输入的 hour/minute 是北京时间（旧接口兼容，默认行为不变）；
                              False 且提供 tz_offset_hours 时，表示输入已是出生地当地标准时间。
      tz_offset_hours: 出生地标准时区相对UTC的偏移（小时）。若为None，自动通过经纬度查询。

    返回字典：
      {
        "true_solar_hour": 真太阳时的小时(浮点),
        "true_solar_time_str": "HH:MM" 格式,
        "longitude_correction_min": 经度时差校正(分钟),
        "equation_of_time_min": 均时差校正(分钟),
        "total_correction_min": 总校正(分钟),
        "tz_offset_hours": 使用的标准时区偏移,
        "tz_name": 时区名(若可查得),
        "tz_is_estimated": 时区偏移是否为粗略估算,
      }
    """
    if tz_offset_hours is None:
        tz_offset_hours, tz_name, tz_estimated = get_timezone_offset_hours(
            lat, lon_deg, year, month, day, hour, minute
        )
    else:
        tz_name, tz_estimated = None, False

    # 标准时区中央经线
    central_meridian = tz_offset_hours * 15.0

    # 经度时差：出生地经度相对时区中央经线每偏移1度，时间偏移4分钟（东多西少）
    longitude_correction_min = (lon_deg - central_meridian) * 4.0

    # 均时差方程（Equation of Time，Meeus近似公式，单位：分钟）
    hour_float = hour + minute / 60.0
    if input_is_beijing_time:
        # 输入是北京时间，先换算到UT，再换算到当地标准时间，用于日序计算（对EoT影响极小，用当天日期即可）
        pass
    jd = gregorian_to_jd(year, month, day, 12, 0)  # 用正午即可，EoT全天变化很小
    n = jd - 2451545.0
    L = (280.460 + 0.9856474 * n) % 360
    g = math.radians((357.528 + 0.9856003 * n) % 360)
    lambda_sun = math.radians((L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360)
    eps = math.radians(23.439 - 0.0000004 * n)
    y = math.tan(eps / 2) ** 2
    L_r = math.radians(L)
    eot_rad = (y * math.sin(2 * L_r)
               - 2 * 0.0167 * math.sin(g)
               + 4 * 0.0167 * y * math.sin(g) * math.cos(2 * L_r)
               - 0.5 * y * y * math.sin(4 * L_r)
               - 1.25 * 0.0167 * 0.0167 * math.sin(2 * g))
    equation_of_time_min = math.degrees(eot_rad) * 4.0  # 转换为分钟

    total_correction_min = longitude_correction_min + equation_of_time_min
    true_solar_hour = hour_float + total_correction_min / 60.0

    # 换算为 HH:MM（可能跨日，仅用于展示，不做跨日翻转以免误导）
    ts_h = int(true_solar_hour) % 24
    ts_m = int(round((true_solar_hour - math.floor(true_solar_hour)) * 60))
    if ts_m == 60:
        ts_m = 0
        ts_h = (ts_h + 1) % 24

    return {
        "true_solar_hour": round(true_solar_hour, 4),
        "true_solar_time_str": f"{ts_h:02d}:{ts_m:02d}",
        "longitude_correction_min": round(longitude_correction_min, 2),
        "equation_of_time_min": round(equation_of_time_min, 2),
        "total_correction_min": round(total_correction_min, 2),
        "tz_offset_hours": tz_offset_hours,
        "tz_name": tz_name,
        "tz_is_estimated": tz_estimated,
    }


def calc_ascendant(year, month, day, hour, minute, lat, lon_deg, tz_offset_hours=None):
    """
    计算上升星座（Ascendant）。
    基于出生地本地恒星时（Local Sidereal Time）与黄道交点。
    使用整宫制（Whole Sign Houses）。

    lat: 出生地纬度（北纬为正）
    lon_deg: 出生地东经（东经为正）
    hour/minute: 出生地当地标准时间（钟表时间，非真太阳时）
    tz_offset_hours: 出生地标准时区相对UTC的偏移小时数。若为None，自动通过经纬度离线查询
                     （若查询失败则回退为北京时间UTC+8假设，保持向后兼容）。
    返回: (上升星座名, 上升黄经度数, 是否边界附近)
    """
    if tz_offset_hours is None:
        tz_offset_hours, _tz_name, _est = get_timezone_offset_hours(
            lat, lon_deg, year, month, day, hour, minute
        )

    jd = gregorian_to_jd(year, month, day, hour, minute)
    jd_ut = jd - tz_offset_hours / 24.0  # 出生地标准时间→UT

    # 格林尼治恒星时（度）
    T = (jd_ut - 2451545.0) / 36525.0
    theta0 = 280.46061837 + 360.98564736629 * (jd_ut - 2451545.0) \
             + 0.000387933 * T * T - T * T * T / 38710000.0
    theta0 = theta0 % 360

    # 本地恒星时（加经度）
    lst = (theta0 + lon_deg) % 360

    # 黄道斜角（obliquity of ecliptic）
    eps = 23.439291111 - 0.013004167 * T - 0.0000001639 * T * T + 0.0000005036 * T * T * T
    eps_r = math.radians(eps)
    lat_r = math.radians(lat)
    lst_r = math.radians(lst)

    # 上升点黄经（Ascendant longitude）
    asc_lon = math.degrees(math.atan2(
        math.cos(lst_r),
        -(math.sin(lst_r) * math.cos(eps_r) + math.tan(lat_r) * math.sin(eps_r))
    )) % 360

    sign_idx = int(asc_lon // 30) % 12
    degree_in_sign = asc_lon % 30
    near_boundary = degree_in_sign < 2.0 or degree_in_sign > 28.0
    sign_name = ZODIAC_ORDER[sign_idx]
    return sign_name, round(asc_lon, 2), near_boundary


def get_ascendant_by_city(year, month, day, hour, minute, city):
    """
    通过城市名（或"纬度,经度"字符串）查经纬度，计算上升星座。
    支持全球任意城市：内置库精确匹配 → 模糊匹配 → 经纬度直接输入。
    返回 (None, None, None) 如果无法解析出生地。
    """
    lat, lon_deg, resolved_name = parse_city_or_coords(city)
    if lat is None:
        return None, None, None
    tz_offset_hours, _tz_name, _est = get_timezone_offset_hours(
        lat, lon_deg, year, month, day, hour, minute
    )
    return calc_ascendant(year, month, day, hour, minute, lat, lon_deg, tz_offset_hours)


def get_ascendant_full(year, month, day, hour, minute, city):
    """
    完整版上升星座计算：返回上升星座 + 真太阳时校正详情 + 时区信息。
    用于报告中同时展示上升星座结果和真太阳时校正过程。

    返回字典，含 sign / longitude / near_boundary / resolved_city /
    lat / lon / true_solar_time / tz_name / tz_is_estimated，
    若城市无法解析则返回 {"error": "..."}
    """
    lat, lon_deg, resolved_name = parse_city_or_coords(city)
    if lat is None:
        return {"error": f"城市「{city}」无法识别，且不是合法的「纬度,经度」格式"}

    tz_offset_hours, tz_name, tz_estimated = get_timezone_offset_hours(
        lat, lon_deg, year, month, day, hour, minute
    )
    sign, asc_lon, near_boundary = calc_ascendant(year, month, day, hour, minute, lat, lon_deg, tz_offset_hours)
    tst = calc_true_solar_time(year, month, day, hour, minute, lat, lon_deg, tz_offset_hours=tz_offset_hours)

    return {
        "sign": sign,
        "longitude": asc_lon,
        "near_boundary": near_boundary,
        "resolved_city": resolved_name,
        "lat": lat,
        "lon": lon_deg,
        "true_solar_time": tst,
        "tz_name": tz_name,
        "tz_is_estimated": tz_estimated,
    }


# ============================================================
# P1-B: 紫微斗数 —— 完整安星（14主星 + 辅星 + 四化 + 大限）
# ============================================================

# 14颗主星名称
ZIWEI_STARS = ["紫微", "天机", "太阳", "武曲", "天同", "廉贞",
               "天府", "太阴", "贪狼", "巨门", "天相", "天梁", "七杀", "破军"]

# 紫微星安星表
# 格式：{五行局数: {余数: (宫位地支索引的偏移规律)}}
# 算法：农历日 ÷ 局数，得商q和余数r
#       先从寅宫(idx=2)顺数q*局数步，再按余数查偏移
# 实际采用更直接的查表法：给定五行局和农历生日，查紫微所在宫位（相对子宫的地支索引）
# 此表基于《紫微斗数全书》安紫微法：
#   水二局：1→申，2→子
#   木三局：1→亥，2→卯，3→未（循环）
#   金四局：1→寅，2→午，3→戌，4→（进位）
#   土五局：1→丑，2→巳，3→酉，4→（进位），5→（进位）
#   火六局：1→子，2→辰，3→申，4→子（重），5→辰（重），6→（进位）
# 完整实现如下：

# 六十甲子纳音（每两组共一音），用于推导紫微五行局
LIU_SHI_JIA_ZI_NA_YIN = [
    "海中金", "炉中火", "大林木", "路旁土", "剑锋金", "山头火",
    "涧下水", "城头土", "白蜡金", "杨柳木", "泉中水", "屋上土",
    "霹雳火", "松柏木", "长流水", "沙中金", "山下火", "平地木",
    "壁上土", "金箔金", "覆灯火", "天河水", "大驿土", "钗钏金",
    "桑柘木", "大溪水", "沙中土", "天上火", "石榴木", "大海水",
]

_WUXING_TO_JU = {
    "金": ("金四局", 4), "木": ("木三局", 3), "水": ("水二局", 2),
    "火": ("火六局", 6), "土": ("土五局", 5),
}


def _build_wuxing_ju_map():
    """由六十甲子纳音生成 {(命宫天干, 命宫地支): (局名, 局数)}。"""
    out = {}
    for i in range(60):
        gan = TIAN_GAN[i % 10]
        zhi = DI_ZHI[i % 12]
        out[(gan, zhi)] = _WUXING_TO_JU[LIU_SHI_JIA_ZI_NA_YIN[i // 2][-1]]
    return out


def _get_ziwei_zhi_idx(lunar_day, wuxing_ju_num):
    """
    安紫微星：返回紫微星所在宫位的地支索引（0=子，...，11=亥）。

    《紫微斗数全书》起紫微星诀：
        「六五四三二，酉午亥辰丑，局数除日数，商数宫前走，
          若见数无余，便要起虎口，日数小于局，径直宫中守。」

    算法（含关键的「奇减偶加」补数规则）：
      1. 取最小非负补数 k，使 (生日 + k) 能被局数整除；商 q = (生日+k)/局数。
      2. 自寅宫（idx=2）起，顺数 q-1 宫得基准宫。
      3. 补数 k 为偶数则自基准宫顺行 k 宫；k 为奇数则逆行 k 宫。

    校验（与权威安星表及典籍例题一致）：
      27 日木三局→戌、13 日火六局→亥、6 日土五局→未、
      22 日木三局→亥、27 日金四局→未；初一：水二局丑／木三局辰／
      金四局亥／土五局午／火六局酉。
    """
    if wuxing_ju_num <= 0:
        return 2
    k = (wuxing_ju_num - lunar_day % wuxing_ju_num) % wuxing_ju_num
    q = (lunar_day + k) // wuxing_ju_num
    base = 2 + (q - 1)  # 自寅宫顺数 q-1 宫
    step = k if k % 2 == 0 else -k  # 偶数顺行，奇数逆行
    return (base + step) % 12


def _place_ziwei_system(ziwei_idx):
    """
    安紫微系主星：以紫微所在宫为基点，顺/逆布其余各星。
    返回 {星名: 地支索引} 字典。
    安星诀：「紫微天机逆行旁，隔一阳武天同当，又隔二位遇廉贞，空三复见紫微郎。」
    即自紫微宫起一律**逆行**：退 1 天机，隔一宫（退 3）太阳，续退武曲、天同，
    再隔二宫（自天同退 3，合计退 8）廉贞，空三宫复归紫微。
    典籍例：紫微在寅 → 天机丑、太阳亥、武曲戌、天同酉、廉贞午。
    """
    result = {}
    offsets = {
        "紫微": 0,
        "天机": -1,
        "太阳": -3,
        "武曲": -4,
        "天同": -5,
        "廉贞": -8,
    }
    for star, off in offsets.items():
        result[star] = (ziwei_idx + off) % 12
    return result


def _place_tianfu_system(ziwei_idx):
    """
    安天府系主星。

    安天府星诀：「局定日数逆布紫，斜对天府顺流行，唯有寅申同一位，其余丑卯互安星。」
    紫微与天府以寅—申轴对称，故 天府 = (4 - 紫微索引) % 12。
    校验：紫微子→天府辰、紫微亥→天府巳、紫微丑→天府卯、寅申两宫紫府同宫。

    天府系顺行：天府(0)、太阴(+1)、贪狼(+2)、巨门(+3)、天相(+4)、天梁(+5)、七杀(+6)、破军(+10)
    （「天府太阴与贪狼，巨门天相及天梁，七杀空三破军位」）
    """
    tianfu_idx = (4 - ziwei_idx) % 12
    result = {}
    offsets = {
        "天府": 0,
        "太阴": 1,
        "贪狼": 2,
        "巨门": 3,
        "天相": 4,
        "天梁": 5,
        "七杀": 6,
        "破军": 10,
    }
    for star, off in offsets.items():
        result[star] = (tianfu_idx + off) % 12
    return result


def _place_auxiliary_stars(year_gan, year_zhi, lunar_month, lunar_day, hour_float, gender):
    """
    安常用辅星：基于出生年干支/月/日/时。
    返回 {星名: 地支索引} 字典。
    """
    result = {}
    year_zhi_idx = DI_ZHI.index(year_zhi)
    hour_idx = get_shichen(hour_float)
    year_gan_idx = TIAN_GAN.index(year_gan)

    # 安文昌文曲诀：「文昌戌上起子时，逆至生时是贵乡；
    #                 文曲辰宫起子时，顺到生时是本乡。」
    # 二星均以**时支**起（非年支）。
    result["文昌"] = (10 - hour_idx) % 12   # 戌=10，逆行
    result["文曲"] = (4 + hour_idx) % 12    # 辰=4，顺行

    # 安左辅右弼诀：「左辅正月起辰宫，顺逢生月是贵方；
    #                 右弼正月宫寻戌，逆至生月便调停。」
    result["左辅"] = (4 + (lunar_month - 1)) % 12    # 辰=4，顺行
    result["右弼"] = (10 - (lunar_month - 1)) % 12   # 戌=10，逆行

    # 天魁：由年干决定，甲戊庚→丑，乙己→子，丙丁→亥，辛→午，壬癸→卯
    _kui_map = {
        "甲": 1, "戊": 1, "庚": 1,  # 丑=1
        "乙": 0, "己": 0,            # 子=0
        "丙": 11, "丁": 11,          # 亥=11
        "辛": 6,                     # 午=6
        "壬": 3, "癸": 3,            # 卯=3
    }
    result["天魁"] = _kui_map.get(year_gan, 0)

    # 天钺：甲戊庚→未，乙己→申，丙丁→酉，辛→寅，壬癸→巳
    _yue_map = {
        "甲": 7, "戊": 7, "庚": 7,  # 未=7
        "乙": 8, "己": 8,            # 申=8
        "丙": 9, "丁": 9,            # 酉=9
        "辛": 2,                     # 寅=2
        "壬": 5, "癸": 5,            # 巳=5
    }
    result["天钺"] = _yue_map.get(year_gan, 0)

    # 禄存：甲→寅，乙→卯，丙戊→巳，丁己→午，庚→申，辛→酉，壬→亥，癸→子
    _lvcun_map = {
        "甲": 2, "乙": 3, "丙": 5, "丁": 6,
        "戊": 5, "己": 6, "庚": 8, "辛": 9,
        "壬": 11, "癸": 0,
    }
    result["禄存"] = _lvcun_map.get(year_gan, 0)

    # 擎羊：禄存顺数1位（与禄存相差1）
    result["擎羊"] = (_lvcun_map.get(year_gan, 0) + 1) % 12

    # 陀罗：禄存逆数1位
    result["陀罗"] = (_lvcun_map.get(year_gan, 0) - 1) % 12

    # 火星：依年支起宫+时支推算
    # 寅午戌→丑，申子辰→寅，巳酉丑→卯，亥卯未→酉
    _huoxing_base = {
        "寅": 1, "午": 1, "戌": 1,
        "申": 2, "子": 2, "辰": 2,
        "巳": 3, "酉": 3, "丑": 3,
        "亥": 9, "卯": 9, "未": 9,
    }
    base = _huoxing_base.get(year_zhi, 2)
    result["火星"] = (base + hour_idx) % 12

    # 铃星：同诀下句——「申子辰人寅**戌**扬，寅午戌人丑**卯**方，
    #             巳酉丑人卯**戌**位，亥卯未人酉**戌**房。」
    _lingxing_base = {
        "寅": 3, "午": 3, "戌": 3,    # 卯
        "申": 10, "子": 10, "辰": 10,  # 戌
        "巳": 10, "酉": 10, "丑": 10,  # 戌
        "亥": 10, "卯": 10, "未": 10,  # 戌
    }
    base2 = _lingxing_base.get(year_zhi, 10)
    result["铃星"] = (base2 + hour_idx) % 12

    # 天马：寅午戌在申、申子辰在寅、巳酉丑在亥、亥卯未在巳。
    # 该规则与 iztro 2.5.1 的可复现排盘结果交叉核对。
    _tianma_map = {
        "寅": 8, "午": 8, "戌": 8,
        "申": 2, "子": 2, "辰": 2,
        "巳": 11, "酉": 11, "丑": 11,
        "亥": 5, "卯": 5, "未": 5,
    }
    result["天马"] = _tianma_map[year_zhi]

    return result


# 四化表（禄权科忌）
SI_HUA = {
    "甲": {"化禄": "廉贞", "化权": "破军", "化科": "武曲", "化忌": "太阳"},
    "乙": {"化禄": "天机", "化权": "天梁", "化科": "紫微", "化忌": "太阴"},
    "丙": {"化禄": "天同", "化权": "天机", "化科": "文昌", "化忌": "廉贞"},
    "丁": {"化禄": "太阴", "化权": "天同", "化科": "天机", "化忌": "巨门"},
    "戊": {"化禄": "贪狼", "化权": "太阴", "化科": "右弼", "化忌": "天机"},
    "己": {"化禄": "武曲", "化权": "贪狼", "化科": "天梁", "化忌": "文曲"},
    "庚": {"化禄": "太阳", "化权": "武曲", "化科": "太阴", "化忌": "天同"},
    "辛": {"化禄": "巨门", "化权": "太阳", "化科": "文曲", "化忌": "文昌"},
    "壬": {"化禄": "天梁", "化权": "紫微", "化科": "左辅", "化忌": "武曲"},
    "癸": {"化禄": "破军", "化权": "巨门", "化科": "太阴", "化忌": "贪狼"},
}

# 主星性格/宫位解读（简版）
STAR_PERSONALITY = {
    "紫微": {"性格": "领袖气质、威严尊贵，有统御欲，重视地位与权威", "适合": "管理、政界、高端决策", "能量": "中性"},
    "天机": {"性格": "智谋多变、思维灵活，善于谋划，喜欢研究", "适合": "策划、研究、科技", "能量": "中性"},
    "太阳": {"性格": "热情慷慨、博爱外向，喜欢发光发热，重名誉", "适合": "公关、教育、政治", "能量": "阳"},
    "武曲": {"性格": "刚毅果断、务实重财，意志坚定，不善言辞但行动力强", "适合": "金融、军事、实业", "能量": "阳"},
    "天同": {"性格": "温和随和、享乐主义，追求平静生活，福气厚重", "适合": "服务业、艺术、福利", "能量": "阴"},
    "廉贞": {"性格": "多才多艺、个性强烈，有桃花，冲劲足但感情复杂", "适合": "艺术、外交、娱乐", "能量": "阴"},
    "天府": {"性格": "保守稳重、聚财能力强，注重物质积累，德望高", "适合": "财务、储蓄、管理", "能量": "中性"},
    "太阴": {"性格": "细腻敏感、直觉强，阴柔内敛，对家庭极重视", "适合": "文学、艺术、房产", "能量": "阴"},
    "贪狼": {"性格": "多欲多才、桃花旺，善于交际，喜欢享受和追求", "适合": "公关、娱乐、销售", "能量": "中性"},
    "巨门": {"性格": "口才出众、分析力强，善于挑剔和辩论，口舌是非多", "适合": "律师、媒体、教育", "能量": "阴"},
    "天相": {"性格": "仁慈宽厚、协调能力强，善于辅佐，重规则", "适合": "行政、人事、法律", "能量": "中性"},
    "天梁": {"性格": "正直老成、爱管闲事，有宗教缘，精于化解危机", "适合": "医疗、宗教、调解", "能量": "阳"},
    "七杀": {"性格": "霸气刚烈、独立自主，冲劲强但孤独感重，变动多", "适合": "军事、竞技、创业", "能量": "阳"},
    "破军": {"性格": "改革破旧、大起大落，不循常规，开创力极强但耗损大", "适合": "改革、创新、冒险事业", "能量": "阳"},
}

# 十二宫位解读（简版）
GONG_MEANING = {
    "命宫": "主性格、气质、人生总体格局",
    "兄弟宫": "主手足关系、朋友缘分、合伙关系",
    "夫妻宫": "主感情、婚姻、伴侣特质",
    "子女宫": "主子女缘、创造力、部属关系",
    "财帛宫": "主赚钱能力、财运、理财方式",
    "疾厄宫": "主健康、身体弱点、意外",
    "迁移宫": "主出行、外出运、人际贵人",
    "交友宫": "主朋友、合伙人质量、社交圈",
    "官禄宫": "主事业、工作环境、仕途",
    "田宅宫": "主房产、家庭环境、祖业",
    "福德宫": "主内心世界、精神享受、福气厚薄",
    "父母宫": "主父母缘、长辈关系、文件官司",
}

# 常见紫微格局（自动识别）
def identify_ziwei_patterns(star_map, ming_gong_idx, gong_names):
    """
    自动识别10个常见紫微格局。
    star_map: {星名: 地支索引}
    ming_gong_idx: 命宫地支索引
    gong_names: 宫位名 → 地支索引 映射
    返回识别到的格局列表 [(格局名, 描述)]
    """
    patterns = []

    # 反查：地支索引 → 落在哪个宫位
    idx_to_gong = {v: k for k, v in gong_names.items()}

    def star_in_gong(star, gong):
        """判断某星是否在某宫"""
        if star not in star_map:
            return False
        star_idx = star_map[star]
        target_idx = gong_names.get(gong)
        return star_idx == target_idx

    def stars_same_gong(star1, star2):
        """两星是否同宫"""
        if star1 not in star_map or star2 not in star_map:
            return False
        return star_map[star1] == star_map[star2]

    # 1. 紫府同宫
    if stars_same_gong("紫微", "天府"):
        patterns.append(("紫府同宫", "权贵之格，领导力天赋极强，一生有地位，贵人多，适合管理与仕途"))

    # 2. 日月并明（太阳在卯/辰，太阴在酉/戌，各居旺地）
    sun_idx = star_map.get("太阳", -1)
    moon_idx = star_map.get("太阴", -1)
    if sun_idx in [3, 4] and moon_idx in [9, 10]:
        patterns.append(("日月并明", "太阳太阴各居旺位，光明之格，贵显一方，文名远播"))

    # 3. 武曲守命（武曲在命宫）
    if star_in_gong("武曲", "命宫"):
        patterns.append(("武曲守命", "刚毅果断，实干型领袖，财运旺盛，靠实力建功立业"))

    # 4. 廉贞·天府（同宫）
    if stars_same_gong("廉贞", "天府"):
        patterns.append(("廉府同宫", "才华与资产兼备，多才多艺且聚财，但感情较复杂"))

    # 5. 七杀·破军（同宫或对宫）
    qisha_idx = star_map.get("七杀", -1)
    pojun_idx = star_map.get("破军", -1)
    if qisha_idx >= 0 and pojun_idx >= 0:
        if abs(qisha_idx - pojun_idx) in [0, 6]:
            patterns.append(("杀破狼格", "七杀/破军/贪狼三方会照，开创型命格，大起大落，适合创业变革，非守成之人"))

    # 6. 贪狼在命（桃花格）
    if star_in_gong("贪狼", "命宫"):
        patterns.append(("贪狼守命", "桃花旺盛，多才多艺，社交能力强，但感情复杂，需防耽于享乐"))

    # 7. 天机·太阴同守
    if stars_same_gong("天机", "太阴"):
        patterns.append(("机月同梁格", "天机太阴同宫，才智过人，敏感细腻，适合谋略与辅佐，善于在体制内发展"))

    # 8. 巨门守命（口才格）
    if star_in_gong("巨门", "命宫"):
        patterns.append(("巨门守命", "口才出众，善于分析辩论，宜从事言论、法律、教育，口舌是非需注意"))

    # 9. 太阳守命（男命吉，女命慎）
    if star_in_gong("太阳", "命宫"):
        patterns.append(("太阳守命", "热情博爱，喜欢发光，名声显赫；男命贵显，女命则需注意劳碌"))

    # 10. 紫微守命
    if star_in_gong("紫微", "命宫"):
        patterns.append(("紫微守命", "天生领袖，威严尊贵，有统御之命，但要防孤高和固执"))

    return patterns


def calc_ziwei_full(year_gan, year_zhi, lunar_month, lunar_day, hour, gender, ming_gong_idx=None):
    """
    P1-B: 完整紫微斗数排盘。
    包含：命宫/身宫、14主星安星、12颗常用辅星、四化飞星、大限序列、格局识别。

    已知流派分歧（均为有意选择，非缺陷）：
      1. 晚子时（23:00–24:00）：本实现按**当日**取 lunar_day；
         iztro 等实现则进位次日。400 盘交叉验证中仅此一项不同。
      2. 年柱换年：本实现与八字共用**立春**换年；部分斗数流派按正月初一。
      3. 庚干化科取太阴（亦有取天府/天同者）；子宫身主取铃星（多数流派作火星）。

    安星准确性：命宫/身宫/五行局/11 辅星 与 iztro 在 392 盘上 100% 一致；
    14 主星除晚子时流派差异外亦 100% 一致。
    """
    # —— 基础宫位计算 ——
    month_gong = (DI_ZHI.index("寅") + lunar_month - 1) % 12
    hour_idx = get_shichen(hour)
    if ming_gong_idx is None:
        ming_gong_idx = (month_gong - hour_idx) % 12
    shen_gong_idx = (month_gong + hour_idx) % 12
    ming_gong = DI_ZHI[ming_gong_idx]
    shen_gong = DI_ZHI[shen_gong_idx]

    # 十二宫位排布（命宫起逆排）
    twelve_gong_names = ["命宫", "兄弟宫", "夫妻宫", "子女宫", "财帛宫", "疾厄宫",
                         "迁移宫", "交友宫", "官禄宫", "田宅宫", "福德宫", "父母宫"]
    gong_map = {}   # 宫位名 → 地支
    gong_idx_map = {}  # 宫位名 → 地支索引
    for i, gn in enumerate(twelve_gong_names):
        gong_zhi_idx = (ming_gong_idx - i) % 12
        gong_map[gn] = DI_ZHI[gong_zhi_idx]
        gong_idx_map[gn] = gong_zhi_idx

    # 命宫天干（五虎遁）
    year_gan_idx = TIAN_GAN.index(year_gan)
    yin_start = {0: 2, 1: 4, 2: 6, 3: 8, 4: 0, 5: 2, 6: 4, 7: 6, 8: 8, 9: 0}
    start = yin_start[year_gan_idx]
    ming_gan_idx = (start + (ming_gong_idx - 2) % 12) % 10
    ming_gan = TIAN_GAN[ming_gan_idx]

    # 五行局
    # 五行局 = 命宫干支的六十甲子纳音五行（金四/木三/水二/火六/土五）。
    # 由纳音序列程序化生成，避免手抄 60 组时出错。
    wu_xing_ju_map = _build_wuxing_ju_map()
    ju_info = wu_xing_ju_map.get((ming_gan, ming_gong), ("未知", 0))
    wu_xing_ju = ju_info[0]
    wuxing_ju_num = ju_info[1]

    # 命主/身主
    ming_zhu_map = {
        "子": "贪狼", "丑": "巨门", "寅": "禄存", "卯": "文曲",
        "辰": "廉贞", "巳": "武曲", "午": "破军", "未": "武曲",
        "申": "廉贞", "酉": "文曲", "戌": "禄存", "亥": "巨门"
    }
    shen_zhu_map = {
        "子": "铃星", "丑": "天相", "寅": "天梁", "卯": "天同",
        "辰": "文昌", "巳": "天机", "午": "火星", "未": "天相",
        "申": "天梁", "酉": "天同", "戌": "文昌", "亥": "天机"
    }
    ming_zhu = ming_zhu_map.get(ming_gong, "未知")
    shen_zhu = shen_zhu_map.get(year_zhi, "未知")

    # 大运方向
    year_yy = YIN_YANG_GAN[year_gan]
    if gender == "男":
        da_yun_forward = (year_yy == "阳")
    else:
        da_yun_forward = (year_yy == "阴")
    da_yun_direction = "顺行" if da_yun_forward else "逆行"

    # 身宫落在哪个宫位
    shen_in_gong = ""
    for gn, gz in gong_map.items():
        if gz == shen_gong:
            shen_in_gong = gn
            break

    # —— P1-B: 14主星安星 ——
    star_map = {}  # {星名: 地支索引}
    if wuxing_ju_num > 0:
        ziwei_idx = _get_ziwei_zhi_idx(lunar_day, wuxing_ju_num)
        ziwei_sys = _place_ziwei_system(ziwei_idx)
        tianfu_sys = _place_tianfu_system(ziwei_idx)
        star_map.update(ziwei_sys)
        star_map.update(tianfu_sys)
    else:
        ziwei_idx = 0

    # 辅星
    aux_stars = _place_auxiliary_stars(year_gan, year_zhi, lunar_month, lunar_day, hour, gender)
    star_map.update(aux_stars)

    # —— P2-B: 四化飞星 ——
    sihua = SI_HUA.get(year_gan, {})
    sihua_locations = {}
    for hua_type, star_name in sihua.items():
        if star_name in star_map:
            zhi_idx = star_map[star_name]
            zhi = DI_ZHI[zhi_idx]
            # 找到该地支对应的宫位
            gong_name = "未知宫"
            for gn, gz in gong_map.items():
                if gz == zhi:
                    gong_name = gn
                    break
            sihua_locations[hua_type] = {
                "星曜": star_name,
                "所在地支": zhi,
                "所在宫位": gong_name,
            }

    # 主星 → 宫位名称 映射
    star_to_gong = {}
    for star, sidx in star_map.items():
        zhi = DI_ZHI[sidx]
        for gn, gz in gong_map.items():
            if gz == zhi:
                star_to_gong[star] = gn
                break

    # 按宫位聚合星曜（用于输出表格）
    gong_stars = {gn: [] for gn in twelve_gong_names}
    for star, sidx in star_map.items():
        zhi = DI_ZHI[sidx]
        for gn, gz in gong_map.items():
            if gz == zhi:
                gong_stars[gn].append(star)
                break

    # 命宫主星及解读
    ming_gong_stars = gong_stars.get("命宫", [])
    ming_gong_reading = []
    for s in ming_gong_stars:
        if s in STAR_PERSONALITY:
            ming_gong_reading.append(f"{s}：{STAR_PERSONALITY[s]['性格']}")

    # 财帛宫/官禄宫主星
    cai_stars = gong_stars.get("财帛宫", [])
    guan_stars = gong_stars.get("官禄宫", [])

    # —— P2-B: 大限推算 ——
    da_yun_list = []
    if wuxing_ju_num > 0:
        start_age = wuxing_ju_num
        direction = 1 if da_yun_forward else -1
        for i in range(12):
            age_start = start_age + i * 10
            age_end = age_start + 9
            limit_gong_idx = (ming_gong_idx + direction * i) % 12
            limit_gong_zhi = DI_ZHI[limit_gong_idx]
            # 该大限宫位名
            limit_gong_name = ""
            for gn, gidx in gong_idx_map.items():
                if gidx == limit_gong_idx:
                    limit_gong_name = gn
                    break
            limit_stars = gong_stars.get(limit_gong_name, [])
            da_yun_list.append({
                "序号": i + 1,
                "年龄范围": f"{age_start}–{age_end}岁",
                "宫位": limit_gong_name,
                "地支": limit_gong_zhi,
                "主星": limit_stars,
            })

    # —— 格局识别 ——
    patterns = identify_ziwei_patterns(star_map, ming_gong_idx, gong_idx_map)

    return {
        "命宫": f"{ming_gan}{ming_gong}宫",
        "身宫": f"{shen_gong}宫（落在{shen_in_gong}）" if shen_in_gong else f"{shen_gong}宫",
        "五行局": wu_xing_ju,
        "五行局数": wuxing_ju_num,
        "命主": ming_zhu,
        "身主": shen_zhu,
        "大运方向": da_yun_direction,
        "十二宫": gong_map,
        "十二宫星曜": gong_stars,
        "十四主星落宫": {s: DI_ZHI[idx] for s, idx in star_map.items() if s in ZIWEI_STARS},
        "辅星落宫": {s: DI_ZHI[idx] for s, idx in star_map.items() if s not in ZIWEI_STARS},
        "四化飞星": sihua_locations,
        "大限序列": da_yun_list,
        "命宫主星": ming_gong_stars,
        "命宫解读": ming_gong_reading,
        "财帛宫主星": cai_stars,
        "官禄宫主星": guan_stars,
        "格局识别": patterns,
        "阴阳": f"年干{year_gan}为{year_yy}",
        "命宫地支索引": ming_gong_idx,
    }


# 保留旧版接口以向后兼容
def calc_ziwei(year_gan, year_zhi, lunar_month, lunar_day, hour, gender):
    """向后兼容接口，调用新版 calc_ziwei_full。"""
    return calc_ziwei_full(year_gan, year_zhi, lunar_month, lunar_day, hour, gender)


# ============================================================
# 三星组合解读
# ============================================================

def _zodiac_combo_reading(sun_sign, moon_sign, rising_sign=None):
    """
    生成太阳×月亮（×上升）的三星组合解读文字。
    """
    sun_elem = ZODIAC_INFO.get(sun_sign, {}).get("元素", "")
    moon_elem = ZODIAC_INFO.get(moon_sign, {}).get("元素", "")

    # 元素组合性质
    elem_combo = {
        ("火", "火"): "热情加倍，行动力极强，但容易冲动过头，需要水/土来接地",
        ("火", "土"): "冲劲配稳重，能开创也能守成，外热内稳型",
        ("火", "风"): "充满活力与想法，思维快速，表达热情，有时停不下来",
        ("火", "水"): "表面热情内心细腻，情绪反差大，感情世界复杂而深刻",
        ("土", "火"): "稳重外表下有冲劲，慢热但一旦决定就全力以赴",
        ("土", "土"): "务实到底，安全感极强，但可能过于保守，难以变通",
        ("土", "风"): "脚踏实地又思维活跃，能将想法落地，实干派中的聪明人",
        ("土", "水"): "稳定而感性，善于积累情感资产，对家庭极度重视",
        ("风", "火"): "思维飞速加行动力，创意无限，但注意力分散是挑战",
        ("风", "土"): "聪明头脑配务实心态，善于将理念转化为实际收益",
        ("风", "风"): "思维极其活跃，沟通能力超强，但容易分心和缺乏深度",
        ("风", "水"): "感性与理性交织，既有直觉又能分析，情感敏感度高",
        ("水", "火"): "感情深沉配冲动行事，内心汹涌外表平静，偶尔爆发",
        ("水", "土"): "情感稳定，记忆力强，善于维系长期关系，占有欲较重",
        ("水", "风"): "情绪通过言语和思考消化，直觉与理性并存，边界感模糊",
        ("水", "水"): "情感世界极深，直觉超群，共情能力强，但容易情绪淹没",
    }
    combo_key = (sun_elem, moon_elem)
    combo_desc = elem_combo.get(combo_key, "多元能量交织，需结合具体星座深入分析")

    sun_info = ZODIAC_INFO.get(sun_sign, {})
    moon_keywords = _MOON_SIGN_KEYWORDS.get(moon_sign, "")
    rising_desc = _RISING_SIGN_KEYWORDS.get(rising_sign, "") if rising_sign else ""

    lines = [
        f"**太阳×月亮元素组合（{sun_elem}×{moon_elem}）**：{combo_desc}",
        f"**太阳星座（{sun_sign}）** 决定外在行为方式：{sun_info.get('特质', '')}",
        f"**月亮星座（{moon_sign}）** 决定内在情绪底色：{moon_keywords}",
    ]
    if rising_sign:
        lines.append(f"**上升星座（{rising_sign}）** 决定他人眼中的第一印象：{rising_desc}")
        lines.append(
            f"**三星综合**：以{sun_sign}的方式行动、以{moon_sign}的方式感受、"
            f"以{rising_sign}的面貌示人，三者的张力构成你独特的内外反差。"
        )
    else:
        lines.append(
            f"**双星综合**：以{sun_sign}的方式行动、以{moon_sign}的方式感受，"
            f"两者的张力构成你内外世界的核心矛盾与动力。"
        )
    return "\n".join(lines)


# ============================================================
# 个人完整测算
# ============================================================

def analyze_person(member):
    name = member["name"]
    gender = member["gender"]
    solar_date = member["solar_date"]
    birth_time = member["birth_time"]
    bazi = list(member["bazi"]) if member.get("bazi") else [None, None, None, None]
    lunar = member.get("lunar", {})
    birth_city = member.get("birth_city", "")

    # 数据质量告警：任何因依赖缺失而降级的结果都要写进输出 JSON，
    # 避免调用方（Agent 或下游脚本）把降级值当成准确结果使用。
    warnings = []

    # 解析时间（birth_time 为出生地当地钟表时间）
    parts = birth_time.split(":")
    s_hour = int(parts[0])
    s_minute = int(parts[1])

    # 解析日期
    solar_parts = solar_date.split("-")
    s_year, s_month, s_day = int(solar_parts[0]), int(solar_parts[1]), int(solar_parts[2])
    clock_dt = datetime.datetime(s_year, s_month, s_day, s_hour, s_minute)

    # 出生地：birth_lat/birth_lon 优先（由 Agent 查得的区县级坐标），否则解析 birth_city
    if member.get("birth_lat") is not None and member.get("birth_lon") is not None:
        location_input = (member["birth_lat"], member["birth_lon"])
    else:
        location_input = birth_city or None

    # 西洋占星的天体位置必须把当地出生时间换算为 UT。城市缺失或无法
    # 解析时沿用中国用户历史默认值 UTC+8，并由上升星座模块给出城市告警。
    astro_tz_offset = 8.0
    astro_tz_name = None
    _lat = _lon = None
    if location_input:
        _lat, _lon, _resolved_city = parse_city_or_coords(location_input)
        if _lat is not None:
            astro_tz_offset, astro_tz_name, _tz_estimated = get_timezone_offset_hours(
                _lat, _lon, s_year, s_month, s_day, s_hour, s_minute
            )
    if astro_tz_name == "Asia/Shanghai" and astro_tz_offset == 9.0:
        warnings.append({
            "code": "CN_DST_APPLIED",
            "field": "birth_time",
            "severity": "low",
            "message": "出生时刻处于中国 1986–1991 年夏令时期间，birth_time 已按当时的夏令时钟表时间（UTC+9）换算。"
                       "若出生记录使用的是未拨快的北京标准时间，请将 birth_time 加 1 小时后重算（例如 08:10 → 09:10）。",
        })

    # 出生瞬间的北京时间：用于与节气时刻比较（年柱、月柱、起运）
    instant_bjt_dt = clock_dt - datetime.timedelta(hours=astro_tz_offset - 8.0)
    instant_bjt = (instant_bjt_dt.year, instant_bjt_dt.month, instant_bjt_dt.day,
                   instant_bjt_dt.hour, instant_bjt_dt.minute)

    # 排盘时钟：默认真太阳时（日柱、时柱、农历日、称骨时辰、紫微时辰）
    time_basis = member.get("time_basis", "true_solar")
    true_solar_calc = None
    if _lat is not None:
        true_solar_calc = calc_true_solar_time(
            s_year, s_month, s_day, s_hour, s_minute, _lat, _lon,
            tz_offset_hours=astro_tz_offset)
    if time_basis == "true_solar" and true_solar_calc is not None:
        pillar_dt = clock_dt + datetime.timedelta(minutes=true_solar_calc["total_correction_min"])
        pillar_basis = "true_solar"
    else:
        pillar_dt = clock_dt
        pillar_basis = "clock"
        if time_basis == "true_solar":
            warnings.append({
                "code": "TRUE_SOLAR_UNAVAILABLE",
                "field": "bazi",
                "severity": "high",
                "message": "缺少可解析的出生地坐标，时柱、紫微与称骨时辰暂按钟表时间排盘，"
                           "靠近时辰边界时可能错一个时辰。请查得出生地经纬度后以 birth_lat/birth_lon 重算。",
            })
    hour_float = pillar_dt.hour + pillar_dt.minute / 60.0 + pillar_dt.second / 3600.0
    shichen_idx = get_shichen(hour_float)
    shichen_start = (shichen_idx * 2 - 1) % 24
    pillar_time = {
        "basis": pillar_basis,
        "date": pillar_dt.strftime("%Y-%m-%d"),
        "time": pillar_dt.strftime("%H:%M"),
        "shichen": DI_ZHI[shichen_idx] + "时",
        # 距所在时辰起止的分钟数，用于判断时辰是否稳定
        "minutes_from_shichen_start": round(((hour_float - shichen_start) % 24) * 60, 1),
        "minutes_to_shichen_end": round((2 - (hour_float - shichen_start) % 24) * 60, 1),
        "instant_beijing_time": instant_bjt_dt.strftime("%Y-%m-%d %H:%M"),
        "clock_tz_offset_hours": astro_tz_offset,
    }

    # 公历转农历：按排盘时钟的日期（与日柱一致）；用户提供 lunar 时以用户为准
    p_year, p_month, p_day = pillar_dt.year, pillar_dt.month, pillar_dt.day
    if "month" in lunar and "day" in lunar:
        lunar_month = int(lunar["month"])
        lunar_day = int(lunar["day"])
    elif not LUNAR_LITE_AVAILABLE:
        lunar_month, lunar_day = solar_to_lunar(p_year, p_month, p_day)
        warnings.append({
            "code": "ZHDATE_MISSING",
            "field": "chenggu",
            "severity": "high",
            "message": "未安装 lunar-lite，农历退化为正月初一，称骨结果不可用。请 pip install lunar-lite 后重算。",
        })
    else:
        lunar_month, lunar_day = solar_to_lunar(p_year, p_month, p_day)

    # 自动计算完整四柱
    computed = calc_four_pillars_split(
        instant_bjt,
        (pillar_dt.year, pillar_dt.month, pillar_dt.day, pillar_dt.hour, pillar_dt.minute),
    )

    pillar_names = ["年柱", "月柱", "日柱", "时柱"]
    for i in range(4):
        if bazi[i] is None:
            bazi[i] = computed[i]
        elif bazi[i] != computed[i]:
            print(f"⚠️ {name}: 输入{pillar_names[i]}「{bazi[i]}」与计算结果「{computed[i]}」不一致，已自动修正", file=sys.stderr)
            bazi[i] = computed[i]

    year_gz = bazi[0]
    day_gz = bazi[2]
    day_gan = day_gz[0]
    sx_idx = DI_ZHI.index(year_gz[1])
    shengxiao = SHENG_XIAO[sx_idx]

    # 五行
    wx = analyze_wuxing(bazi)
    wx_canggan = analyze_wuxing_with_canggan(bazi)

    # 纳音
    nayins = [NA_YIN.get(p, "未知") for p in bazi]

    # 十神
    shishen = []
    for i, p in enumerate(bazi):
        if i == 2:
            shishen.append("日主")
        else:
            shishen.append(get_shishen(day_gan, p[0]))

    # 藏干
    canggan_info = []
    for p in bazi:
        zhi = p[1]
        cgs = CANG_GAN.get(zhi, [])
        canggan_info.append({"地支": zhi, "藏干": [{"干": cg, "五行": WU_XING_GAN[cg]} for cg in cgs]})

    # 五行缺失
    missing = [k for k, v in wx.items() if v == 0]
    max_wx = max(wx, key=wx.get)
    min_wx = min(wx, key=wx.get)

    # 季节
    month_zhi = bazi[1][1]
    season = SEASON_MAP.get(month_zhi, "")

    # 称骨
    chenggu = calc_chenggu(year_gz, lunar_month, lunar_day, hour_float)

    # P1-A: 精确太阳星座
    sun_sign, zodiac_info, sun_lon, sun_near_boundary = get_zodiac_precise(
        s_year, s_month, s_day, s_hour, s_minute, astro_tz_offset
    )
    zodiac_boundary_note = "⚠️ 太阳处于星座边界附近，建议用专业软件确认" if sun_near_boundary else ""

    # P2-A: 月亮星座
    moon_sign, moon_deg_in_sign, moon_near_boundary, moon_lon = get_moon_sign(
        s_year, s_month, s_day, s_hour, s_minute, astro_tz_offset
    )
    moon_boundary_note = "⚠️ 月亮处于星座边界附近（±3°），建议用专业软件确认" if moon_near_boundary else ""

    # 上升星座 + 真太阳时校正（选填城市，支持内置库城市名/模糊匹配/经纬度直接输入，覆盖全球任意城市）
    rising_sign = None
    rising_lon = None
    rising_near_boundary = False
    rising_note = ""
    true_solar_time_info = None
    if location_input:
        asc_full = get_ascendant_full(s_year, s_month, s_day, s_hour, s_minute, location_input)
        if "error" not in asc_full:
            rising_sign = asc_full["sign"]
            rising_lon = asc_full["longitude"]
            rising_near_boundary = asc_full["near_boundary"]
            true_solar_time_info = asc_full["true_solar_time"]
            true_solar_time_info["resolved_city"] = asc_full["resolved_city"]
            true_solar_time_info["lat"] = asc_full["lat"]
            true_solar_time_info["lon"] = asc_full["lon"]
            note_parts = []
            if rising_near_boundary:
                note_parts.append("⚠️ 上升星座处于边界附近")
            if isinstance(location_input, str) and asc_full["resolved_city"] != birth_city:
                note_parts.append(f"（已将「{birth_city}」解析为「{asc_full['resolved_city']}」）")
            if asc_full.get("tz_is_estimated"):
                note_parts.append("⚠️ 时区偏移为粗略估算，未校正夏令时/历史时区变更")
                warnings.append({
                    "code": "TIMEZONE_ESTIMATED",
                    "field": "rising_sign",
                    "severity": "medium",
                    "message": "未安装 timezonefinder/pytz，时区为经度估算。境外出生地遇夏令时或历史时区变更时，"
                               "上升星座可能偏差约 1 小时（约半个星座）。请 pip install timezonefinder pytz 后重算。",
                })
            rising_note = " ".join(note_parts)
        else:
            rising_note = f"⚠️ {asc_full['error']}，上升星座无法计算。可直接输入纬度,经度（如 22.78,100.98）代替城市名"
            warnings.append({
                "code": "CITY_UNRESOLVED",
                "field": "rising_sign",
                "severity": "medium",
                "message": f"无法解析出生城市「{birth_city}」，上升星座与真太阳时未计算。请查得出生地经纬度后以 birth_lat/birth_lon 传入。",
            })

    # 三星组合解读
    astro_combo_reading = _zodiac_combo_reading(sun_sign, moon_sign, rising_sign)

    # P1-B: 紫微完整排盘
    ziwei = calc_ziwei_full(year_gz[0], year_gz[1], lunar_month, lunar_day, hour_float, gender)

    # 三才五格姓名测算
    wuge_result = None
    # surname_len 省略时交由 name_wuge_calc 按复姓表自动识别（欧阳/司马/诸葛等）
    surname_len = member.get("surname_len")
    if not member.get("name_is_alias", False):
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from name_wuge_calc import calc_wuge
            wuge_result = calc_wuge(name, surname_len)
            if "error" in wuge_result:
                if name:
                    print(f"⚠️ {name}: 三才五格计算失败 - {wuge_result['error']}", file=sys.stderr)
                    warnings.append({
                        "code": "WUGE_FAILED",
                        "field": "wuge",
                        "severity": "low",
                        "message": f"三才五格计算失败：{wuge_result['error']}。姓名相关分析与合盘姓名项将不计分。",
                    })
                wuge_result = None
        except ImportError:
            pass
        except Exception as e:
            print(f"⚠️ {name}: 三才五格计算异常 - {e}", file=sys.stderr)
            warnings.append({
                "code": "WUGE_ERROR",
                "field": "wuge",
                "severity": "low",
                "message": f"三才五格计算异常：{e}。姓名相关分析与合盘姓名项将不计分。",
            })

    result = {
        "name": name,
        "gender": gender,
        "solar_date": solar_date,
        "birth_time": birth_time,
        "birth_city": birth_city,
        "mbti": member.get("mbti"),
        "name_is_alias": member.get("name_is_alias", False),
        # 降级告警列表（空列表 = 全部模块按完整精度计算）
        "warnings": warnings,
        "bazi": bazi,
        "lunar_month": lunar_month,
        "lunar_day": lunar_day,
        "year_gz": year_gz,
        "day_gan": day_gan,
        "shengxiao": shengxiao,
        "year_zhi": year_gz[1],
        "wx": wx,
        "wx_canggan": wx_canggan,
        "nayins": nayins,
        "shishen": shishen,
        "canggan": canggan_info,
        "missing_wx": missing,
        "max_wx": max_wx,
        "min_wx": min_wx,
        "season": season,
        "chenggu": chenggu,
        # 星座（精确版）
        "zodiac": sun_sign,
        "zodiac_info": zodiac_info,
        "sun_longitude": sun_lon,
        "zodiac_boundary_note": zodiac_boundary_note,
        # 月亮星座
        "moon_sign": moon_sign,
        "moon_longitude": moon_lon,
        "moon_deg_in_sign": moon_deg_in_sign,
        "moon_boundary_note": moon_boundary_note,
        # 上升星座
        "rising_sign": rising_sign,
        "rising_longitude": rising_lon,
        "rising_boundary_note": rising_note,
        "true_solar_time": true_solar_time_info,
        # 排盘时钟（日柱/时柱/农历日/称骨与紫微时辰所用）
        "pillar_time": pillar_time,
        "birth_lat": _lat,
        "birth_lon": _lon,
        # 三星组合解读
        "astro_combo_reading": astro_combo_reading,
        # 紫微（完整版）
        "ziwei": ziwei,
        # 姓名
        "wuge": wuge_result,
    }

    # ---- 深层分析层（藏干十神 / 刑冲合会 / 用神喜忌 / 跨系统一致性）----
    # 全部属于计算层，供叙事层加深理解，不对应任何新增报告章节。
    try:
        from deep_analysis import build_deep_analysis
        _y, _mo, _d, _hh, _mm = instant_bjt
        _days = days_since_jieling(_y, _mo, _d, _hh, _mm)
        _to_next = days_to_next_jieling(_y, _mo, _d, _hh, _mm)
        result["_birth_year"] = s_year
        result["deep"] = build_deep_analysis(
            result, _days,
            gender=member.get("gender") or gender,
            since_jieling=_days, to_next_jieling=_to_next,
            year_ganzhi_fn=lambda yy: calc_year_pillar(yy, 6, 1))
    except Exception as e:
        result["deep"] = None
        warnings.append({
            "code": "DEEP_ANALYSIS_FAILED",
            "field": "deep",
            "severity": "medium",
            "message": f"深层分析（用神/藏干十神/跨系统验证）计算失败：{e}。"
                       f"基础排盘不受影响，但解读深度会下降。",
        })

    return result


# ============================================================
# 合盘分析
# ============================================================

def _mean(values):
    """空列表安全的平均值。"""
    return sum(values) / len(values) if values else 0.0


# ---- 地支关系表（模块级，供合盘与后续单支关系分析复用）----
# 六合：子丑 寅亥 卯戌 辰酉 巳申 午未
LIU_HE_SET = {frozenset(p) for p in [
    ("子", "丑"), ("寅", "亥"), ("卯", "戌"),
    ("辰", "酉"), ("巳", "申"), ("午", "未"),
]}
# 三合局：申子辰 寅午戌 巳酉丑 亥卯未
SAN_HE_GROUPS = [
    ("申", "子", "辰"), ("寅", "午", "戌"),
    ("巳", "酉", "丑"), ("亥", "卯", "未"),
]
# 六冲：子午 丑未 寅申 卯酉 辰戌 巳亥
LIU_CHONG_SET = {frozenset(p) for p in [
    ("子", "午"), ("丑", "未"), ("寅", "申"),
    ("卯", "酉"), ("辰", "戌"), ("巳", "亥"),
]}
# 相害：子未 丑午 寅巳 卯辰 申亥 酉戌
XIANG_HAI_SET = {frozenset(p) for p in [
    ("子", "未"), ("丑", "午"), ("寅", "巳"),
    ("卯", "辰"), ("申", "亥"), ("酉", "戌"),
]}
# 相刑：寅巳申（无恩之刑）、丑戌未（恃势之刑）、子卯（无礼之刑）
XIANG_XING_SET = {frozenset(p) for p in [
    ("寅", "巳"), ("巳", "申"), ("寅", "申"),
    ("丑", "戌"), ("戌", "未"), ("丑", "未"),
    ("子", "卯"),
]}
# 自刑：辰午酉亥同支相见
ZI_XING_ZHI = {"辰", "午", "酉", "亥"}
# 相破：子酉 午卯 申巳 寅亥 辰丑 戌未
XIANG_PO_SET = {frozenset(p) for p in [
    ("子", "酉"), ("午", "卯"), ("申", "巳"),
    ("寅", "亥"), ("辰", "丑"), ("戌", "未"),
]}

# 天干五合
TIAN_GAN_HE = {"甲己": "化土", "乙庚": "化金", "丙辛": "化水", "丁壬": "化木", "戊癸": "化火"}

# ---- 合盘评分口径（总分 100，与 SKILL.md §9.1 及 reading schema 一致）----
# 关键设计：所有「按人对累加」的维度一律改为**对均值**，
# 使 2 人与 5 人的得分处于同一量纲、可直接比较。
BAND_WUXING_BALANCE = 20
BAND_WUXING_COMPLETE = 5
BAND_SHENGXIAO = 20
BAND_XINGZUO = 15
BAND_RIZHU = 20
BAND_CHENGGU = 15
BAND_XINGMING = 5

# 星座相位 → 该维度得分（满分 15）
XINGZUO_ASPECT_SCORE = {
    0: 15,    # 合相：同星座，高度共鸣
    120: 15,  # 三分相：最和谐
    60: 14,   # 六分相：和谐
    30: 11,   # 半六分相：轻微和谐
    180: 8,   # 对分相：强吸引但有对冲张力
    90: 5,    # 四分相：明显摩擦
    150: 2,   # 十二分相：能量不协调
}

# 生肖单对：基准 12 分 + 关系增减，逐对夹取到 [0, 20] 后取均值
SHENGXIAO_BASE = 12
SHENGXIAO_DELTA = {
    "六合": 8, "三合": 6, "同支比和": 2,
    "六冲": -7, "相害": -4, "相刑": -3, "自刑": -3, "相破": -2,
}

# 日主单对：按优先级取绝对分（合 > 相生 > 比和 > 相克），满分 20
RIZHU_PAIR_SCORE = {"天干五合": 20, "相生": 16, "比和": 14, "相克": 6}


def _score_shengxiao_pair(z1, z2):
    """单对生肖得分（0-20）与关系标签列表。"""
    labels = []
    delta = 0
    if z1 == z2:
        labels.append("同支比和")
        delta += SHENGXIAO_DELTA["同支比和"]
        # 辰午酉亥同支相见为自刑（与 deep_analysis.ZI_XING 口径一致）
        if z1 in ZI_XING_ZHI:
            labels.append("自刑")
            delta += SHENGXIAO_DELTA["自刑"]
    else:
        pair_fs = frozenset([z1, z2])
        if pair_fs in LIU_HE_SET:
            labels.append("六合")
            delta += SHENGXIAO_DELTA["六合"]
        if any(z1 in g and z2 in g for g in SAN_HE_GROUPS):
            labels.append("三合")
            delta += SHENGXIAO_DELTA["三合"]
        for name, table in (("六冲", LIU_CHONG_SET), ("相害", XIANG_HAI_SET),
                            ("相刑", XIANG_XING_SET), ("相破", XIANG_PO_SET)):
            if pair_fs in table:
                labels.append(name)
                delta += SHENGXIAO_DELTA[name]
    if not labels:
        labels.append("无特殊关系")
    return max(0, min(BAND_SHENGXIAO, SHENGXIAO_BASE + delta)), labels


def _score_rizhu_pair(g1, g2):
    """单对日主得分（0-20）与关系标签。优先级：天干五合 > 相生 > 比和 > 相克。"""
    sheng_map = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
    ke_map = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
    for pair, hua in TIAN_GAN_HE.items():
        if {g1, g2} == set(pair):
            return RIZHU_PAIR_SCORE["天干五合"], f"天干合（{pair}{hua}）"
    wx1, wx2 = WU_XING_GAN[g1], WU_XING_GAN[g2]
    if sheng_map[wx1] == wx2 or sheng_map[wx2] == wx1:
        return RIZHU_PAIR_SCORE["相生"], "日主相生"
    if wx1 == wx2:
        return RIZHU_PAIR_SCORE["比和"], "日主比和"
    if ke_map[wx1] == wx2 or ke_map[wx2] == wx1:
        return RIZHU_PAIR_SCORE["相克"], "日主相克"
    return RIZHU_PAIR_SCORE["比和"], "日主中性"


def analyze_synastry(members_results):
    """
    多人合盘评分。

    评分口径（总分 100，与 SKILL.md §9.1 及 schemas/reading_v8.schema.json 一致）：
        五行平衡 20 + 五行俱全 5 + 生肖 20 + 星座 15 + 日主 20 + 称骨 15 + 姓名 5

    重要：星座 / 日主 / 生肖三项按「人对均值」计算而非累加，
    因此 2 人与 5 人的得分处于同一量纲、可直接比较。
    （v8.1 之前为累加式，导致 5 人组最高可得 105 分而 2 人组最高仅 77 分。）

    若任一成员缺少姓名五格结果，姓名项计 0 分且不计入满分，
    此时 `max_possible` 为 95；`rating` 始终基于 total / max_possible 的百分比。
    """
    if len(members_results) < 2:
        return {"note": "至少需要2人才能进行合盘分析"}

    pairs = [
        (members_results[i], members_results[j])
        for i in range(len(members_results))
        for j in range(i + 1, len(members_results))
    ]

    group_wx = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
    for m in members_results:
        for w in group_wx:
            group_wx[w] += m["wx"][w]

    balance = max(group_wx.values()) - min(group_wx.values())
    missing_group = [k for k, v in group_wx.items() if v == 0]

    details = []

    # 1. 五行平衡（20分）
    if balance <= 3:
        wx_balance_score = 20
    elif balance <= 5:
        wx_balance_score = 15
    elif balance <= 8:
        wx_balance_score = 10
    else:
        wx_balance_score = 5
    details.append(f"五行平衡度（最大-最小差异{balance}）+{wx_balance_score}分")

    # 2. 五行俱全（5分）
    wx_complete_score = BAND_WUXING_COMPLETE if not missing_group else 0
    details.append(
        "五行俱全 +5分" if wx_complete_score
        else f"合计缺{'、'.join(missing_group)} +0分"
    )

    # 3. 生肖关系（20分，按对均值）
    sx_pair_scores = []
    for m1, m2 in pairs:
        z1, z2 = m1["year_zhi"], m2["year_zhi"]
        s, labels = _score_shengxiao_pair(z1, z2)
        sx_pair_scores.append(s)
        details.append(f"{m1['name']}({z1})与{m2['name']}({z2}){'/'.join(labels)} {s}/20")
    shengxiao_score = round(_mean(sx_pair_scores), 1)

    # 4. 星座相位（15分，按对均值）
    xz_pair_scores = []
    for m1, m2 in pairs:
        angle = zodiac_angle(m1["zodiac"], m2["zodiac"])
        s = XINGZUO_ASPECT_SCORE.get(angle, 8)
        xz_pair_scores.append(s)
        details.append(f"{m1['name']}与{m2['name']}星座相位{angle}° {s}/15")
    xingzuo_score = round(_mean(xz_pair_scores), 1)

    # 5. 日主关系（20分，按对均值）
    rz_pair_scores = []
    for m1, m2 in pairs:
        s, label = _score_rizhu_pair(m1["day_gan"], m2["day_gan"])
        rz_pair_scores.append(s)
        details.append(f"{m1['name']}({m1['day_gan']})与{m2['name']}({m2['day_gan']}){label} {s}/20")
    rizhu_score = round(_mean(rz_pair_scores), 1)

    # 6. 称骨对比（15分）
    avg_weight = sum(m["chenggu"]["总重数"] for m in members_results) / len(members_results)
    if avg_weight >= 45:
        chenggu_score = 15
    elif avg_weight >= 40:
        chenggu_score = 12
    elif avg_weight >= 35:
        chenggu_score = 9
    elif avg_weight >= 30:
        chenggu_score = 6
    else:
        chenggu_score = 3
    details.append(f"团体平均骨重{avg_weight / 10:.1f}两 +{chenggu_score}分")

    # 7. 姓名合盘（5分，全员均有三才五格结果时才计分）
    xingming_score = 0.0
    xingming_applicable = all(m.get("wuge") for m in members_results)
    if xingming_applicable:
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from name_wuge_calc import synastry_name_score
            name_syn = synastry_name_score([m["wuge"] for m in members_results])
            if name_syn:
                xingming_score = round(name_syn["姓名合盘得分"] / 100 * BAND_XINGMING, 1)
                details.append(
                    f"姓名合盘 {name_syn['姓名合盘得分']}/100 → +{xingming_score}分"
                )
            else:
                xingming_applicable = False
        except Exception as e:
            xingming_applicable = False
            details.append(f"⚠️ 姓名合盘计算失败（{e}），本项不计分")
    if not xingming_applicable:
        details.append("未提供全员姓名，姓名项不计分（满分降为95）")

    max_possible = (
        BAND_WUXING_BALANCE + BAND_WUXING_COMPLETE + BAND_SHENGXIAO
        + BAND_XINGZUO + BAND_RIZHU + BAND_CHENGGU
        + (BAND_XINGMING if xingming_applicable else 0)
    )

    total = round(
        wx_balance_score + wx_complete_score + shengxiao_score
        + xingzuo_score + rizhu_score + chenggu_score + xingming_score,
        1,
    )
    # 浮点累加保护：总分永不超过满分
    total = min(total, max_possible)
    if total == int(total):
        total = int(total)

    # 评级基于百分比，保证「未提供姓名」的组合不被系统性压低
    pct = total / max_possible * 100 if max_possible else 0
    if pct >= 85:
        rating = "★★★★★ 极佳组合"
    elif pct >= 70:
        rating = "★★★★☆ 良好组合"
    elif pct >= 55:
        rating = "★★★☆☆ 中等组合"
    elif pct >= 40:
        rating = "★★☆☆☆ 有待改善"
    else:
        rating = "★☆☆☆☆ 需多加注意"

    # 与 reading schema 的 composite_scores 字段名对齐，便于直接校验
    composite_scores = {
        "total": total,
        "wuxing_balance": {"score": wx_balance_score, "comment": f"合计五行最大-最小差异{balance}"},
        "wuxing_complete": {
            "score": wx_complete_score,
            "comment": "合并后五行俱全" if wx_complete_score else f"合计缺{'、'.join(missing_group)}",
        },
        "shengxiao": {"score": shengxiao_score, "comment": f"{len(pairs)}对生肖关系均值"},
        "xingzuo": {"score": xingzuo_score, "comment": f"{len(pairs)}对太阳星座相位均值"},
        "riZhu": {"score": rizhu_score, "comment": f"{len(pairs)}对日主生克均值"},
        "chenggu": {"score": chenggu_score, "comment": f"团体平均骨重{avg_weight / 10:.1f}两"},
        "xingming": {
            "score": xingming_score,
            "comment": "姓名三才五格合盘" if xingming_applicable else "未提供全员姓名，本项不计分",
        },
    }

    return {
        "group_wx": group_wx,
        "balance": balance,
        "missing_group": missing_group,
        "score": total,
        "max_possible": max_possible,
        "percentage": round(pct, 1),
        "rating": rating,
        "details": details,
        "avg_weight": avg_weight,
        "pair_count": len(pairs),
        "composite_scores": composite_scores,
    }


# ============================================================
# 主程序
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="天机综合命理确定性计算 v8.3")
    parser.add_argument("--input", required=True, help="输入JSON文件路径")
    parser.add_argument("--output", required=True, help="输出JSON文件路径")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    try:
        from reading_contract import ContractError, validate_input
        validate_input(data)
    except ContractError as exc:
        parser.error(str(exc))

    results = []
    for member in data["members"]:
        result = analyze_person(member)
        results.append(result)
        print(f"✅ {member['name']} 测算完成")
        print(f"   四柱：{' '.join(result['bazi'])}")
        print(f"   太阳星座：{result['zodiac']}（黄经{result['sun_longitude']}°）")
        print(f"   月亮星座：{result['moon_sign']}（黄经{result['moon_longitude']}°）")
        if result.get("rising_sign"):
            print(f"   上升星座：{result['rising_sign']}")
        print(f"   紫微命宫：{result['ziwei']['命宫']} 五行局：{result['ziwei']['五行局']}")
        if result["ziwei"]["命宫主星"]:
            print(f"   命宫主星：{'、'.join(result['ziwei']['命宫主星'])}")
        if result["ziwei"]["格局识别"]:
            for pat, desc in result["ziwei"]["格局识别"]:
                print(f"   格局：{pat}")
        for w in result.get("warnings", []):
            print(f"   ⚠️ [{w['code']}] {w['message']}", file=sys.stderr)

    synastry = None
    if len(results) >= 2:
        synastry = analyze_synastry(results)
        print(f"✅ 合盘分析完成：{synastry['score']}分 {synastry['rating']}")

    output = {
        "members": results,
        "synastry": synastry,
        "version": "8.3",
        "engine_version": "8.3.0",
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n结果已保存至 {args.output}")


if __name__ == "__main__":
    main()
