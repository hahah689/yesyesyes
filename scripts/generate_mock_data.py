"""Generate mock data and write to irbas_db"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import random
import numpy as np
from datetime import datetime, timedelta
import pymysql
import uuid

DB_CONFIG = {"host": "localhost", "port": 3306, "user": "root", "password": "123456", "database": "irbas_db"}

# Config
TOTAL_USERS = 1000        # 实际插入1000用户（演示用）
TOTAL_PRODUCTS = 500     # 实际插入500商品
TOTAL_EVENTS = 500000    # 50万条行为事件
TIME_DAYS = 30
SEED = 42

random.seed(SEED)
np.random.seed(SEED)

CATEGORIES = ["电子产品", "服装鞋帽", "家居用品", "食品饮料", "美妆护肤", "运动户外", "图书文娱", "母婴用品"]

conn = pymysql.connect(**DB_CONFIG)
cur = conn.cursor()

# 1. Categories
print("生成商品分类...")
for i, name in enumerate(CATEGORIES, 1):
    cur.execute("INSERT INTO category (name, sort_order) VALUES (%s, %s)", (name, i))
conn.commit()
print(f"  ✓ {len(CATEGORIES)} 个分类")

# 2. Users
print(f"生成 {TOTAL_USERS} 个用户...")
for i in range(1, TOTAL_USERS + 1):
    username = f"user_{i:06d}"
    cur.execute(
        "INSERT INTO user (username, password_hash, nickname, phone, gender) VALUES (%s, %s, %s, %s, %s)",
        (username, "$2b$12$FakeHash1234567890123456789012", f"用户{i:06d}",
         f"1380000{i:04d}"[-11:], random.randint(0, 2))
    )
    if i % 5000 == 0: conn.commit()
conn.commit()
print(f"  ✓ {TOTAL_USERS} 个用户")

# 3. Products
print(f"生成 {TOTAL_PRODUCTS} 个商品...")
product_ids = []
for i in range(1, TOTAL_PRODUCTS + 1):
    cat_idx = random.randint(0, len(CATEGORIES) - 1)
    name = f"商品_{cat_idx}_{i:04d}"
    price = round(float(np.random.lognormal(4, 1)), 2)
    stock = random.randint(0, 1000)
    cur.execute(
        "INSERT INTO product (name, category_id, price, stock, subtitle, status, is_deleted, sales, views) VALUES (%s, %s, %s, %s, %s, 1, 0, 0, 0)",
        (name, cat_idx + 1, price, stock, f"优质{CATEGORIES[cat_idx]}产品")
    )
    product_ids.append(cur.lastrowid or i)
    if i % 2000 == 0: conn.commit()
conn.commit()
print(f"  ✓ {TOTAL_PRODUCTS} 个商品")

# 4. Behavior events
print(f"生成 {TOTAL_EVENTS} 条行为事件（可能需要1-2分钟）...")
end_date = datetime.utcnow()
start_date = end_date - timedelta(days=TIME_DAYS)
behavior_types = [1, 2, 3, 4, 5, 6, 7]
behavior_weights = [0.45, 0.15, 0.05, 0.12, 0.05, 0.10, 0.08]

batch = []
for i in range(TOTAL_EVENTS):
    user_id = random.randint(1, TOTAL_USERS)
    btype = random.choices(behavior_types, weights=behavior_weights, k=1)[0]
    pid = random.choice(product_ids)
    ts = start_date + timedelta(seconds=random.randint(0, TIME_DAYS * 86400))
    amount = round(float(np.random.lognormal(3, 1)), 2) if btype in [6, 7] else None

    batch.append((user_id, pid, btype, ts, amount))
    if len(batch) >= 5000:
        cur.executemany(
            "INSERT INTO behavior_log (user_id, product_id, behavior_type, created_at, amount) VALUES (%s,%s,%s,%s,%s)",
            batch
        )
        conn.commit()
        batch = []
        if i % 50000 == 0: print(f"  进度: {i}/{TOTAL_EVENTS} ({i*100//TOTAL_EVENTS}%)")

if batch:
    cur.executemany(
        "INSERT INTO behavior_log (user_id, product_id, behavior_type, created_at, amount) VALUES (%s,%s,%s,%s,%s)",
        batch
    )
    conn.commit()

print(f"  ✓ {TOTAL_EVENTS} 条行为事件")

# 5. Some orders for realism
print("生成模拟订单...")
for i in range(2000):
    user_id = random.randint(1, TOTAL_USERS)
    order_no = datetime.utcnow().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:8] + str(i)
    total = round(float(np.random.lognormal(4, 0.5)), 2)
    ts = start_date + timedelta(seconds=random.randint(0, TIME_DAYS * 86400))
    cur.execute(
        "INSERT INTO `order` (order_no, user_id, total_amount, pay_amount, receiver_name, receiver_phone, receiver_address, status) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (order_no, user_id, total, total, "收货人", f"1380000{random.randint(1000,9999)}", f"地址{random.randint(1,999)}号", random.choice([1, 2, 3]))
    )
    if i % 1000 == 0: conn.commit()
conn.commit()
print(f"  ✓ 2000 个订单")

cur.close()
conn.close()

print(f"\n{'='*50}")
print("✅ 数据生成完毕！")
print(f"   用户: {TOTAL_USERS}")
print(f"   商品: {TOTAL_PRODUCTS}")
print(f"   分类: {len(CATEGORIES)}")
print(f"   行为事件: {TOTAL_EVENTS}")
print(f"   订单: 2000")
print(f"\n现在可以访问 http://localhost:3000 查看效果")
print(f"后台管理: admin / 123456")
print(f"{'='*50}")
