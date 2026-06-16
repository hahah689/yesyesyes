import pymysql
c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()
tables = {
    'product': '商品', 'user': '用户', 'category': '分类',
    'behavior_log': '行为事件', '`order`': '订单',
}
for t, label in tables.items():
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    print(f"{label}: {cur.fetchone()[0]}")
# Show sample products
cur.execute("SELECT id, name, price FROM product LIMIT 3")
print("\n示例商品:", [f"{r[1]} ¥{r[2]}" for r in cur.fetchall()])
c.close()
