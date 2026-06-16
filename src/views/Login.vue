<template>
  <div class="login-page">
    <el-card class="login-card" shadow="always">
      <h2>消费者登录</h2>
      <el-form>
        <el-form-item label="手机号"><el-input v-model="phone" placeholder="请输入11位手机号" maxlength="11" /></el-form-item>
        <el-button type="danger" size="large" style="width:100%" @click="login">模拟登录</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';
import { setToken, setUserInfo } from '@/utils/auth';

const router = useRouter();
const phone = ref('');

async function login() {
  if (phone.value.length !== 11) { ElMessage.error('请输入正确的手机号'); return; }
  try {
    const res = await apiClient.post('/auth/consumer/login', { phone: phone.value });
    setToken(res.token);
    setUserInfo(res.user);
    ElMessage.success('登录成功');
    const redirect = localStorage.getItem('redirect_after_login') || '/';
    localStorage.removeItem('redirect_after_login');
    router.push(redirect);
  } catch (e) { ElMessage.error('登录失败'); }
}
</script>

<style scoped>
.login-page { display: flex; justify-content: center; align-items: center; min-height: 60vh; }
.login-card { width: 400px; }
.login-card h2 { text-align: center; margin-bottom: 24px; }
</style>
