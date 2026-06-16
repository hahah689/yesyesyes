import pymysql
c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()
cur.execute("SELECT id, name, main_image FROM product LIMIT 3")
for r in cur.fetchall():
    print(f"{r[0]}: {r[1][:20]} 图片={'有' if r[2] else '无'} -> {r[2]}")
cur.execute("SELECT COUNT(*) FROM product WHERE main_image IS NOT NULL")
print(f"\n有图的商品: {cur.fetchone()[0]}")
c.close()
