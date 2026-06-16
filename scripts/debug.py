import pymysql
c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()
cur.execute("SELECT id, name, status, is_deleted, sales FROM product LIMIT 5")
print("前5个商品:")
for r in cur.fetchall():
    print(f"  id={r[0]} name={r[1][:20]} status={r[2]} is_deleted={r[3]} sales={r[4]}")
cur.execute("SELECT COUNT(*) FROM product WHERE status IN (1,2) AND is_deleted=0")
print(f"\n可显示商品数: {cur.fetchone()[0]}")
c.close()
