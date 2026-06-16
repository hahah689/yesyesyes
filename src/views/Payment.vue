<template>
  <div class="payment"><el-result icon="success" title="支付成功"><template #sub-title>订单已确认，感谢您的购买</template><template #extra><el-button type="primary" @click="$router.push('/')">继续购物</el-button><el-button @click="$router.push('/profile')">查看订单</el-button></template></el-result></div>
</template>
