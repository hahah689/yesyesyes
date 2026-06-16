"""Fix all NULL fields + add real images + regenerate"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pymysql, random, uuid
from datetime import datetime, timedelta

c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()

# Fix NULL status/is_deleted in ALL tables
print("修复 NULL 字段...")
tables_fields = {
    'category': 'status=1,is_deleted=0', 'product': 'status=1,is_deleted=0',
    'user': 'status=1,is_deleted=0,gender=COALESCE(gender,0)',
}
for t, fields in tables_fields.items():
    cur.execute(f"UPDATE {t} SET {fields} WHERE status IS NULL OR is_deleted IS NULL")
    print(f"  {t}: {cur.rowcount} 条已修复")
c.commit()

# Add real image URLs to products
print("\n添加商品图片...")
IMAGES = [
    'https://picsum.photos/seed/%d/400/400',  # random nature images
]
# Use colored placeholder images by category
cat_colors = {
    1: '3498db', 2: '2ecc71', 3: 'e74c3c', 4: 'f39c12',
    5: '9b59b6', 6: '1abc9c', 7: 'e67e22', 8: '34495e',
    9: 'e91e63', 10: '00bcd4',
}
products = cur.execute("SELECT id, category_id, name FROM product")
cur.execute("SELECT id, category_id, name FROM product")
for pid, cid, name in cur.fetchall():
    color = cat_colors.get(cid or 1, '666')
    img = f"https://placehold.co/400x400/{color}/white?text={name[:4]}"
    # Also add a realistic detail/description
    desc = f"<h3>{name}</h3><p>{name} - 高品质正品保证，全国联保，支持7天无理由退换货。</p><ul><li>品牌直供</li><li>正品保障</li><li>售后无忧</li></ul>"
    cur.execute("UPDATE product SET main_image=%s, detail=%s WHERE id=%s", (img, desc, pid))
c.commit()
print(f"  ✓ 已为 {cur.rowcount} 个商品设置图片")

# Fix user phone uniqueness issue (duplicate phones)
print("\n修复用户手机号...")
cur.execute("UPDATE user SET phone=CONCAT('1', LPAD(id, 10, '0')) WHERE phone IS NULL OR phone=''")
c.commit()

# Add some order items for orders
print("\n补充订单明细...")
cur.execute("SELECT COUNT(*) FROM order_item")
if cur.fetchone()[0] == 0:
    cur.execute("SELECT id FROM `order`")
    order_ids = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT id, name, price FROM product")
    products_list = [(r[0], r[1], float(r[2])) for r in cur.fetchall()]
    count = 0
    for oid in order_ids[:2000]:
        pid, pname, price = random.choice(products_list)
        qty = random.randint(1, 3)
        cur.execute(
            "INSERT INTO order_item (order_id,product_id,product_name,product_price,quantity,subtotal) VALUES (%s,%s,%s,%s,%s,%s)",
            (oid, pid, pname, price, qty, round(price * qty, 2))
        )
        count += 1
    c.commit()
    print(f"  ✓ 生成 {count} 条订单明细")
else:
    print("  订单明细已存在")

# Generate more behavior events (need 50k more)
cur.execute("SELECT COUNT(*) FROM behavior_log")
current_behaviors = cur.fetchone()[0]
if current_behaviors < 500000:
    needed = 500000 - current_behaviors
    print(f"\n补充 {needed} 条行为事件...")
    cur.execute("SELECT COUNT(*) FROM user")
    user_count = cur.fetchone()[0]
    cur.execute("SELECT id FROM product")
    pids = [r[0] for r in cur.fetchall()]
    batch = []
    now = datetime.utcnow()
    for i in range(needed):
        uid = random.randint(1, user_count)
        btype = random.choices([1,2,3,4,5,6,7], weights=[35,15,5,12,8,15,10], k=1)[0]
        pid = random.choice(pids) if pids else None
        ts = now - timedelta(seconds=random.randint(0, 30*86400))
        batch.append((uid, pid, btype, ts, None))
        if len(batch) >= 5000:
            cur.executemany("INSERT INTO behavior_log (user_id,product_id,behavior_type,created_at,amount) VALUES (%s,%s,%s,%s,%s)", batch)
            c.commit(); batch = []
    if batch:
        cur.executemany("INSERT INTO behavior_log (user_id,product_id,behavior_type,created_at,amount) VALUES (%s,%s,%s,%s,%s)", batch)
        c.commit()
    print(f"  ✓ 行为事件已补充")

c.close()
print("\n✅ 全部修复完成！")
