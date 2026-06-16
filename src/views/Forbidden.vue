<template>
  <el-result icon="error" title="403" sub-title="没有访问权限">
    <template #extra><el-button @click="$router.push('/')">返回首页</el-button></template>
  </el-result>
</template>
