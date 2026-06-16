/**
 * Product image — uses loremflickr.com for reliable, keyword-matched product photos.
 * Each product gets a stable image based on its name keywords.
 */

// Product name → flickr keyword (longest-match-first)
const KEYWORD_MAP = [
  // Phones & Tablets (length-sorted for longest-match)
  ['iPhone', 'smartphone,apple'],
  ['Mate 60', 'smartphone,huawei'],
  ['MatePad', 'tablet,ipad'],
  ['MateBook', 'laptop,macbook'],
  ['小米14', 'smartphone,xiaomi'],
  ['OPPO', 'smartphone,oppo'],
  ['vivo', 'smartphone,vivo'],
  ['Galaxy', 'smartphone,samsung'],
  ['iPad', 'tablet,ipad'],
  ['AirPods', 'earphones,airpods'],
  ['Switch', 'nintendo,switch'],
  ['手环', 'smartwatch,fitness'],
  ['充电宝', 'powerbank,charger'],
  ['手机', 'smartphone'],

  // Laptops & Computers
  ['ThinkPad', 'thinkpad,laptop'],
  ['Surface', 'surface,laptop'],
  ['MacBook', 'macbook,laptop'],
  ['机械革命', 'laptop,gaming'],
  ['显示器', 'monitor,display'],
  ['打印机', 'printer,office'],
  ['U盘', 'usb,flashdrive'],
  ['硬盘', 'harddrive,storage'],
  ['罗技', 'mouse,logitech'],
  ['鼠标', 'mouse,computer'],

  // Audio
  ['索尼 WH', 'headphones,sony'],
  ['耳机', 'headphones,audio'],

  // Camera & Drone
  ['佳能', 'camera,canon'],
  ['DJI', 'drone,dji'],
  ['无人机', 'drone,quadcopter'],
  ['相机', 'camera,dslr'],

  // Shoes
  ['Jordan', 'airjordan,sneakers'],
  ['Ultraboost', 'adidas,runningshoes'],
  ['跑鞋', 'runningshoes,sneakers'],
  ['574', 'newbalance,sneakers'],
  ['篮球', 'basketball,sports'],
  ['运动鞋', 'sneakers,shoes'],
  ['鞋', 'shoes,fashion'],

  // Sports & Outdoor
  ['冲锋衣', 'jacket,outdoor'],
  ['山地车', 'mountainbike,cycling'],
  ['帐篷', 'tent,camping'],
  ['睡袋', 'sleepingbag,camping'],
  ['瑜伽', 'yoga,mat'],
  ['羽毛球', 'badminton,racket'],

  // Clothing
  ['西装', 'suit,blazer'],
  ['卫衣', 'hoodie,sweatshirt'],
  ['长裤', 'pants,trousers'],
  ['羽绒服', 'downjacket,winter'],
  ['防晒衣', 'jacket,uvprotection'],
  ['棒球帽', 'baseballcap,hat'],
  ['内衣', 'underwear,lingerie'],
  ['手提包', 'handbag,fashion'],
  ['包', 'bag,fashion'],
  ['衣', 'clothing,fashion'],

  // Skincare & Cosmetics
  ['SK-II', 'skincare,skii'],
  ['神仙水', 'skincare,essence'],
  ['兰蔻', 'lancome,cosmetics'],
  ['欧莱雅', 'loreal,cosmetics'],
  ['资生堂', 'shiseido,skincare'],
  ['科颜氏', 'kiehls,skincare'],
  ['纪梵希', 'givenchy,cosmetics'],
  ['花西子', 'cosmetics,makeup'],
  ['完美日记', 'makeup,cosmetics'],
  ['MAC', 'mac,lipstick'],
  ['口红', 'lipstick,makeup'],
  ['散粉', 'powder,makeup'],
  ['蜜粉', 'powder,makeup'],
  ['眼影', 'eyeshadow,makeup'],
  ['眼霜', 'eyecream,skincare'],
  ['面霜', 'cream,skincare'],
  ['防晒霜', 'sunscreen,skincare'],
  ['精华', 'serum,skincare'],
  ['护肤', 'skincare,beauty'],
  ['化妆', 'makeup,cosmetics'],

  // Food & Drinks
  ['坚果', 'nuts,snack'],
  ['矿泉水', 'water,bottle'],
  ['酸奶', 'yogurt,dairy'],
  ['饼干', 'cookies,biscuit'],
  ['卤味', 'food,chinese'],
  ['牛奶', 'milk,dairy'],
  ['零食', 'snack,food'],
  ['猪肉脯', 'jerky,snack'],
  ['肉脯', 'jerky,snack'],
  ['白酒', 'liquor,baijiu'],
  ['食品', 'food,delicious'],

  // Home
  ['插线板', 'powerstrip,electric'],
  ['枕头', 'pillow,bedding'],
  ['四件套', 'bedding,bedsheet'],
  ['书桌', 'desk,furniture'],
  ['收纳', 'storage,organizer'],
  ['保鲜盒', 'container,tupperware'],
  ['刀具', 'knife,kitchen'],
  ['文具', 'stationery,office'],
  ['吸尘器', 'vacuum,cleaner'],
  ['空调', 'airconditioner,home'],
  ['牙刷', 'toothbrush,electric'],
  ['微波炉', 'microwave,kitchen'],
  ['豆浆机', 'soymilk,kitchen'],
  ['电饭煲', 'ricecooker,kitchen'],
  ['扫地', 'robotvacuum,cleaner'],
  ['净化器', 'purifier,home'],
  ['破壁机', 'blender,kitchen'],

  // Books
  ['Python', 'book,python'],
  ['编程', 'book,coding'],
  ['哈利波特', 'book,harrypotter'],
  ['人类简史', 'book,history'],
  ['三体', 'book,scifi'],
  ['新华字典', 'dictionary,book'],
  ['百年孤独', 'book,novel'],
  ['活着', 'book,literature'],
  ['小王子', 'book,littleprince'],
  ['红楼梦', 'book,classic'],
  ['鬼灭', 'book,manga'],
  ['漫画', 'manga,comic'],
  ['书', 'book,reading'],

  // Toys & Baby
  ['泡泡玛特', 'blindbox,toy'],
  ['盲盒', 'blindbox,toy'],
  ['乐高', 'lego,bricks'],
  ['玩偶', 'doll,plush'],
  ['迪士尼', 'disney,toy'],
  ['玩具', 'toy,children'],
  ['婴儿', 'baby,product'],
  ['奶粉', 'baby,formula'],
  ['奶瓶', 'babybottle,baby'],
  ['纸尿裤', 'diaper,baby'],
  ['宝宝', 'baby,product'],
  ['早教', 'educational,toy'],

  // Keyboard
  ['键盘', 'keyboard,mechanical'],
];

