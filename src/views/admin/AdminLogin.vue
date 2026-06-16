<template>
  <div class="admin-login-page">
    <el-card class="login-card" shadow="always">
      <h2>🔐 管理后台</h2>
      <el-form :model="form" @submit.prevent="login">
        <el-form-item><el-input v-model="form.username" placeholder="请输入用户名" size="large" /></el-form-item>
        <el-form-item><el-input v-model="form.password" type="password" placeholder="请输入密码" size="large" show-password @keyup.enter="login" /></el-form-item>
        <el-button type="danger" size="large" style="width:100%" :loading="loading" @click="login">登 录</el-button>
      </el-form>
      <el-divider />
      <p style="color:#999;font-size:13px;text-align:center">
        超级管理员：admin / 123456<br/>
        数据分析师：analyst1 / 123456<br/>
        运营人员：operator1 / 123456
      </p>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';
import { setToken, setUserInfo } from '@/utils/auth';

const loading = ref(false);
const form = ref({ username: 'admin', password: '123456' });

async function login() {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请输入用户名和密码'); return;
  }
  loading.value = true;
  try {
    const res = await apiClient.post('/auth/admin/login', form.value);
    setToken(res.token);
    setUserInfo(res.user);
    ElMessage.success('登录成功，正在跳转...');
    setTimeout(() => { window.location.href = '/admin/dashboard'; }, 500);
  } catch (e) {
    ElMessage.error('用户名或密码错误');
  } finally {
    loading.value = false;
  }
}
</script>
<｜｜DSML｜｜parameter name="explanation" string="true">优化管理后台登录页：移除依赖的图标组件、显示三组账号密码、回车登录

<style scoped>
.admin-login-page { min-height: 100vh; display: flex; justify-content: center; align-items: center; background: linear-gradient(135deg, #667eea, #764ba2); }
.login-card { width: 400px; }
.login-card h2 { text-align: center; margin-bottom: 24px; color: #333; }
.hint { text-align: center; color: #999; font-size: 13px; margin-top: 12px; }
</style>
