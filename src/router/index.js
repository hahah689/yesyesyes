// Frontend Vue Router configuration
import { createRouter, createWebHistory } from 'vue-router';
import { setupGuards } from './guards';

const routes = [
  // Shopping frontend routes
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomePage.vue'),
  },
  {
    path: '/products',
    name: 'ProductList',
    component: () => import('@/views/ProductList.vue'),
  },
  {
    path: '/products/:id',
    name: 'ProductDetail',
    component: () => import('@/views/ProductDetail.vue'),
  },
  {
    path: '/cart',
    name: 'ShoppingCart',
    component: () => import('@/views/ShoppingCart.vue'),
  },
  {
    path: '/checkout',
    name: 'Checkout',
    component: () => import('@/views/Checkout.vue'),
  },
  {
    path: '/payment',
    name: 'Payment',
    component: () => import('@/views/Payment.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
  },
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('@/views/admin/AdminLogin.vue'),
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
  },
  {
    path: '/search',
    name: 'Search',
    component: () => import('@/views/Search.vue'),
  },
  // Admin backend routes
  {
    path: '/admin',
    redirect: '/admin/dashboard',
  },
  {
    path: '/admin/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/admin/Dashboard.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst', 'operator'] },
  },
  {
    path: '/admin/analytics',
    name: 'Analytics',
    component: () => import('@/views/admin/Analytics.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst'] },
  },
  {
    path: '/admin/users',
    name: 'UserGroups',
    component: () => import('@/views/admin/UserGroups.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst'] },
  },
  {
    path: '/admin/recommendations',
    name: 'Recommendations',
    component: () => import('@/views/admin/Recommendations.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst'] },
  },
  {
    path: '/admin/reports',
    name: 'DataExport',
    component: () => import('@/views/admin/DataExport.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst'] },
  },
  {
    path: '/admin/products',
    name: 'ProductManagement',
    component: () => import('@/views/admin/ProductManagement.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/admins',
    name: 'AdminUsers',
    component: () => import('@/views/admin/AdminUsers.vue'),
    meta: { requiresAuth: true, roles: ['admin'] },
  },
  {
    path: '/admin/operator',
    name: 'OperatorDashboard',
    component: () => import('@/views/admin/OperatorDashboard.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'operator'] },
  },
  {
    path: '/admin/ai',
    name: 'AIAssistant',
    component: () => import('@/views/admin/AIAssistant.vue'),
    meta: { requiresAuth: true, roles: ['admin', 'analyst'] },
  },
  // Error pages
  {
    path: '/403',
    name: 'Forbidden',
    component: () => import('@/views/Forbidden.vue'),
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

setupGuards(router);
export default router;
