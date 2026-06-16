<template>
  <div class="register-page">
    <el-card class="register-card" shadow="always">
      <h2>注册</h2>
      <el-form>
        <el-form-item label="昵称"><el-input v-model="nickname" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="phone" maxlength="11" /></el-form-item>
        <el-button type="danger" size="large" style="width:100%" @click="register">注册</el-button>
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
const nickname = ref('');
const phone = ref('');

async function register() {
  try {
    const res = await apiClient.post('/auth/register', { nickname: nickname.value, phone: phone.value });
    setToken(res.token);
    setUserInfo(res.user);
    ElMessage.success('注册成功');
    router.push('/');
  } catch (e) { ElMessage.error('注册失败'); }
}
</script>

<style scoped>
.register-page { display: flex; justify-content: center; align-items: center; min-height: 60vh; }
.register-card { width: 400px; }
.register-card h2 { text-align: center; margin-bottom: 24px; }
</style>
