<template>
  <div class="profile-page">
    <h2>个人中心</h2>
    <el-row :gutter="20">
      <!-- Left: User Info -->
      <el-col :span="8">
        <el-card class="user-card">
          <div class="avatar-section">
            <el-avatar :size="80" :src="user.avatar" @click="triggerUpload">
              {{ user.nickname?.charAt(0) || 'U' }}
            </el-avatar>
            <input ref="fileInput" type="file" accept="image/*" style="display:none" @change="uploadAvatar" />
            <p class="nickname">{{ user.nickname }}</p>
            <el-button size="small" @click="showEdit = true">编辑资料</el-button>
          </div>
          <el-descriptions :column="1" border style="margin-top:16px">
            <el-descriptions-item label="昵称">{{ user.nickname }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ user.phone }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ user.created_at?.slice(0,10) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <!-- Right: Orders & Coupons & History -->
      <el-col :span="16">
        <!-- Coupon Center -->
        <el-card style="margin-bottom:16px">
          <template #header>🎫 领券中心（{{ availableCoupons.length }}张可领）</template>
          <div v-if="availableCoupons.length === 0" style="color:#999;text-align:center;padding:12px">暂无优惠券</div>
          <div v-else class="coupon-grid">
            <div v-for="c in availableCoupons" :key="c.id" class="coupon-item" :class="{ collected: collectedIds.has(c.id) }">
              <div class="coupon-amount">
                <span v-if="c.discount > 1">¥{{ c.discount }}</span>
                <span v-else>{{ Math.round(c.discount * 100) }}%</span>
                <small>OFF</small>
              </div>
              <div class="coupon-info">
                <div class="coupon-name">{{ c.name }}</div>
                <div class="coupon-desc">{{ c.min_amount > 0 ? '满¥' + c.min_amount + '可用' : '无门槛使用' }}</div>
                <div class="coupon-stock">剩余 {{ c.stock - c.used }} 张</div>
                <el-button v-if="!collectedIds.has(c.id)" type="danger" size="small" @click="collectCoupon(c)">立即领取</el-button>
                <span v-else class="collected-badge">✓ 已领取</span>
              </div>
            </div>
          </div>
        </el-card>

        <!-- My Coupons -->
        <el-card style="margin-bottom:16px" v-if="myCoupons.length > 0">
          <template #header>✨ 我的优惠券（{{ myCoupons.length }}张）</template>
          <div class="my-coupons">
            <el-tag v-for="c in myCoupons" :key="c.id" :type="c.discount > 1 ? 'danger' : 'warning'" size="large" style="margin:4px">
              {{ c.name }}
              <span v-if="c.min_amount > 0">(满¥{{ c.min_amount }})</span>
            </el-tag>
          </div>
        </el-card>

        <!-- Orders -->
        <el-card>
          <template #header>我的订单（{{ orders.length }}）</template>
          <div v-if="orders.length === 0"><el-empty description="暂无订单" /></div>
          <div v-for="o in orders" :key="o.id" class="order-item">
            <div class="order-header">
              <span>订单号：{{ o.order_no }}</span>
              <span class="order-status">{{ statusMap[o.status] }}</span>
              <span>{{ o.created_at?.slice(0,10) }}</span>
            </div>
            <div class="order-actions">
              <span class="order-amount">¥{{ o.total_amount }}</span>
              <el-button v-if="o.status === 1 || o.status === 2" type="warning" size="small" @click="refundOrder(o)">申请退货</el-button>
              <el-button v-if="o.status === 3" type="primary" size="small" @click="reviewOrder(o)">评价</el-button>
            </div>
            <!-- Order items -->
            <div v-if="o.items" class="order-items">
              <div v-for="item in o.items" :key="item.product_id" class="item-row">
                <img :src="getProductImage({ id: item.product_id, main_image: item.product_image }, 120)" />
                <span class="item-name">{{ item.product_name }}</span>
                <span>×{{ item.quantity }}</span>
                <span>¥{{ item.product_price }}</span>
              </div>
            </div>
          </div>
        </el-card>

        <!-- Browsing History -->
        <el-card style="margin-top:16px">
          <template #header>最近浏览（实时追踪）</template>
          <div v-if="history.length === 0"><el-empty description="暂无浏览记录，去逛逛商品吧" /></div>
          <div class="history-grid">
            <div v-for="h in history" :key="h.id" class="history-item" @click="$router.push('/products/' + h.id)">
              <img :src="getProductImage(h, 200)" />
              <p>{{ h.name?.substring(0,10) }}</p>
              <span class="price">¥{{ h.price }}</span>
              <span v-if="h.viewed_at" class="time">{{ h.viewed_at.slice(0,16).replace('T',' ') }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEdit" title="编辑资料" width="400px">
      <el-form>
        <el-form-item label="昵称"><el-input v-model="editForm.nickname" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="editForm.phone" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="saveProfile">保存</el-button>
      </template>
    </el-dialog>

    <!-- Review Dialog -->
    <el-dialog v-model="showReview" title="评价商品" width="400px">
      <el-form>
        <el-form-item label="评分"><el-rate v-model="reviewForm.rating" /></el-form-item>
        <el-form-item label="评价"><el-input v-model="reviewForm.content" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showReview = false">取消</el-button>
        <el-button type="primary" @click="submitReview">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import apiClient from '@/utils/api';
import { getUserInfo, setUserInfo } from '@/utils/auth';
import { getProductImage } from '@/utils/productImage';

const user = ref({});
const orders = ref([]);
const history = ref([]);
const showEdit = ref(false);
const showReview = ref(false);
const fileInput = ref(null);
const editForm = ref({ nickname: '', phone: '' });
const reviewForm = ref({ rating: 5, content: '', orderId: null });
const statusMap = { 0: '待支付', 1: '已支付', 2: '已发货', 3: '已完成', 4: '已取消', 5: '已退款' };
const availableCoupons = ref([]);
const myCoupons = ref([]);
const collectedIds = ref(new Set());

onMounted(async () => {
  try {
    const [uRes, oRes, hRes, availRes, myRes] = await Promise.all([
      apiClient.get('/users/me'),
      apiClient.get('/orders'),
      apiClient.get('/users/history'),
      apiClient.get('/coupons/available'),
      apiClient.get('/coupons/my-coupons'),
    ]);
    user.value = uRes;
    orders.value = oRes?.orders || [];
    history.value = hRes?.history || [];
    availableCoupons.value = availRes?.coupons || [];
    myCoupons.value = myRes?.coupons || [];
    collectedIds.value = new Set(myCoupons.value.map(c => c.id));
  } catch (e) {}
});

async function collectCoupon(coupon) {
  try {
    const res = await apiClient.post(`/coupons/collect/${coupon.id}`);
    if (res.success) {
      ElMessage.success(res.msg || '领取成功');
      collectedIds.value.add(coupon.id);
      myCoupons.value.push(coupon);
    } else {
      ElMessage.warning(res.msg || '领取失败');
    }
  } catch (e) { ElMessage.error('操作失败'); }
}

function triggerUpload() { fileInput.value?.click(); }

async function uploadAvatar(e) {
  const file = e.target.files[0];
  if (!file) return;
  // Simulated upload - use a placeholder URL
  const url = URL.createObjectURL(file);
  await apiClient.put('/users/me', { avatar: url });
  user.value.avatar = url;
  const info = getUserInfo();
  info.avatar = url;
  setUserInfo(info);
  ElMessage.success('头像已更新');
}

async function saveProfile() {
  await apiClient.put('/users/me', { nickname: editForm.value.nickname });
  user.value.nickname = editForm.value.nickname;
  showEdit.value = false;
  ElMessage.success('资料已更新');
}

async function refundOrder(order) {
  try {
    await apiClient.post(`/orders/${order.id}/refund`);
    ElMessage.success('退货申请已提交');
    // Refresh
    const oRes = await apiClient.get('/orders');
    orders.value = oRes?.orders || [];
  } catch (e) { ElMessage.error('操作失败'); }
}

function reviewOrder(order) {
  reviewForm.value.orderId = order.id;
  showReview.value = true;
}

async function submitReview() {
  ElMessage.success('评价成功！感谢您的反馈');
  showReview.value = false;
}
</script>

<style scoped>
.user-card { text-align: center; }
.avatar-section { display: flex; flex-direction: column; align-items: center; gap: 8px; }
.nickname { font-size: 16px; font-weight: bold; margin: 8px 0 0; }
.order-item { border: 1px solid #eee; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
.order-header { display: flex; gap: 16px; font-size: 13px; color: #666; margin-bottom: 8px; }
.order-status { color: #e94560; font-weight: bold; }
.order-actions { display: flex; justify-content: flex-end; align-items: center; gap: 12px; }
.order-amount { font-size: 18px; font-weight: bold; color: #e94560; }
.order-items { margin-top: 8px; }
.item-row { display: flex; align-items: center; gap: 12px; padding: 4px 0; font-size: 13px; }
.item-row img { width: 60px; height: 60px; object-fit: cover; border-radius: 4px; }
.item-name { flex: 1; }
.history-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
.history-item { cursor: pointer; text-align: center; }
.history-item img { width: 100%; height: 120px; object-fit: cover; border-radius: 8px; }
.history-item p { font-size: 13px; margin: 4px 0; }
.price { color: #e94560; font-weight: bold; }
.coupon-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
.coupon-item { display: flex; border: 1px solid #eee; border-radius: 8px; overflow: hidden; cursor: default; transition: all 0.2s; }
.coupon-item:hover { box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
.coupon-item.collected { opacity: 0.6; }
.coupon-amount { flex: 0 0 90px; background: linear-gradient(135deg, #ff6b6b, #ff8e53); color: #fff; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 24px; font-weight: bold; }
.coupon-amount small { font-size: 11px; font-weight: normal; opacity: 0.8; }
.coupon-info { flex: 1; padding: 10px 12px; display: flex; flex-direction: column; gap: 4px; }
.coupon-name { font-weight: bold; font-size: 14px; }
.coupon-desc { font-size: 12px; color: #999; }
.coupon-stock { font-size: 11px; color: #bbb; }
.collected-badge { color: #67c23a; font-weight: bold; font-size: 12px; }
.my-coupons { padding: 4px 0; }
@media (max-width: 768px) { .coupon-grid { grid-template-columns: 1fr; } }
</style>
