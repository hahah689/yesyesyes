<template>
  <div class="dashboard-page">
    <!-- Tab Navigation -->
    <div class="dash-tabs">
      <div v-for="t in tabs" :key="t.key" :class="['dash-tab', { active: activeTab === t.key }]" @click="activeTab = t.key">
        <span class="tab-icon">{{ t.icon }}</span>
        <span>{{ t.label }}</span>
      </div>
    </div>

    <!-- Overview Tab -->
    <template v-if="activeTab === 'overview'">
      <el-row :gutter="20" class="kpi-overview">
        <el-col :span="6" v-for="k in kpis" :key="k.title">
          <el-card shadow="hover" class="kpi-card" :style="{'--kpi-color': k.color}">
            <div class="kpi-inner">
              <div class="kpi-left">
                <div class="kpi-label">{{ k.title }}</div>
                <div class="kpi-value">{{ k.value }}</div>
                <div class="kpi-desc">{{ k.sub }}</div>
              </div>
              <div class="kpi-icon-circle">
                <span>{{ k.icon }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- Quick summary -->
      <el-row :gutter="20" style="margin-top:20px">
        <el-col :span="16">
          <el-card header="近30天销售趋势" shadow="hover">
            <div ref="trend" style="height:380px"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card header="品类销售占比" shadow="hover" style="height:100%">
            <div ref="cat" style="height:340px"></div>
          </el-card>
        </el-col>
      </el-row>
    </template>

    <!-- Sales Tab -->
    <template v-if="activeTab === 'sales'">
      <el-row :gutter="20">
        <el-col :span="16">
          <el-card header="📈 近30天 GMV & 订单趋势" shadow="hover">
            <div ref="trend2" style="height:400px"></div>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card header="🍩 品类销售占比" shadow="hover">
            <div ref="cat2" style="height:400px"></div>
          </el-card>
        </el-col>
      </el-row>
      <el-row :gutter="20" style="margin-top:20px">
        <el-col :span="24">
          <el-card header="🏆 热销商品 TOP 10" shadow="hover">
            <div ref="top" style="height:360px"></div>
          </el-card>
        </el-col>
      </el-row>
    </template>

    <!-- Behavior Tab -->
    <template v-if="activeTab === 'behavior'">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card header="🔽 用户行为漏斗" shadow="hover">
            <div ref="funnel" style="height:420px"></div>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card header="🌡️ 用户活跃时段热力图" shadow="hover">
            <div ref="heat" style="height:420px"></div>
          </el-card>
        </el-col>
      </el-row>
    </template>

    <!-- Users Tab -->
    <template v-if="activeTab === 'users'">
      <el-row :gutter="20">
        <el-col :span="10">
          <el-card header="👥 用户分群分布" shadow="hover">
            <div ref="userPie" style="height:400px"></div>
          </el-card>
        </el-col>
        <el-col :span="14">
          <el-card header="📋 用户分群明细" shadow="hover">
            <el-table :data="groups" size="default" stripe :default-sort="{prop:'count',order:'descending'}">
              <el-table-column prop="name" label="分群名称" min-width="140">
                <template #default="{row}">
                  <el-tag :color="row.color" effect="dark" size="large">{{ row.name }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="count" label="人数" width="120" sortable align="center" />
              <el-table-column prop="ratio" label="占比" width="120" sortable align="center">
                <template #default="{row}">
                  <el-progress :percentage="row.ratio" :stroke-width="8" :color="row.color || '#6366F1'" />
                </template>
              </el-table-column>
              <el-table-column prop="description" label="描述" min-width="180">
                <template #default="{row}">
                  <span class="group-desc">{{ row.desc || descriptions[row.name] || '' }}</span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue';
import * as echarts from 'echarts';
import apiClient from '@/utils/api';

const activeTab = ref('overview');
const tabs = [
  { key: 'overview', label: '总览', icon: '📊' },
  { key: 'sales', label: '销售分析', icon: '💰' },
  { key: 'behavior', label: '行为分析', icon: '👆' },
  { key: 'users', label: '用户画像', icon: '👥' },
];

const descriptions = {
  '高价值用户': '消费频次高、金额大，核心VIP用户',
  '忠实用户': '消费频次高、金额中等，品牌忠诚度高',
  '潜力用户': '近期有消费、频次中等，具备增长潜力',
  '新用户': '首次消费或近期注册的新鲜力量',
  '流失风险用户': '曾高频消费但近期无活跃，需召回',
  '流失用户': '长期无消费记录，需激活策略',
  '一般用户': '消费频次和金额均偏低',
};

const kpis = ref([
  { title: '今日PV', value: '0', color: '#6366F1', sub: '页面浏览量', icon: '👁️' },
  { title: '今日UV', value: '0', color: '#10B981', sub: '独立访客', icon: '👤' },
  { title: '今日GMV', value: '¥0', color: '#F43F5E', sub: '交易总额', icon: '💵' },
  { title: '转化率', value: '0%', color: '#F59E0B', sub: '支付/浏览', icon: '📈' },
]);
const groups = ref([]);
const trend = ref(null), trend2 = ref(null);
const cat = ref(null), cat2 = ref(null);
const top = ref(null), userPie = ref(null);
const funnel = ref(null), heat = ref(null);

const charts = [];
const cachedData = ref(null);

function initChart(elRef, optionsFn) {
  return () => {
    const el = elRef.value;
    if (!el) return;
    const c = echarts.init(el);
    charts.push(c);
    const opt = optionsFn();
    if (opt) c.setOption(opt);
    return c;
  };
}

async function load() {
  try {
    const [kpiR, trendR, catR, topR, funnelR, rfmR, heatR] = await Promise.all([
      apiClient.get('/dashboard/kpi'),
      apiClient.get('/dashboard/trend'),
      apiClient.get('/dashboard/category-sales'),
      apiClient.get('/dashboard/top-products'),
      apiClient.get('/analytics/funnel'),
      apiClient.get('/analytics/rfm'),
      apiClient.get('/dashboard/activity-heatmap'),
    ]);
    cachedData.value = { kpiR, trendR, catR, topR, funnelR, rfmR, heatR };
    kpis.value = [
      { title: '今日PV', value: (kpiR.pv||0).toLocaleString(), color: '#6366F1', sub: '页面浏览量', icon: '👁️' },
      { title: '今日UV', value: (kpiR.uv||0).toLocaleString(), color: '#10B981', sub: '独立访客', icon: '👤' },
      { title: '今日GMV', value: '¥'+(kpiR.gmv||0).toLocaleString(), color: '#F43F5E', sub: '交易总额', icon: '💵' },
      { title: '转化率', value: (kpiR.conversion_rate||0)+'%', color: '#F59E0B', sub: '支付/浏览', icon: '📈' },
    ];
    groups.value = (rfmR?.groups || []).map(g => ({
      ...g,
      color: segmentColor(g.name),
      desc: descriptions[g.name] || '',
    }));
    renderAll();
  } catch(e) {}
}

function segmentColor(name) {
  const map = { '高价值用户':'#F43F5E','忠实用户':'#10B981','潜力用户':'#6366F1','新用户':'#06B6D4','流失风险用户':'#F59E0B','流失用户':'#94A3B8','一般用户':'#64748B' };
  return map[name] || '#6366F1';
}

function renderAll() {
  if (!cachedData.value) return;
  const d = cachedData.value;
  renderTrend(d.trendR?.trend||[]);
  renderPie(d.catR?.categories||[]);
  renderBar(d.topR?.products||[]);
  renderFunnel(d.funnelR?.funnel||[]);
  renderHeat(d.heatR?.heatmap||[]);
  renderUserPie();
}

function renderTrend(data) {
  const container = trend.value || trend2.value;
  if (!container) return;
  const c = echarts.init(container); charts.push(c);
  c.setOption({
    color: ['#6366F1','#F43F5E'],
    tooltip: { trigger: 'axis' },
    legend: { data: ['GMV','订单数'], bottom: 0 },
    grid: { left: 50, right: 50, top: 20, bottom: 40 },
    xAxis: { type: 'category', data: data.map(d => d.date.slice(5)), axisLine: { lineStyle: { color: '#E2E8F0' } } },
    yAxis: [
      { type: 'value', axisLine: { lineStyle: { color: '#E2E8F0' } }, splitLine: { lineStyle: { color: '#F1F5F9' } } },
      { type: 'value', axisLine: { lineStyle: { color: '#E2E8F0' } }, splitLine: { show: false } },
    ],
    series: [
      { name: 'GMV', type: 'line', data: data.map(d => d.gmv), smooth: true, areaStyle: { opacity: 0.08 } },
      { name: '订单数', type: 'line', yAxisIndex: 1, data: data.map(d => d.orders), smooth: true, areaStyle: { opacity: 0.06 } },
    ],
  });
}

function renderPie(data) {
  const container = cat.value || cat2.value;
  if (!container) return;
  const c = echarts.init(container); charts.push(c);
  c.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', right: 10, top: 'center', textStyle: { fontSize: 12 } },
    series: [{
      type: 'pie', radius: ['50%','78%'], center: ['38%','50%'],
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 16, fontWeight: 'bold' } },
      data: data.map(d => ({ name: d.name, value: d.value })),
    }],
  });
}

