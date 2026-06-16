<template>
  <div class="site-layout">
    <!-- Top Header -->
    <header class="top-header">
      <div class="header-inner">
        <router-link to="/" class="logo">🛒 智能零售</router-link>
        <div class="search-bar">
          <el-input v-model="searchWord" placeholder="搜索你想要的商品..." size="large" @keyup.enter="doSearch">
            <template #append><el-button @click="doSearch"><el-icon><Search /></el-icon></el-button></template>
          </el-input>
        </div>
        <div class="header-icons">
          <router-link to="/cart" class="cart-btn">
            <el-badge :value="cartCount" :hidden="!cartCount">
              <el-icon size="28"><ShoppingCart /></el-icon>
            </el-badge>
          </router-link>
          <template v-if="user">
            <el-dropdown @command="handleUserCmd">
              <span class="user-name">{{ user.nickname || '用户' }}</span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="orders">我的订单</el-dropdown-item>
                  <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <router-link to="/login" class="login-link">登录 / 注册</router-link>
          </template>
        </div>
      </div>
    </header>

    <!-- Category Nav -->
    <nav class="cat-nav">
      <div class="cat-nav-inner">
        <span class="cat-label">全部分类</span>
        <router-link v-for="cat in categories" :key="cat.id" :to="'/products?category_id=' + cat.id" class="cat-link">{{ cat.name }}</router-link>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="main-content">
      <slot />
    </main>

    <!-- Footer -->
    <footer class="site-footer">
      <p>智能零售用户行为分析系统 © 2026</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { Search, ShoppingCart, User } from '@element-plus/icons-vue';
import apiClient from '@/utils/api';
import { getUserInfo, removeToken, isAuthenticated } from '@/utils/auth';
import { track } from '@/utils/behavior-tracker';

const router = useRouter();
const route = useRoute();
const searchWord = ref('');
const categories = ref([]);
const cartCount = ref(0);
const user = ref(getUserInfo());

// Re-check user info on every route change (after login/logout)
watch(() => route.fullPath, () => {
  user.value = getUserInfo();
  if (isAuthenticated()) {
    apiClient.get('/cart').then(res => { cartCount.value = res?.items?.length || 0; }).catch(() => {});
  } else {
    cartCount.value = 0;
  }
});

onMounted(async () => {
  try {
    const res = await apiClient.get('/products/categories/all');
    categories.value = res || [];
  } catch (e) {}
  if (isAuthenticated()) {
    try {
      const cartRes = await apiClient.get('/cart');
      cartCount.value = cartRes?.items?.length || 0;
    } catch (e) {}
  }
});

function doSearch() {
  if (searchWord.value.trim()) {
    track('search', { keyword: searchWord.value });
    router.push('/search?q=' + encodeURIComponent(searchWord.value));
  }
}

function handleUserCmd(cmd) {
  if (cmd === 'logout') {
    removeToken();
    user.value = null;
    cartCount.value = 0;
    router.push('/');
  } else if (cmd === 'profile' || cmd === 'orders') {
    router.push('/profile');
  }
}
</script>

<style scoped>
.site-layout { min-height: 100vh; display: flex; flex-direction: column; background: #f5f5f5; }
.top-header { background: #fff; border-bottom: 1px solid #eee; height: 60px; position: sticky; top: 0; z-index: 100; }
.header-inner { max-width: 1200px; margin: 0 auto; display: flex; align-items: center; height: 100%; padding: 0 20px; gap: 20px; }
.logo { font-size: 22px; font-weight: bold; background: linear-gradient(135deg, #ff6b6b, #ff8e53); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-decoration: none; white-space: nowrap; }
.search-bar { flex: 1; max-width: 500px; }
.header-icons { display: flex; align-items: center; gap: 20px; }
.cart-btn { color: #333; position: relative; }
.user-name { cursor: pointer; color: #ff6b6b; font-weight: 500; }
.login-link { color: #ff6b6b; text-decoration: none; font-weight: bold; }
.cat-nav { background: #ff6b6b; height: 40px; }
.cat-nav-inner { max-width: 1200px; margin: 0 auto; display: flex; align-items: center; height: 100%; padding: 0 20px; gap: 8px; overflow-x: auto; }
.cat-label { color: #fff; font-weight: bold; margin-right: 12px; white-space: nowrap; }
.cat-link { color: rgba(255,255,255,0.9); text-decoration: none; font-size: 13px; padding: 4px 8px; border-radius: 4px; white-space: nowrap; }
.cat-link:hover { background: rgba(255,255,255,0.2); color: #fff; }
.main-content { flex: 1; max-width: 1200px; margin: 0 auto; width: 100%; padding: 16px 20px; }
.site-footer { background: #333; color: #999; text-align: center; padding: 20px; font-size: 13px; margin-top: auto; }
@media (max-width: 768px) { .search-bar { display: none; } .cat-nav { overflow-x: auto; } .logo { font-size: 16px; } }
</style>
