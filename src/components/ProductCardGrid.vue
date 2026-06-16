<template>
  <div class="product-grid">
    <div v-for="product in products" :key="product.id" class="product-card" @click="$router.push(`/products/${product.id}`)">
      <div class="card-image">
        <img :src="getProductImage(product)" :alt="product.name" loading="lazy" />
        <div class="card-badge" v-if="product.sales > 1000">热销</div>
      </div>
      <div class="card-body">
        <div class="card-name">{{ product.name }}</div>
        <div class="card-price">¥{{ Number(product.price).toFixed(2) }}</div>
        <div class="card-meta">
          <span class="card-sales">已售 {{ product.sales || 0 }}</span>
        </div>
      </div>
    </div>
    <div v-if="products.length === 0" class="empty-state">
      <span>暂无商品</span>
    </div>
  </div>
</template>

<script setup>
import { getProductImage } from '@/utils/productImage';

defineProps({
  products: { type: Array, default: () => [] },
});
</script>

<style scoped>
.product-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
.product-card { background: #fff; border-radius: 14px; overflow: hidden; cursor: pointer; border: 1px solid #E2E8F0; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); }
.product-card:hover { transform: translateY(-6px); box-shadow: 0 16px 40px rgba(0,0,0,0.08); border-color: transparent; }
.card-image { position: relative; width: 100%; height: 220px; overflow: hidden; background: #F8FAFC; }
.card-image img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.4s; }
.product-card:hover .card-image img { transform: scale(1.06); }
.card-badge { position: absolute; top: 10px; right: 10px; background: linear-gradient(135deg, #F43F5E, #EC4899); color: #fff; font-size: 11px; padding: 3px 10px; border-radius: 10px; font-weight: 600; }
.card-body { padding: 14px 16px 16px; }
.card-name { font-size: 14px; font-weight: 500; color: #1E293B; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; margin-bottom: 8px; }
.card-price { font-size: 22px; font-weight: 700; color: #F43F5E; margin-bottom: 6px; }
.card-meta { display: flex; align-items: center; }
.card-sales { font-size: 12px; color: #94A3B8; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 60px; color: #94A3B8; }

@media (max-width: 1024px) { .product-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 768px) { .product-grid { grid-template-columns: repeat(2, 1fr); } .card-image { height: 160px; } }
@media (max-width: 480px) { .product-grid { grid-template-columns: repeat(2, 1fr); gap: 10px; } .card-image { height: 140px; } }
</style>
