import pymysql
c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()
cur.execute("UPDATE product SET status=1, is_deleted=0, sales=COALESCE(sales,0), views=0 WHERE status IS NULL")
print(f'已修复 {cur.rowcount} 条商品')
c.commit()
c.close()
