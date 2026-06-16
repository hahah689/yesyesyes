<template>
  <div class="search-page">
    <div class="search-bar"><el-input v-model="keyword" placeholder="搜索商品" size="large" @keyup.enter="search" /></div>
    <div class="product-grid" v-if="results.length > 0">
      <el-card v-for="p in results" :key="p.id" @click="$router.push(`/products/${p.id}`)">
        <div class="p-image">📦</div><div class="p-name">{{ p.name }}</div><div class="p-price">¥{{ p.price }}</div>
      </el-card>
    </div>
    <el-empty v-if="searched && results.length === 0" description="没有找到相关商品" />
  </div>
</template>

<script setup>
import { ref } from 'vue';
import apiClient from '@/utils/api';
import { track } from '@/utils/behavior-tracker';

const keyword = ref('');
const results = ref([]);
const searched = ref(false);

async function search() {
  if (!keyword.value.trim()) return;
  track('search', { keyword: keyword.value });
  searched.value = true;
  const res = await apiClient.get('/products', { params: { keyword: keyword.value, page_size: 20 } });
  results.value = res?.products || [];
}
</script>

<style scoped>
.search-bar { max-width: 600px; margin: 0 auto 24px; }
.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
.p-image { height: 160px; display: flex; align-items: center; justify-content: center; font-size: 40px; background: #f0f0f0; border-radius: 8px; }
.p-name { font-size:13px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.p-price { color:#e94560; font-weight:bold; }
</style>
