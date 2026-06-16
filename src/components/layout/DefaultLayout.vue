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
              <el-avatar :size="32" :src="user.avatar" class="user-avatar">{{ (user.nickname || '用').charAt(0) }}</el-avatar>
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

    <!-- Smart Customer Service Widget -->
    <ChatWidget />
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { Search, ShoppingCart, User } from '@element-plus/icons-vue';
import apiClient from '@/utils/api';
import { getUserInfo, removeToken, isAuthenticated } from '@/utils/auth';
import { track } from '@/utils/behavior-tracker';
import ChatWidget from '@/components/ChatWidget.vue';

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
    track('search');
    router.push('/products?keyword=' + encodeURIComponent(searchWord.value));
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
.site-layout { min-height: 100vh; display: flex; flex-direction: column; background: #F1F5F9; }
.top-header { background: #fff; border-bottom: 1px solid #E2E8F0; height: 64px; position: sticky; top: 0; z-index: 100; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-inner { max-width: 1200px; margin: 0 auto; display: flex; align-items: center; height: 100%; padding: 0 20px; gap: 20px; }
.logo { font-size: 24px; font-weight: 800; background: linear-gradient(135deg, #6366F1, #8B5CF6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-decoration: none; white-space: nowrap; letter-spacing: 1px; }
.search-bar { flex: 1; max-width: 500px; }
.header-icons { display: flex; align-items: center; gap: 20px; }
.cart-btn { color: #475569; position: relative; transition: color 0.2s; }
.cart-btn:hover { color: #6366F1; }
.user-avatar { cursor: pointer; border: 2px solid #E2E8F0; }
.user-name { cursor: pointer; color: #6366F1; font-weight: 600; margin-left: 6px; }
.login-link { color: #6366F1; text-decoration: none; font-weight: 600; }
.cat-nav { background: linear-gradient(135deg, #6366F1, #4F46E5); min-height: 42px; }
.cat-nav-inner { max-width: 1200px; margin: 0 auto; display: flex; align-items: center; padding: 0 20px; gap: 4px; flex-wrap: wrap; }
.cat-label { color: #fff; font-weight: 700; margin-right: 16px; white-space: nowrap; line-height: 42px; font-size: 14px; }
.cat-link { color: rgba(255,255,255,0.9); text-decoration: none; font-size: 14px; padding: 6px 14px; border-radius: 6px; white-space: nowrap; display: inline-block; line-height: 30px; font-weight: 500; transition: all 0.2s; }
.cat-link:hover { background: rgba(255,255,255,0.18); color: #fff; }
.main-content { flex: 1; max-width: 1200px; margin: 0 auto; width: 100%; padding: 20px 20px 40px; }
.site-footer { background: #1E293B; color: #94A3B8; text-align: center; padding: 24px; font-size: 13px; margin-top: auto; }
@media (max-width: 768px) { .search-bar { display: none; } .cat-nav { overflow-x: auto; } .logo { font-size: 16px; } }
</style>
