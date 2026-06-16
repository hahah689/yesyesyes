"""Generate realistic product data"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import random, pymysql, uuid
from datetime import datetime, timedelta

c = pymysql.connect(host='localhost', user='root', password='123456', database='irbas_db')
cur = c.cursor()

# Clear old data
cur.execute('SET FOREIGN_KEY_CHECKS=0')
for t in ['behavior_log','cart_item','favorite','order_item','user_segment','rfm_score','`order`','product','user','category']:
    try: cur.execute(f'TRUNCATE TABLE {t}')
    except: pass
cur.execute('SET FOREIGN_KEY_CHECKS=1')

# Realistic category images and names
REAL_CATEGORIES = [
    ('手机数码', '📱'), ('电脑办公', '💻'), ('家用电器', '🔌'), ('服饰鞋包', '👗'),
    ('美妆护肤', '💄'), ('食品生鲜', '🍎'), ('家居家装', '🏠'), ('运动户外', '⚽'),
    ('图书文娱', '📚'), ('母婴玩具', '👶'),
]

for i, (name, icon) in enumerate(REAL_CATEGORIES, 1):
    cur.execute("INSERT INTO category (name, sort_order, status, is_deleted) VALUES (%s,%s,%s,%s)", (name, i, 1, 0))
print(f"✓ {len(REAL_CATEGORIES)} 个分类")

# Real products per category
REAL_PRODUCTS = {
    '手机数码': ['iPhone 15 Pro Max 256GB', '华为 Mate 60 Pro', '小米14 Ultra', 'OPPO Find X7', 'vivo X100 Pro', '三星 Galaxy S24', 'iPad Air M2', '华为 MatePad Pro', 'AirPods Pro 2', '小米手环8 Pro', '佳能 EOS R6 Mark II', '索尼 WH-1000XM5 耳机', 'DJI Mini 4 Pro 无人机', 'Switch OLED版', '小米充电宝 20000mAh'],
    '电脑办公': ['MacBook Pro 14 M3', 'ThinkPad X1 Carbon', '华为 MateBook X Pro', '戴尔 U2723QE 显示器', '罗技 MX Master 3S', '微软 Surface Pro 10', '机械革命 蛟龙16 Pro', '惠普 LaserJet 打印机', '西部数据 2TB 移动硬盘', '金士顿 128GB U盘', '雷蛇 炼狱蝰蛇 V3', '樱桃 MX 机械键盘'],
    '家用电器': ['戴森 V15 吸尘器', '小米空气净化器 4 Pro', '美的变频空调 1.5匹', '海尔 全自动洗衣机', '格力 智能电饭煲', '飞利浦 电动牙刷', '松下 微波炉', '苏泊尔 破壁机', '九阳 豆浆机', '科沃斯 扫地机器人'],
    '服饰鞋包': ['Nike Air Jordan 1', 'Adidas Ultraboost', '优衣库 轻薄羽绒服', '李宁 运动长裤', 'ZARA 西装外套', 'CK 内衣套装', 'Coach 手提包', '蕉下 防晒衣', 'New Balance 574', 'PUMA 卫衣', 'MLB 棒球帽', '匡威 Chuck Taylor'],
    '美妆护肤': ['兰蔻 小黑瓶精华', '雅诗兰黛 小棕瓶', 'SK-II 神仙水', '欧莱雅 紫熨斗眼霜', 'MAC 子弹头口红', '纪梵希 散粉', '完美日记 眼影盘', '花西子 蜜粉饼', '资生堂 防晒霜', '科颜氏 高保湿面霜'],
    '食品生鲜': ['三只松鼠 坚果礼盒', '良品铺子 零食大礼包', '蒙牛 特仑苏牛奶', '五粮液 52度白酒', '伊利 安慕希酸奶', '农夫山泉 矿泉水', '周黑鸭 卤味礼盒', '来伊份 肉脯', '奥利奥 饼干', '百草味 每日坚果'],
    '家居家装': ['宜家 书桌', 'MUJI 收纳盒', '网易严选 乳胶枕', '水星家纺 四件套', '立邦 乳胶漆', '公牛 插线板', '张小泉 厨房刀具', '天堂 晴雨伞', '得力 文具套装', '乐扣 保鲜盒'],
    '运动户外': ['安踏 跑鞋', '探路者 冲锋衣', '迪卡侬 山地车', 'YONEX 羽毛球拍', '斯伯丁 篮球', 'Keep 瑜伽垫', '牧高笛 帐篷', '挪客 睡袋', '骆驼 登山包', '匹克 太极跑鞋'],
    '图书文娱': ['三体 全套', '人类简史', 'Python编程从入门到实践', '活着 余华', '百年孤独', '小王子', '哈利波特 全集', '新华字典 第12版', '红楼梦', '鬼灭之刃 漫画'],
    '母婴玩具': ['乐高 机械组', '宝宝金水 沐浴露', '花王 纸尿裤', '爱他美 奶粉', '迪士尼 玩偶', '贝亲 奶瓶', '费雪 早教玩具', '泡泡玛特 盲盒', '好孩子 婴儿车', '小熊 辅食机'],
}

USERS = 1000
TOTAL_PRODUCTS = 0
for cat_name, names in REAL_PRODUCTS.items():
    for pname in names:
        price = round(random.uniform(29, 5999), 2)
        orig = round(price * random.uniform(1.1, 2.5), 2) if random.random() > 0.4 else None
        stock = random.randint(10, 2000)
        sales = random.randint(0, 5000)
        cat_id = next(i for i, (n, _) in enumerate(REAL_CATEGORIES, 1) if n == cat_name)
        cur.execute(
            "INSERT INTO product (name, category_id, price, original_price, stock, sales, views, status, is_deleted, subtitle) VALUES (%s,%s,%s,%s,%s,%s,%s,1,0,%s)",
            (pname, cat_id, price, orig, stock, sales, random.randint(100, 20000), f"正品{cat_name}热卖")
        )
    TOTAL_PRODUCTS += len(names)
print(f"✓ {TOTAL_PRODUCTS} 个真实商品")

# Users
print(f"生成 {USERS} 个用户...")
for i in range(1, USERS + 1):
    phones = ['138', '139', '150', '151', '186', '187', '188']
    phone = random.choice(phones) + ''.join(str(random.randint(0, 9)) for _ in range(8))
    cur.execute(
        "INSERT INTO user (username, password_hash, nickname, phone, gender) VALUES (%s,%s,%s,%s,%s)",
        (f"u{i:06d}", "$2b$12$FAKE", f"用户{i:06d}", phone, random.randint(0, 2))
    )
    if i % 500 == 0: c.commit()
c.commit()
print(f"✓ {USERS} 个用户")

# Behavior events
print("生成 50万 行为事件...")
now = datetime.utcnow()
batch = []
pids = list(range(1, TOTAL_PRODUCTS + 1))
for i in range(500000):
    uid = random.randint(1, USERS)
    btype = random.choices([1,2,3,4,5,6,7], weights=[35,15,5,12,8,15,10], k=1)[0]
    pid = random.choice(pids)
    ts = now - timedelta(seconds=random.randint(0, 30*86400))
    batch.append((uid, pid, btype, ts, None))
    if len(batch) >= 5000:
        cur.executemany("INSERT INTO behavior_log (user_id,product_id,behavior_type,created_at,amount) VALUES (%s,%s,%s,%s,%s)", batch)
        c.commit(); batch = []
        if i % 100000 == 0: print(f"  进度: {i}/500000")
if batch:
    cur.executemany("INSERT INTO behavior_log (user_id,product_id,behavior_type,created_at,amount) VALUES (%s,%s,%s,%s,%s)", batch)
    c.commit()
print("✓ 500000 行为事件")

# Orders  
print("生成 3000 订单...")
for i in range(3000):
    uid = random.randint(1, USERS)
    ono = now.strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:8] + str(i)
    amt = round(random.uniform(30, 8000), 2)
    ts = now - timedelta(seconds=random.randint(0, 30*86400))
    cur.execute(
        "INSERT INTO `order` (order_no,user_id,total_amount,pay_amount,receiver_name,receiver_phone,receiver_address,status,pay_time,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (ono, uid, amt, amt, "收货人", "13800138000", f"收货地址{random.randint(1,999)}号", random.choice([1,2,3]), ts, ts)
    )
    if i % 1500 == 0: c.commit()
c.commit()
print(f"✓ 3000 个订单")

# Order items
print("生成订单商品明细...")
for oid in range(1, 3001):
    n_items = random.randint(1, 4)
    for _ in range(n_items):
        pid = random.choice(pids)
        price = round(random.uniform(29, 999), 2)
        qty = random.randint(1, 3)
        cur.execute("INSERT INTO order_item (order_id,product_id,product_name,product_price,quantity,subtotal) VALUES (%s,%s,%s,%s,%s,%s)", 
                     (oid, pid, f'商品{pid}', price, qty, round(price * qty, 2)))
    if oid % 1500 == 0: c.commit()
c.commit()
print(f"✓ 订单商品明细")

c.close()
print("\n" + "=" * 50)
print(f"✅ 真实数据生成完毕！")
print(f"   分类: {len(REAL_CATEGORIES)}")
print(f"   商品: {TOTAL_PRODUCTS}")
print(f"   用户: {USERS}")
print(f"   行为: 500,000")
print(f"   订单: 3,000")
print(f"\n刷新 http://localhost:3000")
print("=" * 50)
