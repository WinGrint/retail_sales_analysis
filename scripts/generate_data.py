# -*- coding: utf-8 -*-
"""生成模拟零售订单数据(2024 年,约 1 万行明细,部分订单含多行),含刻意埋入的数据质量问题。

运行: python scripts/generate_data.py
输出: data/retail_orders_raw.csv
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20260804)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------- 业务配置 ----------------
REGIONS = {
    "华东": {"cities": ["上海", "杭州", "南京", "苏州"], "stores": 12, "base": 1.15},
    "华北": {"cities": ["北京", "天津", "青岛", "济南"], "stores": 12, "base": 1.05},
    "华南": {"cities": ["广州", "深圳", "福州", "厦门"], "stores": 12, "base": 1.10},
    "西南": {"cities": ["成都", "重庆", "昆明", "贵阳"], "stores": 8, "base": 0.95},
    "东北": {"cities": ["沈阳", "大连", "哈尔滨"], "stores": 6, "base": 0.85},
}

# 子品类参数: (价格下限, 价格上限, 平均折扣, 成本占比, 基础退货率)
CATEGORIES = {
    "数码电器": {
        "手机": (1500, 2500, 0.03, 0.70, 0.015),
        "笔记本电脑": (3000, 6000, 0.04, 0.72, 0.015),
        "耳机": (100, 500, 0.08, 0.60, 0.020),
        "电视": (2000, 4000, 0.06, 0.70, 0.020),
    },
    "家具家居": {
        "沙发": (2000, 5000, 0.32, 0.86, 0.050),
        "桌椅": (300, 1500, 0.28, 0.82, 0.045),
        "灯具": (100, 600, 0.24, 0.82, 0.040),
        "收纳": (50, 300, 0.18, 0.80, 0.035),
    },
    "服饰鞋包": {
        "男装": (100, 800, 0.22, 0.65, 0.080),
        "女装": (100, 1200, 0.26, 0.66, 0.090),
        "鞋靴": (150, 900, 0.20, 0.68, 0.060),
        "箱包": (200, 1500, 0.18, 0.68, 0.050),
    },
    "食品饮料": {
        "零食": (10, 100, 0.04, 0.60, 0.020),
        "饮料": (5, 50, 0.03, 0.55, 0.020),
        "生鲜": (20, 200, 0.12, 0.75, 0.140),
        "粮油": (20, 300, 0.05, 0.65, 0.020),
    },
    "办公文具": {
        "纸制品": (20, 200, 0.08, 0.55, 0.015),
        "打印耗材": (100, 800, 0.12, 0.58, 0.020),
        "文具": (5, 100, 0.08, 0.55, 0.015),
        "办公桌椅": (400, 2000, 0.22, 0.75, 0.035),
    },
}

CATEGORY_WEIGHT = {
    "数码电器": 1.2,
    "家具家居": 0.8,
    "服饰鞋包": 1.0,
    "食品饮料": 1.4,
    "办公文具": 0.9,
}
ADJECTIVES = ["简约", "北欧", "经典", "轻奢", "便携", "智能", "家用", "商用", "复古", "新款"]
LEVELS = [("普通会员", 0.55), ("银卡会员", 0.25), ("金卡会员", 0.15), ("钻石会员", 0.05)]

# 月度销量系数: 双11(11月)峰值、618(6月)次峰、春节(2月)低谷
MONTH_FACTOR = {
    1: 0.85, 2: 0.70, 3: 0.90, 4: 0.95, 5: 1.00, 6: 1.30,
    7: 0.95, 8: 1.00, 9: 1.05, 10: 1.10, 11: 1.60, 12: 1.20,
}
# 地区退货系数: 东北最高, 用于支撑"高退货地区"洞察
REGION_RETURN = {"东北": 1.35, "西南": 1.12, "华南": 1.00, "华北": 1.00, "华东": 0.95}
REGION_CHANNEL = {"华东": 0.62, "华北": 0.58, "华南": 0.60, "西南": 0.52, "东北": 0.48}

NORMAL_LINES = 9895
BAD_ROWS = [
    ("重复订单", 40),
    ("缺失单价", 25),
    ("缺失地区", 15),
    ("折扣异常", 20),
    ("数量为负", 5),
]

HEADERS = [
    "order_id", "order_date", "ship_date", "region", "city", "store",
    "channel", "category", "sub_category", "product_name", "quantity",
    "unit_price", "discount", "sales", "profit", "return_flag", "customer_level",
]


def weighted_choice(pairs):
    total = sum(w for _, w in pairs)
    r = random.random() * total
    acc = 0.0
    for value, weight in pairs:
        acc += weight
        if r <= acc:
            return value
    return pairs[-1][0]


def pick_order_attrs(seq):
    """订单级公共属性: 地区/城市/门店/渠道/客户/日期。"""
    region = weighted_choice([(r, cfg["base"]) for r, cfg in REGIONS.items()])
    rcfg = REGIONS[region]
    city = random.choice(rcfg["cities"])
    store = f"{city}{random.randint(1, rcfg['stores'])}店"
    channel = "线上" if random.random() < REGION_CHANNEL[region] else "线下"
    customer_level = weighted_choice(LEVELS)
    month = weighted_choice(list(MONTH_FACTOR.items()))
    order_date = date(2024, month, random.randint(1, 28))
    ship_date = order_date + timedelta(days=random.randint(1, 7))
    order_id = f"SO{order_date:%Y%m%d}{seq:05d}"
    return order_id, order_date.isoformat(), ship_date.isoformat(), region, city, store, channel, customer_level


def make_line(region):
    """商品行级属性。返回: [category, sub_category, product_name, quantity,
    unit_price, discount, sales, profit, return_flag]"""
    category = weighted_choice(list(CATEGORY_WEIGHT.items()))
    sub, (lo, hi, discount_mean, cost_ratio, return_rate) = random.choice(
        list(CATEGORIES[category].items())
    )
    unit_price = round(random.uniform(lo, hi), 2)
    discount = min(0.60, max(0.00, random.gauss(discount_mean, 0.04)))
    quantity = random.choices([1, 2, 3, 4, 5], weights=[0.45, 0.25, 0.15, 0.10, 0.05])[0]
    sales = round(unit_price * quantity * (1 - discount), 2)
    profit = round(sales - unit_price * cost_ratio * quantity, 2)
    return_flag = "是" if random.random() < return_rate * REGION_RETURN[region] else "否"
    product_name = f"{random.choice(ADJECTIVES)}{sub}"
    return [category, sub, product_name, quantity, unit_price, round(discount, 4), sales, profit, return_flag]


def make_order(seq):
    """生成一笔订单(1~3 行明细), 同一订单共享地区/渠道/客户等属性。"""
    order_id, order_date, ship_date, region, city, store, channel, level = pick_order_attrs(seq)
    size = random.choices([1, 2, 3], weights=[0.82, 0.14, 0.04])[0]
    used_products = set()
    rows = []
    for _ in range(size):
        line = make_line(region)
        while line[2] in used_products:  # 避免同一订单内出现完全相同商品行
            line = make_line(region)
        used_products.add(line[2])
        rows.append([order_id, order_date, ship_date, region, city, store, channel] + line + [level])
    return rows


def recompute(row):
    """按折扣/数量覆盖后重算销售额与利润, 保持行内一致。"""
    gross = row[11] * row[10]      # 单价 * 数量
    cost = row[13] - row[14]       # 原销售额 - 原利润 = 成本
    row[13] = round(gross * (1 - row[12]), 2)
    row[14] = round(row[13] - cost, 2)
    return row


def main():
    rows = []
    seq = 0
    while len(rows) < NORMAL_LINES:
        seq += 1
        for line in make_order(seq):
            rows.append(line)
            if len(rows) >= NORMAL_LINES:
                break

    # 一次性采样互不相同的源行, 避免不同问题类型之间互相纠缠
    src = random.sample(range(len(rows)), 105)
    bad = []
    err_seq = 0

    for i in src[:40]:  # 重复订单: 整体复制正常行
        bad.append(list(rows[i]))

    for i in src[40:65]:  # 缺失单价
        row = list(rows[i])
        err_seq += 1
        row[0] = f"{row[0]}-E{err_seq:03d}"
        row[11], row[13], row[14] = "", "", ""
        bad.append(row)

    for i in src[65:80]:  # 缺失地区
        row = list(rows[i])
        err_seq += 1
        row[0] = f"{row[0]}-E{err_seq:03d}"
        row[3], row[4], row[5] = "", "", ""
        bad.append(row)

    for i in src[80:100]:  # 折扣异常(录入错误)
        row = list(rows[i])
        err_seq += 1
        row[0] = f"{row[0]}-E{err_seq:03d}"
        row[12] = random.choice([-0.2, 1.5])
        bad.append(recompute(row))

    for i in src[100:105]:  # 数量为负(混入的异常记录)
        row = list(rows[i])
        err_seq += 1
        row[0] = f"{row[0]}-E{err_seq:03d}"
        row[10] = -abs(row[10])
        bad.append(recompute(row))

    all_rows = rows + bad
    random.shuffle(all_rows)

    out = DATA_DIR / "retail_orders_raw.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(all_rows)

    order_count = len({r[0] for r in rows})
    print(f"原始数据已生成: {out} (共 {len(all_rows)} 行 / {order_count} 笔正常订单)")
    print("埋入的问题数据:")
    for name, count in BAD_ROWS:
        print(f"  - {name}: {count} 条")


if __name__ == "__main__":
    main()
