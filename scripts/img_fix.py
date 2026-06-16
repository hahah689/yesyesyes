import pymysql, base64

c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()

colors = ['FF6B6B', '4ECDC4', '45B7D1', '96CEB4', 'FFEAA7', 'DDA0DD', 'FF8C94', 'A29BFE', 'FD79A8', '00B894']

cur.execute('SELECT id, name, category_id FROM product')
products = cur.fetchall()

for pid, name, cid in products:
    color = colors[(pid + int(cid or 1)) % len(colors)]
    text = name[:6]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400"><rect fill="#{color}" width="400" height="400"/><text fill="white" font-size="32" font-family="sans-serif" x="200" y="220" text-anchor="middle">{text}</text></svg>'
    img = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
    cur.execute('UPDATE product SET main_image=%s WHERE id=%s', (img, pid))

c.commit()
c.close()
print(f'Done: {len(products)} products with inline SVG images')
