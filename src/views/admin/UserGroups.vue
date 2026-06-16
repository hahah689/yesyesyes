<template>
  <div class="user-page">
    <!-- Action bar -->
    <div class="action-bar">
      <div class="total-badge">
        <span class="total-num">{{ totalUsers }}</span>
        <span class="total-label">总用户数</span>
      </div>
      <el-button type="primary" size="large" @click="recalc" :loading="recalcing" icon="Refresh">重新计算 RFM</el-button>
    </div>

    <!-- Segment Cards -->
    <div class="segment-grid">
      <div v-for="g in groups" :key="g.name" class="segment-card" :style="{'--seg-color': g.color || '#94A3B8'}">
        <div class="seg-top">
          <span class="seg-icon">{{ g.icon }}</span>
          <span class="seg-count">{{ g.count }}</span>
        </div>
        <div class="seg-name">{{ g.name }}</div>
        <div class="seg-bar">
          <div class="seg-bar-fill" :style="{width: g.ratio + '%', background: g.color}"></div>
        </div>
        <div class="seg-meta">
          <span>{{ g.ratio }}%</span>
          <span v-if="g.confidence > 0">置信 {{ (g.confidence*100).toFixed(0) }}%</span>
        </div>
        <div class="seg-desc">{{ g.desc || '--' }}</div>
      </div>
    </div>

    <!-- Bottom: Distribution chart -->
    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="16">
        <el-card shadow="hover" header="🗺️ 用户地域分布 Top 15">
          <div ref="geoChart" style="height:360px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" header="📊 分群策略建议">
          <el-timeline>
            <el-timeline-item v-for="tip in tips" :key="tip.title" :timestamp="tip.title" placement="top" :color="tip.color">
              {{ tip.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import * as echarts from 'echarts';
import apiClient from '@/utils/api';
import { ElMessage } from 'element-plus';
import { Refresh } from '@element-plus/icons-vue';

const groups = ref([]);
const geoChart = ref(null);
const recalcing = ref(false);
const geoData = ref([]);

const icons = { '高价值用户':'💎','忠实用户':'❤️','潜力用户':'🚀','新用户':'🌱','流失风险用户':'⚠️','流失用户':'💤','一般用户':'👤' };
const descMap = { '高价值用户':'高消费频次+大额消费，核心VIP','忠实用户':'高频次中等消费，品牌拥趸','潜力用户':'近期活跃有增长空间','新用户':'注册不久，需培育引导','流失风险用户':'曾活跃但近期沉寂，亟待召回','流失用户':'长期无互动已休眠','一般用户':'低频低额消费，需激活' };
const colors = { '高价值用户':'#F43F5E','忠实用户':'#10B981','潜力用户':'#6366F1','新用户':'#06B6D4','流失风险用户':'#F59E0B','流失用户':'#94A3B8','一般用户':'#64748B' };

const totalUsers = computed(() => groups.value.reduce((s,g) => s + (g.count||0), 0));

const tips = computed(() => {
  const atRisk = groups.value.find(g=>g.name==='流失风险用户');
  const lost = groups.value.find(g=>g.name==='流失用户');
  const high = groups.value.find(g=>g.name==='高价值用户');
  const result = [];
  if (atRisk && atRisk.ratio > 20) result.push({title:'流失风险偏高',content:`${atRisk.ratio}%用户面临流失，建议发送优惠券召回`,color:'#F59E0B'});
  if (lost && lost.ratio > 25) result.push({title:'流失用户较多',content:`${lost.ratio}%用户已流失，建议启动EDM/短信激活`,color:'#94A3B8'});
  if (high && high.ratio < 5) result.push({title:'高价值用户稀缺',content:`仅${high.ratio}%高价值用户，建议设计VIP权益体系`,color:'#F43F5E'});
  if (totalUsers.value > 0) result.push({title:'分群运营建议',content:'按人群标签推送差异化内容，提升转化',color:'#6366F1'});
  return result;
});

async function load() {
  try {
    const [rfm, geo] = await Promise.all([
      apiClient.get('/analytics/rfm'),
      apiClient.get('/geo/distribution'),
    ]);
    geoData.value = geo?.distribution || [];
    groups.value = (rfm?.groups || []).map(g => ({
      ...g,
      icon: icons[g.name] || '👤',
      desc: descMap[g.name] || '',
      color: colors[g.name] || '#94A3B8',
    }));
    renderGeo();
  } catch(e) {}
}

function renderGeo() {
  if (!geoChart.value) return;
  const c = echarts.init(geoChart.value);
  const data = geoData.value.slice(0, 15);
  c.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 80, right: 30, top: 10, bottom: 20 },
    xAxis: { type: 'value', splitLine: { lineStyle: { color: '#F1F5F9' } } },
    yAxis: { type: 'category', data: data.map(d => d.name || d.province || '未知').reverse(), inverse: true, axisLine: { lineStyle: { color: '#E2E8F0' } } },
    series: [{
      type: 'bar', data: data.map(d => d.value || d.count || 0).reverse(),
      itemStyle: {
        borderRadius: [0,6,6,0],
        color: new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:'#6366F1'},{offset:1,color:'#A5B4FC'}]),
      },
      barWidth: '55%',
      label: { show: true, position: 'right', color: '#64748B', fontSize: 12 },
    }],
  });
}

async function recalc() {
  recalcing.value = true;
  try {
    await apiClient.post('/analytics/rfm/recalculate');
    ElMessage.success('RFM 计算完成');
    await load();
  } catch(e) { ElMessage.error('计算失败'); }
  finally { recalcing.value = false; }
}

onMounted(load);
</script>

<style scoped>
.action-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.total-badge { display: flex; align-items: baseline; gap: 10px; }
.total-num { font-size: 32px; font-weight: 800; color: #1E293B; }
.total-label { font-size: 14px; color: #94A3B8; }

/* Segment Cards */
.segment-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.segment-card { background: #fff; border-radius: 14px; padding: 20px; border: 1px solid #E2E8F0; transition: all 0.25s; position: relative; overflow: hidden; }
.segment-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px; background: var(--seg-color); border-radius: 14px 14px 0 0; }
.segment-card:hover { transform: translateY(-3px); box-shadow: 0 8px 30px rgba(0,0,0,0.06); }
.seg-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.seg-icon { font-size: 32px; line-height: 1; }
.seg-count { font-size: 30px; font-weight: 800; color: var(--seg-color); }
.seg-name { font-size: 16px; font-weight: 700; color: #1E293B; margin-bottom: 10px; }
.seg-bar { height: 6px; background: #F1F5F9; border-radius: 3px; overflow: hidden; margin-bottom: 8px; }
.seg-bar-fill { height: 100%; border-radius: 3px; transition: width 0.6s; }
.seg-meta { display: flex; justify-content: space-between; font-size: 12px; color: #94A3B8; margin-bottom: 6px; }
.seg-desc { font-size: 12px; color: #64748B; padding-top: 6px; border-top: 1px solid #F1F5F9; }

@media (max-width: 1024px) { .segment-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 768px) { .segment-grid { grid-template-columns: 1fr; } }
</style>