function renderBar(data) {
  if (!top.value) return;
  const c = echarts.init(top.value); charts.push(c);
  const names = data.map(d => d.name.length > 10 ? d.name.slice(0,10)+'...' : d.name).reverse();
  const vals = data.map(d => d.value).reverse();
  c.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 120, right: 40, top: 10, bottom: 20 },
    yAxis: { type: 'category', data: names, inverse: true, axisLine: { lineStyle: { color: '#E2E8F0' } } },
    xAxis: { type: 'value', axisLine: { lineStyle: { color: '#E2E8F0' } }, splitLine: { lineStyle: { color: '#F1F5F9' } } },
    series: [{ type: 'bar', data: vals, itemStyle: { borderRadius: [0,6,6,0], color: new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:'#6366F1'},{offset:1,color:'#A5B4FC'}]) } }],
  });
}

function renderFunnel(data) {
  if (!funnel.value) return;
  const c = echarts.init(funnel.value); charts.push(c);
  c.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'funnel', left: '15%', right: '15%', top: 30, bottom: 30,
      width: '70%', sort: 'descending', gap: 2,
      label: { show: true, position: 'inside', formatter: '{b}\n{c}人', fontSize: 13 },
      data: data.map(d => ({ name: d.step, value: d.count })),
      itemStyle: { borderColor: '#fff', borderWidth: 2 },
    }],
  });
}

