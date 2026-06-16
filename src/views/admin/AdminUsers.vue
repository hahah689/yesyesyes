<template>
  <div><h3>系统管理 - 后台用户</h3>
    <el-table :data="admins" border style="margin-top:16px">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column label="角色" width="120"><template #default="{row}">{{ row.role===1?'超级管理员':'普通管理员' }}</template></el-table-column>
      <el-table-column label="状态" width="100"><template #default="{row}"><el-tag :type="row.status===1?'success':'danger'">{{ row.status===1?'正常':'禁用' }}</el-tag></template></el-table-column>
      <el-table-column label="操作" width="200"><template #default="{row}"><el-button size="small" @click="toggle(row)">{{ row.status===1?'禁用':'启用' }}</el-button><el-button size="small" type="warning" @click="resetPw(row)">重置密码</el-button></template></el-table-column>
    </el-table>
  </div>
</template>
<script setup>
import { ref, onMounted } from 'vue'; import apiClient from '@/utils/api'; import { ElMessage } from 'element-plus';
const admins=ref([]);
async function load(){admins.value=await apiClient.get('/admin/users')||[];}
async function toggle(a){await apiClient.put(`/admin/users/${a.id}/toggle`);ElMessage.success('已更新');load();}
async function resetPw(a){await apiClient.post(`/admin/users/${a.id}/reset-password`);ElMessage.success('密码重置为123456');}
onMounted(load);
</script>
