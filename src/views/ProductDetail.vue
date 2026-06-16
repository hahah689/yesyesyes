<template>
  <div class="product-detail">
    <div v-if="product" class="detail-container">
      <div class="product-image-section">
        <div class="main-image">
          <img :src="getProductImage(product)" :alt="product.name" />
        </div>
      </div>
      <div class="product-info">
        <h1>{{ product.name }}</h1>
        <div class="price-row">
          <span class="current-price">¥{{ product.price }}</span>
          <span v-if="product.original_price" class="original-price">¥{{ product.original_price }}</span>
        </div>
        <div class="stock">库存: {{ product.stock }} 件 | 已售: {{ product.sales }}</div>
        <div class="description" v-html="product.detail || product.description"></div>
        <div class="actions">
          <el-input-number v-model="quantity" :min="1" :max="product.stock" />
          <el-button type="danger" size="large" @click="addToCart">加入购物车</el-button>
          <el-button type="primary" size="large" @click="buyNow">立即购买</el-button>
          <el-button :type="favorited?'warning':''" size="large" @click="toggleFav">{{ favorited ? '已收藏' : '收藏' }}</el-button>
        </div>
      </div>
    </div>

    <!-- You May Also Like -->
    <div class="section">
      <h3>你可能还喜欢</h3>
      <div class="product-grid">
        <div v-for="item in similarProducts" :key="item.id" class="sim-card" @click="$router.push(`/products/${item.id}`)">
          <div class="sim-img"><img :src="getProductImage(item)" :alt="item.name" loading="lazy" /></div>
          <div class="p-name">{{ item.name }}</div>
          <div class="p-price">¥{{ Number(item.price).toFixed(2) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';
import { track } from '@/utils/behavior-tracker';
import { isAuthenticated } from '@/utils/auth';
import { getProductImage } from '@/utils/productImage';

const route = useRoute();
const router = useRouter();
const product = ref(null);
const similarProducts = ref([]);
const quantity = ref(1);
const favorited = ref(false);

onMounted(async () => {
  const id = route.params.id;
  try {
    const [detail, similar] = await Promise.all([
      apiClient.get(`/products/${id}`),
      apiClient.get(`/recommendations/similar/${id}`),
    ]);
    product.value = detail;
    similarProducts.value = similar?.products || [];
    track('view', { product_id: parseInt(id) });
  } catch { /* error shown by interceptor */ }
});

async function addToCart() {
  if (!isAuthenticated()) {
    localStorage.setItem('redirect_after_login', router.currentRoute.value.fullPath);
    router.push('/login');
    return;
  }
  if (!product.value?.id) {
    ElMessage.error('商品信息加载中，请稍后再试');
    return;
  }
  try {
    await apiClient.post('/cart/add', { product_id: product.value.id, quantity: quantity.value });
    ElMessage.success('已加入购物车');
    track('cart', { product_id: product.value.id });
  } catch {
    // Error already shown by interceptor, provide fallback guidance
    ElMessage({ message: '请确认已登录消费者账号后重试', type: 'warning', duration: 4000 });
  }
}

async function toggleFav() {
  if (!isAuthenticated()) { router.push('/login'); return; }
  const r = await apiClient.post(`/favorites/${product.value.id}`);
  favorited.value = r.favorited;
  ElMessage.success(r.favorited ? '已收藏' : '已取消收藏');
}
function buyNow() {
  addToCart();
  setTimeout(() => window.location.href = '/checkout', 500);
}
</script>

<style scoped>
.detail-container { display: flex; gap: 40px; }
.product-image-section { flex: 0 0 420px; }
.main-image { width: 100%; height: 420px; background: #F8FAFC; border-radius: 16px; overflow: hidden; }
.main-image img { width: 100%; height: 100%; object-fit: cover; }
.product-info { flex: 1; }
.product-info h1 { font-size: 26px; font-weight: 700; color: #1E293B; margin-bottom: 16px; }
.price-row { margin-bottom: 14px; display: flex; align-items: baseline; gap: 12px; }
.current-price { font-size: 32px; color: #F43F5E; font-weight: 800; }
.original-price { font-size: 16px; color: #94A3B8; text-decoration: line-through; }
.stock { color: #64748B; margin-bottom: 20px; font-size: 14px; }
.description { color: #475569; line-height: 1.9; margin-bottom: 24px; }
.actions { display: flex; gap: 12px; align-items: center; }
.section { margin-top: 48px; }
.section h3 { font-size: 22px; font-weight: 700; color: #1E293B; margin-bottom: 20px; }
.product-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.sim-card { background: #fff; border-radius: 12px; overflow: hidden; cursor: pointer; border: 1px solid #E2E8F0; transition: all 0.25s; }
.sim-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.06); }
.sim-img { height: 140px; overflow: hidden; background: #F8FAFC; }
.sim-img img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.3s; }
.sim-card:hover .sim-img img { transform: scale(1.05); }
.p-name { font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; padding: 8px 10px 0; color: #334155; }
.p-price { color: #F43F5E; font-weight: 700; font-size: 15px; padding: 4px 10px 10px; }
@media (max-width: 768px) { .detail-container { flex-direction: column; } .product-image-section { flex: 0 0 auto; } .main-image { height: 300px; } .product-grid { grid-template-columns: repeat(2, 1fr); } }
</style>
