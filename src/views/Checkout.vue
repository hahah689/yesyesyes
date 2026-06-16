<template>
  <div class="checkout">
    <h2>结算</h2>
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
      <el-form-item label="收货人" prop="receiver_name"><el-input v-model="form.receiver_name" placeholder="请输入收货人姓名" /></el-form-item>
      <el-form-item label="手机号" prop="receiver_phone"><el-input v-model="form.receiver_phone" placeholder="请输入手机号" /></el-form-item>
      <el-form-item label="地址" prop="receiver_address"><el-input v-model="form.receiver_address" type="textarea" placeholder="请输入详细收货地址" /></el-form-item>
    </el-form>

    <!-- Coupon Selection -->
    <el-card class="coupon-card" header="🎫 选择优惠券">
      <div v-if="availableCoupons.length === 0" style="color:#999">暂无可用优惠券，
        <el-link type="primary" @click="$router.push('/profile')">前往领券中心</el-link>
      </div>
      <el-radio-group v-model="selectedCouponId" v-else>
        <el-radio v-for="c in availableCoupons" :key="c.id" :value="c.id" style="display:block;margin-bottom:8px">
          <el-tag :type="c.discount > 1 ? 'danger' : 'warning'" size="small">{{ c.name }}</el-tag>
          <span v-if="c.min_amount > 0" style="color:#999;margin-left:8px">满¥{{ c.min_amount }}可用</span>
          <span v-else style="color:#999;margin-left:8px">无门槛</span>
          <span style="color:#999;margin-left:8px">库存: {{ c.stock - c.used }}</span>
        </el-radio>
        <el-radio :value="null">不使用优惠券</el-radio>
      </el-radio-group>
    </el-card>

    <h3>订单商品</h3>
    <el-table :data="cartItems" style="margin-bottom:20px">
      <el-table-column label="商品" prop="product_name" />
      <el-table-column label="单价" width="120"><template #default="{row}">¥{{ row.price }}</template></el-table-column>
      <el-table-column label="数量" width="100" prop="quantity" />
      <el-table-column label="小计" width="120"><template #default="{row}">¥{{ row.subtotal }}</template></el-table-column>
    </el-table>
    <div class="total-row">
      <span v-if="couponDiscount > 0" class="discount">优惠券减免: <strong>-¥{{ couponDiscount.toFixed(2) }}</strong></span>
    </div>
    <div class="total">合计: <strong>¥{{ finalTotal.toFixed(2) }}</strong></div>
    <el-button type="danger" size="large" @click="submitOrder">提交订单</el-button>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';

const router = useRouter();
const formRef = ref(null);
const form = reactive({ receiver_name: '', receiver_phone: '', receiver_address: '' });
const cartItems = ref([]);
const total = ref(0);
const availableCoupons = ref([]);
const selectedCouponId = ref(null);

const rules = {
  receiver_name: [
    { required: true, message: '请输入收货人姓名', trigger: 'blur' },
    { min: 2, max: 20, message: '姓名长度在 2 到 20 个字符', trigger: 'blur' },
  ],
  receiver_phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的11位手机号', trigger: 'blur' },
  ],
  receiver_address: [
    { required: true, message: '请输入收货地址', trigger: 'blur' },
    { min: 5, max: 200, message: '地址长度在 5 到 200 个字符', trigger: 'blur' },
  ],
};

const selectedCoupon = computed(() => availableCoupons.value.find(c => c.id === selectedCouponId.value) || null);

const couponDiscount = computed(() => {
  if (!selectedCoupon.value) return 0;
  const c = selectedCoupon.value;
  if (c.min_amount > 0 && total.value < c.min_amount) return 0;
  if (c.discount > 1) return c.discount; // Fixed amount
  return total.value * (1 - c.discount); // Percentage
});

const finalTotal = computed(() => Math.max(0, total.value - couponDiscount.value));

onMounted(async () => {
  try {
    const [cartRes, couponRes] = await Promise.all([
      apiClient.get('/cart'),
      apiClient.get('/coupons/my-coupons'),
    ]);
    cartItems.value = cartRes?.items || [];
    total.value = cartRes?.total || 0;
    availableCoupons.value = couponRes?.coupons || [];
  } catch (e) {}
});

async function submitOrder() {
  // Validate form
  if (!formRef.value) return;
  try {
    await formRef.value.validate();
  } catch {
    ElMessage.warning('请完善收货信息后再提交');
    return;
  }

  if (cartItems.value.length === 0) {
    ElMessage.warning('购物车为空');
    return;
  }

  const orderData = {
    items: cartItems.value.map(i => ({ product_id: i.product_id, quantity: i.quantity })),
    receiver_name: form.receiver_name,
    receiver_phone: form.receiver_phone,
    receiver_address: form.receiver_address,
  };
  if (selectedCouponId.value && couponDiscount.value > 0) {
    orderData.coupon_id = selectedCouponId.value;
    orderData.discount = couponDiscount.value;
  }
  const res = await apiClient.post('/orders', orderData);
  ElMessage.success('下单成功！');
  router.push('/payment?order_id=' + res.order_id);
}
</script>

<style scoped>
.coupon-card { margin-bottom: 20px; }
.total-row { text-align: right; margin-bottom: 8px; }
.discount { color: #67c23a; font-size: 16px; }
.discount strong { font-size: 18px; }
.total { text-align: right; font-size: 20px; margin-bottom: 20px; }
.total strong { color: #e94560; font-size: 28px; }
@media (max-width: 768px) { .coupon-card { margin-bottom: 12px; } }
</style>
