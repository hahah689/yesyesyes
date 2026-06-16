<template>
  <div class="product-list-page">
    <div class="filters-bar">
      <div class="filters-left">
        <el-select v-model="categoryId" placeholder="全部分类" clearable @change="reload" class="filter-item">
          <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
        </el-select>
        <el-input-number v-model="minPrice" :min="0" placeholder="¥ 最低" controls-position="right" @change="reload" class="filter-price" />
        <span class="price-divider">—</span>
        <el-input-number v-model="maxPrice" :min="0" placeholder="¥ 最高" controls-position="right" @change="reload" class="filter-price" />
      </div>
      <div class="filters-right">
        <el-radio-group v-model="sortBy" @change="reload" size="small">
          <el-radio-button value="sales">综合排序</el-radio-button>
          <el-radio-button value="price">价格</el-radio-button>
          <el-radio-button value="created_at">最新</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <div class="product-grid" v-if="products.length > 0">
      <div v-for="product in products" :key="product.id" class="product-card" @click="$router.push(`/products/${product.id}`)">
        <div class="card-image">
          <img :src="getProductImage(product)" :alt="product.name" loading="lazy" />
          <div class="card-badge" v-if="product.sales > 800">热</div>
        </div>
        <div class="card-body">
          <div class="card-name">{{ product.name }}</div>
          <div class="card-price">¥{{ Number(product.price).toFixed(2) }}</div>
          <div class="card-meta">已售 {{ product.sales || 0 }}</div>
        </div>
      </div>
    </div>
    <el-empty v-else description="暂无符合条件的商品" />

    <div class="pagination-wrap" v-if="total > pageSize">
      <el-pagination v-model:current-page="page" :page-size="pageSize" :total="total" @current-change="loadProducts" background layout="prev, pager, next" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import apiClient from '@/utils/api';
import { track } from '@/utils/behavior-tracker';
import { getProductImage } from '@/utils/productImage';

const route = useRoute();
const categories = ref([]);
const products = ref([]);
const total = ref(0);
const page = ref(1);
const pageSize = 20;
const categoryId = ref(null);
const minPrice = ref(null);
const maxPrice = ref(null);
const sortBy = ref('sales');

function reload() { page.value = 1; loadProducts(); }

async function loadProducts() {
  const params = { page: page.value, page_size: pageSize, sort_by: sortBy.value };
  if (categoryId.value) params.category_id = categoryId.value;
  if (minPrice.value) params.min_price = minPrice.value;
  if (maxPrice.value) params.max_price = maxPrice.value;
  try {
    const res = await apiClient.get('/products', { params });
    products.value = res.products || [];
    total.value = res.total || 0;
    track('click', { source_page: 'product_list' });
  } catch (e) {}
}

onMounted(async () => {
  try {
    const catRes = await apiClient.get('/products/categories/all');
    categories.value = catRes || [];
  } catch (e) {}
});

watch(() => route.query.category_id, (newVal) => {
  categoryId.value = newVal ? parseInt(newVal) : null;
  page.value = 1;
  loadProducts();
}, { immediate: true });
</script>

<style scoped>
.filters-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; background: #fff; padding: 16px 20px; border-radius: 12px; margin-bottom: 20px; border: 1px solid #E2E8F0; }
.filters-left { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-item { width: 160px; }
.filter-price { width: 130px; }
.price-divider { color: #94A3B8; }
.product-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
.product-card { background: #fff; border-radius: 14px; overflow: hidden; cursor: pointer; border: 1px solid #E2E8F0; transition: all 0.3s; }
.product-card:hover { transform: translateY(-6px); box-shadow: 0 16px 40px rgba(0,0,0,0.08); border-color: transparent; }
.card-image { position: relative; height: 220px; overflow: hidden; background: #F8FAFC; }
.card-image img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.4s; }
.product-card:hover .card-image img { transform: scale(1.06); }
.card-badge { position: absolute; top: 8px; right: 8px; background: linear-gradient(135deg, #F43F5E, #EC4899); color: #fff; font-size: 11px; width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; }
.card-body { padding: 14px 16px 16px; }
.card-name { font-size: 14px; font-weight: 500; color: #1E293B; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; margin-bottom: 8px; }
.card-price { font-size: 20px; font-weight: 700; color: #F43F5E; margin-bottom: 4px; }
.card-meta { font-size: 12px; color: #94A3B8; }
.pagination-wrap { margin-top: 32px; display: flex; justify-content: center; }

@media (max-width: 1024px) { .product-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 768px) { .product-grid { grid-template-columns: repeat(2, 1fr); gap: 12px; } .card-image { height: 160px; } .filters-bar { flex-direction: column; align-items: stretch; } }
@media (max-width: 480px) { .product-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; } .card-image { height: 140px; } }
</style>