// Fallback keywords per category
const CAT_FALLBACK = {
  1: 'smartphone', 2: 'laptop', 3: 'homeappliance', 4: 'fashion',
  5: 'cosmetics', 6: 'food', 7: 'furniture', 8: 'sports',
  9: 'book', 10: 'babyproduct',
};

export function getProductImage(product, size = 400) {
  const img = product?.main_image;
  if (img && !img.startsWith('data:') && img.startsWith('http')) {
    return img;
  }

  const name = (product?.name || '').toLowerCase();
  const cid = product?.category_id || 1;
  const id = product?.id || 1;

  let phrase = CAT_FALLBACK[cid] || 'product';

  // Longest keyword match first
  for (const [kw, p] of KEYWORD_MAP) {
    if (name.includes(kw.toLowerCase())) {
      phrase = p;
      break;
    }
  }

  const w = Math.min(size, 800);
  // Use product ID as lock seed for stable images per product
  return `https://loremflickr.com/${w}/${w}/${phrase}?lock=${id}`;
}

export function getProductThumb(product) {
  return getProductImage(product, 200);
}

export function getCategoryColor(cid) {
  const colors = {1:'#6366F1',2:'#8B5CF6',3:'#06B6D4',4:'#F43F5E',5:'#EC4899',6:'#F59E0B',7:'#10B981',8:'#3B82F6',9:'#A855F7',10:'#14B8A6'};
  return colors[cid] || '#94A3B8';
}
