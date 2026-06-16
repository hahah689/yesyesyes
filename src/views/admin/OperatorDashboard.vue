<template>
  <div><h3>运营工作台</h3>
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card header="🛒 营销活动管理">
          <el-table :data="promotions" size="small">
            <el-table-column prop="name" label="活动名称" /><el-table-column prop="type" label="类型" width="100" />
            <el-table-column label="折扣" width="80"><template #default="{row}">{{ row.discount_rate * 100 }}%</template></el-table-column>
            <el-table-column prop="start" label="开始" width="100" /><el-table-column prop="end" label="结束" width="100" />
            <el-table-column label="状态" width="80"><template #default="{row}"><el-tag :type="row.status==='进行中'?'success':'info'" size="small">{{ row.status }}</el-tag></template></el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="🎫 优惠券管理">
          <el-table :data="coupons" size="small">
            <el-table-column prop="name" label="名称" /><el-table-column label="面值" width="80"><template #default="{row}">{{ row.discount > 1 ? '¥'+row.discount : row.discount*100+'%' }}</template></el-table-column>
            <el-table-column prop="min_amount" label="门槛" width="80" /><el-table-column label="库存" width="80"><template #default="{row}">{{ row.stock - row.used }}/{{ row.stock }}</template></el-table-column>
            <el-table-column label="使用" width="60" prop="used" />
          </el-table>
          <el-button type="primary" size="small" style="margin-top:8px" @click="showCoupon=true">新建优惠券</el-button>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="12">
        <el-card header="🏷️ 用户标签管理">
          <el-tag v-for="t in tags" :key="t.id" :color="t.color" size="large" style="margin:4px;color:white">{{ t.tag_name }} ({{ t.user_count }}人)</el-tag>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="🤖 智能推荐策略">
          <p>算法权重：协同过滤60% + 热门20% + 新品20%</p>
          <p>A/B测试：A组(协同过滤) 70% vs B组(热门) 30%</p>
          <p>刷新间隔：每小时</p>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="12">
        <el-card header="⚠️ 异常行为检测">
          <div v-for="a in anomalies" :key="a.type">
            <el-alert :title="a.detail" :type="a.severity" :closable="false" style="margin-bottom:8px" />
          </div>
          <el-button size="small" @click="loadAnomalies">刷新检测</el-button>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card header="💬 智能客服">
          <div style="max-height:200px;overflow-y:auto;margin-bottom:8px">
            <div v-for="(msg,i) in chatHistory" :key="i" style="margin-bottom:8px">
              <p><b>你：</b>{{ msg.q }}</p>
              <p><b>小智：</b>{{ msg.a }}</p>
            </div>
          </div>
          <el-input v-model="chatQ" placeholder="询问：退货/物流/优惠券/推荐" @keyup.enter="askChat"><template #append><el-button @click="askChat">发送</el-button></template></el-input>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="showCoupon" title="新建优惠券" width="400px">
      <el-form :model="couponForm"><el-form-item label="名称"><el-input v-model="couponForm.name" /></el-form-item><el-form-item label="折扣"><el-input-number v-model="couponForm.discount" :min="1" /></el-form-item></el-form>
      <template #footer><el-button @click="showCoupon=false">取消</el-button><el-button type="primary" @click="createCoupon">创建</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'; import apiClient from '@/utils/api'; import { ElMessage } from 'element-plus';
const coupons=ref([]),promotions=ref([]),tags=ref([]),anomalies=ref([]),chatHistory=ref([]),chatQ=ref(''),showCoupon=ref(false);
const couponForm=ref({name:'',discount:30});
onMounted(async()=>{
  const [c,p,t,a]=await Promise.all([apiClient.get('/operator/coupons'),apiClient.get('/operator/promotions'),apiClient.get('/operator/tags'),apiClient.get('/operator/anomalies')]);
  coupons.value=c?.coupons||[];promotions.value=p?.promotions||[];tags.value=t?.tags||[];anomalies.value=a?.anomalies||[];
});
async function loadAnomalies(){const r=await apiClient.get('/operator/anomalies');anomalies.value=r?.anomalies||[];}
async function askChat(){if(!chatQ.value.trim())return;const r=await apiClient.get('/operator/chat',{params:{q:chatQ.value}});chatHistory.value.push({q:chatQ.value,a:r.answer});chatQ.value='';}
async function createCoupon(){await apiClient.post('/operator/coupons',couponForm.value);ElMessage.success('创建成功');showCoupon.value=false;const r=await apiClient.get('/operator/coupons');coupons.value=r?.coupons||[];}
</script>
