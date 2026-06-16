<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="sidebar-logo">{{ roleLabel }}</div>
      <el-menu :default-active="route.path" router background-color="#1E1B4B" text-color="#A5B4FC" active-text-color="#C7D2FE">
        <el-menu-item index="/admin/dashboard"><el-icon><DataAnalysis /></el-icon>数据大屏</el-menu-item>
        <template v-if="userRole !== 'operator'">
          <el-menu-item index="/admin/analytics"><el-icon><TrendCharts /></el-icon>行为分析</el-menu-item>
          <el-menu-item index="/admin/users"><el-icon><User /></el-icon>用户画像</el-menu-item>
          <el-menu-item index="/admin/recommendations"><el-icon><MagicStick /></el-icon>推荐管理</el-menu-item>
          <el-menu-item index="/admin/reports"><el-icon><Document /></el-icon>报告导出</el-menu-item>
          <el-menu-item index="/admin/ai"><el-icon><ChatDotRound /></el-icon>AI经营助手</el-menu-item>
        </template>
        <template v-if="userRole === 'operator'">
          <el-menu-item index="/admin/operator"><el-icon><Promotion /></el-icon>运营工作台</el-menu-item>
        </template>
        <template v-if="userRole === 'admin'">
          <el-menu-item index="/admin/products"><el-icon><Goods /></el-icon>商品管理</el-menu-item>
          <el-menu-item index="/admin/admins"><el-icon><Setting /></el-icon>系统管理</el-menu-item>
        </template>
      </el-menu>
      <div class="sidebar-footer">
        <el-avatar :size="28" :src="userData?.avatar" style="margin-right:6px;vertical-align:middle">{{ (userData?.real_name || userData?.username || '管').charAt(0) }}</el-avatar>
        <span style="color:#888;font-size:12px">{{ userData?.real_name || userData?.username }}</span>
        <el-button text style="color:#999;margin-left:8px" @click="logout">退出</el-button>
      </div>
    </aside>
    <main class="admin-main">
      <header class="admin-header">
        <h3>{{ pageTitle }}</h3>
        <el-tag :type="tagType">{{ roleLabel }}</el-tag>
      </header>
      <div class="admin-content"><slot /></div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { DataAnalysis, TrendCharts, User, MagicStick, Document, Goods, Setting, Promotion, ChatDotRound } from '@element-plus/icons-vue';
import { getUserInfo, removeToken } from '@/utils/auth';

const route = useRoute();
const router = useRouter();
const userData = getUserInfo();
// Auto-fix: if old login data has no role_name, derive from role number
if (userData && !userData.role_name && userData.role) {
  const map = {1:'admin',2:'analyst',3:'operator'};
  userData.role_name = map[userData.role] || 'analyst';
}
const user = ref(userData);
const userRole = computed(() => user.value?.role_name || 'analyst');
const roleLabel = computed(() => ({admin:'超级管理员',analyst:'数据分析师',operator:'运营人员'})[userRole.value] || '管理后台');
const tagType = computed(() => ({admin:'danger',analyst:'warning',operator:'info'})[userRole.value] || 'success');

const titles = {
  '/admin/dashboard': '数据大屏',
  '/admin/analytics': '行为分析',
  '/admin/users': '用户画像',
  '/admin/recommendations': '推荐管理',
  '/admin/reports': '报告导出',
  '/admin/products': '商品管理',
  '/admin/admins': '系统管理',
  '/admin/ai': 'AI经营助手',
};
const pageTitle = computed(() => titles[route.path] || '管理后台');

function logout() {
  removeToken();
  router.push('/admin/login');
}
</script>

<style>
.admin-layout { display: flex; min-height: 100vh; }
.admin-sidebar { width: 220px; background: linear-gradient(180deg, #1E1B4B 0%, #312E81 100%); display: flex; flex-direction: column; }
.sidebar-logo { background: linear-gradient(135deg, #A5B4FC, #C7D2FE); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 18px; font-weight: 800; padding: 22px; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.08); letter-spacing: 2px; }
.admin-sidebar .el-menu { border-right: none; flex: 1; }
.sidebar-footer { padding: 16px; text-align: center; border-top: 1px solid rgba(255,255,255,0.08); }
.admin-main { flex: 1; display: flex; flex-direction: column; background: #F1F5F9; }
.admin-header { background: #fff; padding: 16px 28px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 1px 3px rgba(0,0,0,0.04); border-bottom: 1px solid #E2E8F0; }
.admin-header h3 { font-size: 18px; font-weight: 700; color: #1E293B; }
.admin-content { flex: 1; padding: 24px 28px; overflow-y: auto; }
</style>
