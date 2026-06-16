<template>
  <div class="shopping-cart">
    <h2>购物车</h2>
    <div v-if="cart.items && cart.items.length > 0">
      <el-table :data="cart.items" @selection-change="()=>{}">
        <el-table-column width="50">
          <template #default="{row}">
            <el-checkbox :model-value="!!row.is_checked" @change="toggleCheck(row)" />
          </template>
        </el-table-column>
        <el-table-column label="商品信息" width="320">
          <template #default="{row}">
            <div style="display:flex;align-items:center;gap:8px">
              <img :src="getProductImage(row, 120)" style="width:60px;height:60px;object-fit:cover;border-radius:4px" />
              <span>{{ row.product_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="单价" width="100"><template #default="{row}">¥{{ row.price }}</template></el-table-column>
        <el-table-column label="数量" width="150">
          <template #default="{row}">
            <el-input-number v-model="row.quantity" :min="1" :max="row.stock||99" size="small" @change="updateQty(row)" />
          </template>
        </el-table-column>
        <el-table-column label="小计" width="120"><template #default="{row}">¥{{ row.subtotal.toFixed(2) }}</template></el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{row}"><el-button type="danger" size="small" @click="removeItem(row)">删除</el-button></template>
        </el-table-column>
      </el-table>
      <div class="cart-footer">
        <el-checkbox v-model="allChecked" @change="checkAll">全选</el-checkbox>
        <span>已选 <b>{{ cart.checked_count || 0 }}</b> 件</span>
        <span>合计: <strong>¥{{ cart.total }}</strong></span>
        <el-button type="danger" size="large" :disabled="!cart.total" @click="$router.push('/checkout')">去结算</el-button>
      </div>
    </div>
    <el-empty v-else description="购物车是空的，去逛逛吧">
      <el-button type="primary" @click="$router.push('/')">去购物</el-button>
    </el-empty>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';
import { getProductImage } from '@/utils/productImage';

const cart = ref({ items: [], total: 0, checked_count: 0 });
const allChecked = ref(false);

onMounted(loadCart);

async function loadCart() {
  try {
    const res = await apiClient.get('/cart');
    cart.value = res || { items: [], total: 0, checked_count: 0 };
    allChecked.value = cart.value.items.length > 0 && cart.value.items.every(i => i.is_checked);
  } catch (e) {}
}

async function toggleCheck(row) {
  await apiClient.put(`/cart/check/${row.product_id}`);
  await loadCart();
}

async function checkAll(val) {
  await apiClient.put('/cart/check-all', { checked: val });
  await loadCart();
}

async function updateQty(row) {
  await apiClient.put('/cart/item', { product_id: row.product_id, quantity: row.quantity });
  await loadCart();
}

async function removeItem(row) {
  await apiClient.delete(`/cart/item/${row.product_id}`);
  ElMessage.success('已移除');
  await loadCart();
}
</script>

<style scoped>
.cart-footer { display: flex; justify-content: flex-end; align-items: center; gap: 20px; padding: 20px 0; }
.cart-footer strong { font-size: 24px; color: #e94560; }
@media (max-width: 768px) { .cart-footer { flex-direction: column; align-items: flex-end; } }
</style>