function renderHeat(data) {
  if (!heat.value || !data.length) return;
  const days = ['周一','周二','周三','周四','周五','周六','周日'];
  const hours = Array.from({length:24},(_,i)=>i);
  const matrix = Array.from({length:7},()=>Array(24).fill(0));
  data.forEach(d => { if(d.day>=1&&d.day<=7) matrix[d.day-1][d.hour]=d.value; });
  const c = echarts.init(heat.value); charts.push(c);
  const seriesData = [];
  matrix.forEach((row,i) => row.forEach((v,j) => seriesData.push([j,i,v])));
  c.setOption({
    tooltip: { formatter: p => `${days[p.value[1]]} ${p.value[0]}时: ${p.value[2]}次` },
    grid: { left: 70, right: 30, top: 10, bottom: 60 },
    xAxis: { type: 'category', data: hours.map(h=>h+'时'), axisLine:{lineStyle:{color:'#E2E8F0'}} },
    yAxis: { type: 'category', data: days, axisLine:{lineStyle:{color:'#E2E8F0'}} },
    visualMap: { min:0, max:Math.max(...data.map(d=>d.value),1), calculable:true, orient:'horizontal', left:'center', bottom:10, inRange:{color:['#EEF2FF','#C7D2FE','#818CF8','#6366F1','#4F46E5']} },
    series: [{ type: 'heatmap', data: seriesData, label:{show:true,fontSize:10} }],
  });
}

function renderUserPie() {
  if (!userPie.value || !groups.value.length) return;
  const c = echarts.init(userPie.value); charts.push(c);
  c.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
    legend: { orient: 'vertical', right: 10, top: 'center' },
    series: [{
      type: 'pie', radius: ['45%','75%'], center: ['40%','50%'],
      label: { formatter: '{b}\n{d}%', fontSize: 11 },
      data: groups.value.map(g => ({ name: g.name, value: g.count, itemStyle: { color: g.color } })),
    }],
  });
}

watch(activeTab, () => {
  nextTick(() => {
    charts.forEach(c => c.dispose());
    charts.length = 0;
    renderAll();
  });
});

let timer;
onMounted(() => { load(); timer = setInterval(load, 60000); });
onUnmounted(() => { clearInterval(timer); charts.forEach(c => c.dispose()); });
</script>

<style scoped>
.dashboard-page { }
.dash-tabs { display: flex; gap: 6px; background: #fff; border-radius: 12px; padding: 6px; margin-bottom: 20px; border: 1px solid #E2E8F0; }
.dash-tab { flex: 1; text-align: center; padding: 12px 8px; border-radius: 8px; cursor: pointer; color: #64748B; font-weight: 500; font-size: 14px; transition: all 0.2s; }
.dash-tab:hover { background: #F1F5F9; color: #1E293B; }
.dash-tab.active { background: linear-gradient(135deg, #6366F1, #4F46E5); color: #fff; box-shadow: 0 4px 12px rgba(99,102,241,0.3); }
.tab-icon { margin-right: 4px; }

/* KPI Cards */
.kpi-card { border: none; border-radius: 14px; transition: all 0.25s; }
.kpi-card:hover { transform: translateY(-2px); box-shadow: 0 8px 24px rgba(0,0,0,0.06); }
.kpi-inner { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; }
.kpi-label { font-size: 14px; color: #64748B; margin-bottom: 8px; }
.kpi-value { font-size: 34px; font-weight: 800; color: var(--kpi-color, #1E293B); line-height: 1.2; }
.kpi-desc { font-size: 12px; color: #94A3B8; margin-top: 4px; }
.kpi-icon-circle { width: 56px; height: 56px; border-radius: 14px; background: color-mix(in srgb, var(--kpi-color, #6366F1) 12%, #fff); display: flex; align-items: center; justify-content: center; font-size: 28px; }

.group-desc { color: #64748B; font-size: 13px; }

@media (max-width: 768px) {
  .dash-tabs { flex-wrap: wrap; }
  .dash-tab { flex: 0 0 48%; }
}
</style>
