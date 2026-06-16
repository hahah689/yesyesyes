<template>
  <template v-if="isLoginPage">
    <router-view />
  </template>
  <DefaultLayout v-else-if="!isAdmin">
    <router-view />
  </DefaultLayout>
  <AdminLayout v-else>
    <router-view />
  </AdminLayout>
</template>

<script setup>
import { computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import DefaultLayout from '@/components/layout/DefaultLayout.vue';
import AdminLayout from '@/components/layout/AdminLayout.vue';

const route = useRoute();
const router = useRouter();
const isLoginPage = computed(() => route.path === '/admin/login');
const isAdmin = computed(() => route.path.startsWith('/admin') && route.path !== '/admin/login');

onMounted(() => {
  // Admin port auto-redirect to dashboard
  if (window.location.port === '3001' && route.path === '/') {
    router.replace('/admin/dashboard');
  }
});
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
</style>
