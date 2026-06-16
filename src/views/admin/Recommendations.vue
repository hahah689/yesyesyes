<template>
  <div class="rec-page">
    <div class="rec-title-bar">
      <h3>推荐管理</h3>
      <el-button type="primary" @click="train" :loading="loading" size="large">训练推荐模型</el-button>
    </div>

    <!-- Stats Row -->
    <el-row :gutter="16" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#EEF2FF;color:#6366F1;">📦</div>
            <div class="stat-body">
              <div class="stat-val">{{ trainInfo.products || '-' }}</div>
              <div class="stat-label">覆盖商品</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#FEF2F2;color:#F43F5E;">👥</div>
            <div class="stat-body">
              <div class="stat-val">{{ trainInfo.users || '-' }}</div>
              <div class="stat-label">训练用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#ECFDF5;color:#10B981;">📊</div>
            <div class="stat-body">
              <div class="stat-val">{{ tracking.length }}</div>
              <div class="stat-label">追踪商品</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background:#FFFBEB;color:#F59E0B;">📈</div>
            <div class="stat-body">
              <div class="stat-val">{{ avgCtr }}%</div>
              <div class="stat-label">平均点击率</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Main content: Chart + Table -->
    <el-row :gutter="16" style="margin-top:16px">
      <!-- Left: Effect Comparison -->
      <el-col :span="8">
        <el-card header="推荐策略配置" class="full-height">
          <div class="strategy-item">
            <span class="strategy-label">协同过滤</span>
            <el-progress :percentage="60" :stroke-width="10" color="#6366F1" />
          </div>
          <div class="strategy-item">
            <span class="strategy-label">热门推荐</span>
            <el-progress :percentage="20" :stroke-width="10" color="#F43F5E" />
          </div>
          <div class="strategy-item">
            <span class="strategy-label">新品探索</span>
            <el-progress :percentage="20" :stroke-width="10" color="#10B981" />
          </div>
          <el-divider />
          <div class="strategy-item">
            <span class="strategy-label">A组 (协同过滤)</span>
            <el-progress :percentage="70" :stroke-width="8" color="#6366F1" />
          </div>
          <div class="strategy-item">
            <span class="strategy-label">B组 (热门推荐)</span>
            <el-progress :percentage="30" :stroke-width="8" color="#F43F5E" />
          </div>
          <el-divider />
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="刷新间隔">每小时</el-descriptions-item>
            <el-descriptions-item label="模型状态">
              <el-tag :type="trained ? 'success' : 'warning'" size="small">{{ trained ? '已训练' : '未训练' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="训练时间">{{ trainTime || '未训练' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <!-- Right: Tracking Table -->
      <el-col :span="16">
        <el-card header="推荐效果追踪 Top 20" class="full-height">
          <el-table :data="tracking" size="small" stripe max-height="520">
            <el-table-column prop="product_id" label="商品ID" width="80" align="center" />
            <el-table-column label="曝光量" width="120" sortable prop="impressions" align="center">
              <template #default="{row}">{{ formatNum(row.impressions) }}</template>
            </el-table-column>
            <el-table-column label="点击量" width="120" sortable prop="clicks" align="center">
              <template #default="{row}">{{ formatNum(row.clicks) }}</template>
            </el-table-column>
            <el-table-column label="点击率" width="130" sortable prop="ctr" align="center">
              <template #default="{row}">
                <el-progress :percentage="row.ctr" :stroke-width="6" :color="ctrColor(row.ctr)" :show-text="false" style="width:80px;display:inline-block;vertical-align:middle" />
                <span style="margin-left:8px;font-weight:600">{{ row.ctr }}%</span>
              </template>
            </el-table-column>
            <el-table-column label="效果" min-width="180" align="center">
              <template #default="{row}">
                <el-tag v-if="row.ctr >= 50" type="danger" size="small">🔥 高转化</el-tag>
                <el-tag v-else-if="row.ctr >= 30" type="warning" size="small">👍 良好</el-tag>
                <el-tag v-else-if="row.ctr >= 10" type="info" size="small">📊 一般</el-tag>
                <el-tag v-else type="" size="small">💤 待优化</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!tracking.length" description="暂无追踪数据，请先训练模型" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import apiClient from '@/utils/api';
import { ElMessage } from 'element-plus';

const tracking = ref([]);
const loading = ref(false);
const trained = ref(false);
const trainInfo = ref({});
const trainTime = ref('');

const avgCtr = computed(() => {
  if (!tracking.value.length) return '0.0';
  const avg = tracking.value.reduce((s, t) => s + (t.ctr || 0), 0) / tracking.value.length;
  return avg.toFixed(1);
});

function formatNum(n) { return n > 9999 ? (n/10000).toFixed(1)+'万' : n; }
function ctrColor(v) { return v >= 50 ? '#F43F5E' : v >= 30 ? '#F59E0B' : v >= 10 ? '#6366F1' : '#94A3B8'; }

async function train() {
  loading.value = true;
  try {
    const r = await apiClient.get('/recommendations/train');
    if (r.trained) {
      trainInfo.value = r;
      trained.value = true;
      trainTime.value = new Date().toLocaleString();
      ElMessage.success(`训练完成: ${r.products} 个商品, ${r.users} 个用户`);
    } else {
      ElMessage.warning(r.reason || '训练失败');
    }
    loadTracking();
  } catch (e) {
    ElMessage.error('训练请求失败');
  } finally {
    loading.value = false;
  }
}

async function loadTracking() {
  try {
    const r = await apiClient.get('/recommendations/tracking');
    tracking.value = r.tracking || [];
  } catch (e) {}
}

onMounted(loadTracking);
</script>

<style scoped>
.rec-page { }
.rec-title-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.rec-title-bar h3 { margin: 0; }
.stats-row { margin-bottom: 0; }
.stat-card { display: flex; align-items: center; gap: 14px; padding: 6px 0; }
.stat-icon { width: 52px; height: 52px; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.stat-val { font-size: 26px; font-weight: 800; color: #1E293B; }
.stat-label { font-size: 13px; color: #94A3B8; margin-top: 2px; }
.full-height { height: 100%; }
.full-height :deep(.el-card__body) { padding: 12px 16px; }
.strategy-item { margin-bottom: 14px; }
.strategy-label { display: block; font-size: 13px; color: #475569; font-weight: 500; margin-bottom: 6px; }
</style>
