<template>
  <div class="export-page">
    <!-- Stats Overview -->
    <el-row :gutter="16" style="margin-bottom:20px">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-mini">
          <div class="stat-mini-row">
            <span class="stat-mini-icon">📊</span>
            <div><div class="stat-mini-val">{{ stats.behaviors || 0 }}</div><div class="stat-mini-label">行为记录</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-mini">
          <div class="stat-mini-row">
            <span class="stat-mini-icon">👥</span>
            <div><div class="stat-mini-val">{{ stats.users || 0 }}</div><div class="stat-mini-label">用户数量</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-mini">
          <div class="stat-mini-row">
            <span class="stat-mini-icon">📦</span>
            <div><div class="stat-mini-val">{{ stats.products || 0 }}</div><div class="stat-mini-label">商品数量</div></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-mini">
          <div class="stat-mini-row">
            <span class="stat-mini-icon">🛒</span>
            <div><div class="stat-mini-val">{{ stats.orders || 0 }}</div><div class="stat-mini-label">订单数量</div></div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Export Cards -->
    <div class="export-grid">
      <div v-for="r in reports" :key="r.key" class="export-card" :style="{'--accent': r.color}">
        <div class="ec-icon">{{ r.icon }}</div>
        <div class="ec-body">
          <div class="ec-title">{{ r.title }}</div>
          <div class="ec-desc">{{ r.desc }}</div>
        </div>
        <div class="ec-actions">
          <el-button type="primary" size="small" @click="downloadCSV(r.key)">
            <el-icon><Download /></el-icon> CSV
          </el-button>
          <el-button size="small" @click="downloadPDF(r.key)">
            <el-icon><Document /></el-icon> PDF
          </el-button>
        </div>
        <div class="ec-footer">
          <span>{{ r.fields }} 个字段</span>
          <span>{{ r.records }} 条记录</span>
        </div>
      </div>
    </div>

    <!-- Preview Panel -->
    <el-card v-if="pdfPreview" shadow="hover" style="margin-top:20px">
      <template #header>
        <div class="preview-header">
          <span>📄 报告预览</span>
          <el-button size="small" text @click="pdfPreview=''">关闭</el-button>
        </div>
      </template>
      <pre class="pdf-pre">{{ pdfPreview }}</pre>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Download, Document } from '@element-plus/icons-vue';
import apiClient from '@/utils/api';
import { ElMessage } from 'element-plus';

const stats = ref({});
const pdfPreview = ref('');

const reports = ref([
  { key:'behavior', title:'行为数据', desc:'用户浏览、点击、加购、下单全链路行为日志', icon:'📊', color:'#6366F1', fields:8, records:0 },
  { key:'users', title:'用户画像', desc:'用户RFM分群、消费偏好、活跃度数据', icon:'👥', color:'#10B981', fields:12, records:0 },
  { key:'products', title:'商品排行', desc:'商品销量、GMV、转化率排行数据', icon:'📦', color:'#F43F5E', fields:10, records:0 },
]);

function downloadCSV(type) {
  window.open(`/api/v1/export/${type}/csv`);
  ElMessage.success(`${reports.value.find(r=>r.key===type)?.title} CSV 下载已开始`);
}

async function downloadPDF(type) {
  try {
    const r = await apiClient.get('/export/report/pdf');
    pdfPreview.value = r?.content || '报告内容正在生成中...';
    ElMessage.success('PDF 报告已生成，可在下方预览');
  } catch(e) { ElMessage.error('生成失败，请稍后重试'); }
}

async function loadStats() {
  try {
    const [kpi, rfm] = await Promise.all([
      apiClient.get('/dashboard/kpi'),
      apiClient.get('/analytics/rfm'),
    ]);
    stats.value = {
      behaviors: kpi?.pv || 0,
      users: rfm?.total_users || 0,
      products: kpi?.products || 0,
      orders: kpi?.orders || 0,
    };
    // Update records in report cards
    reports.value[0].records = kpi?.pv || 0;
    reports.value[1].records = rfm?.total_users || 0;
  } catch(e) {}
}

onMounted(loadStats);
</script>

<style scoped>
.stat-mini { border-radius: 12px; }
.stat-mini-row { display: flex; align-items: center; gap: 14px; }
.stat-mini-icon { font-size: 32px; }
.stat-mini-val { font-size: 26px; font-weight: 800; color: #1E293B; }
.stat-mini-label { font-size: 12px; color: #94A3B8; margin-top: 2px; }

.export-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
.export-card { background: #fff; border-radius: 14px; padding: 24px; border: 1px solid #E2E8F0; transition: all 0.25s; }
.export-card:hover { transform: translateY(-3px); box-shadow: 0 10px 30px rgba(0,0,0,0.06); border-color: var(--accent); }
.ec-icon { font-size: 44px; margin-bottom: 12px; }
.ec-title { font-size: 18px; font-weight: 700; color: #1E293B; margin-bottom: 6px; }
.ec-desc { font-size: 13px; color: #64748B; line-height: 1.6; margin-bottom: 16px; }
.ec-actions { display: flex; gap: 10px; margin-bottom: 14px; }
.ec-footer { display: flex; justify-content: space-between; font-size: 12px; color: #94A3B8; padding-top: 12px; border-top: 1px solid #F1F5F9; }

.preview-header { display: flex; justify-content: space-between; align-items: center; }
.pdf-pre { max-height: 360px; overflow: auto; background: #F8FAFC; border-radius: 8px; padding: 16px; font-size: 12px; line-height: 1.8; color: #334155; border: 1px solid #E2E8F0; white-space: pre-wrap; word-break: break-all; }

@media (max-width: 768px) { .export-grid { grid-template-columns: 1fr; } }
</style>
