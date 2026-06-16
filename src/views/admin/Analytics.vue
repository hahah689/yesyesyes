<template>
  <div class="analytics-page">
    <!-- Top row: Funnel + Period Selector -->
    <el-row :gutter="20">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header-row">
              <span>🔽 用户行为漏斗</span>
              <el-radio-group v-model="funnelDays" size="small" @change="loadAll">
                <el-radio-button :value="7">7天</el-radio-button>
                <el-radio-button :value="30">30天</el-radio-button>
                <el-radio-button :value="90">90天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="funnel" style="height:420px"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" header="📋 各环节转化率">
          <div class="funnel-stats">
            <div v-for="(s, i) in funnelSteps" :key="s.name" class="funnel-step">
              <div class="step-header">
                <span class="step-dot" :style="{background: stepColor(i)}"></span>
                <span class="step-name">{{ s.name }}</span>
                <span class="step-count">{{ formatNum(s.count) }}</span>
              </div>
              <el-progress :percentage="s.rate" :stroke-width="8" :color="stepColor(i)" />
              <span class="step-rate">转化率 {{ s.rate }}%</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Bottom row: Product Conversion -->
    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="12">
        <el-card shadow="hover" header="🔍 商品转化对比">
          <div class="product-input-row">
            <el-input-number v-model="pid" :min="1" placeholder="商品ID" controls-position="right" style="width:160px" />
            <el-button type="primary" @click="loadProduct" :loading="prodLoading">分析</el-button>
          </div>
          <div ref="conv" style="height:320px;margin-top:12px"></div>
          <el-empty v-if="!convData.length" description="输入商品ID，分析各环节转化" :image-size="80" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" header="📊 漏斗建议">
          <el-timeline>
            <el-timeline-item v-if="funnelSteps.length > 1 && funnelSteps[0].rate > 0" 
              :timestamp="'浏览→点击 ' + funnelSteps[1]?.rate + '%'" placement="top" color="#F59E0B">
              {{ funnelSteps[1]?.rate < 30 ? '⚠️ 点击率偏低，建议优化商品图片和标题吸引力' : '✅ 点击率良好' }}
            </el-timeline-item>
            <el-timeline-item v-if="funnelSteps.length > 2"
              :timestamp="'点击→加购 ' + funnelSteps[2]?.rate + '%'" placement="top" color="#6366F1">
              {{ funnelSteps[2]?.rate < 15 ? '⚠️ 加购转化不足，建议增加促销活动和优惠券引导' : '✅ 加购转化正常' }}
            </el-timeline-item>
            <el-timeline-item v-if="funnelSteps.length > 3"
              :timestamp="'加购→下单 ' + funnelSteps[3]?.rate + '%'" placement="top" color="#10B981">
              {{ funnelSteps[3]?.rate < 20 ? '⚠️ 下单意愿弱，检查价格竞争力和运费策略' : '✅ 下单转化较好' }}
            </el-timeline-item>
            <el-timeline-item v-if="funnelSteps.length > 4"
              :timestamp="'下单→支付 ' + funnelSteps[4]?.rate + '%'" placement="top" color="#F43F5E">
              {{ funnelSteps[4]?.rate < 50 ? '⚠️ 支付流失严重，优化支付流程和支付方式' : '✅ 支付环节健康' }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue';
import * as echarts from 'echarts';
import apiClient from '@/utils/api';

const funnel = ref(null);
const conv = ref(null);
const pid = ref(1);
const funnelDays = ref(30);
const funnelSteps = ref([]);
const convData = ref([]);
const prodLoading = ref(false);
const charts = [];

function stepColor(i) {
  return ['#6366F1', '#8B5CF6', '#F59E0B', '#10B981', '#F43F5E'][i] || '#94A3B8';
}
function formatNum(n) { return n > 9999 ? (n/10000).toFixed(1)+'万' : n.toLocaleString(); }

async function loadAll() {
  try {
    const r = await apiClient.get('/analytics/funnel', { params: { days: funnelDays.value } });
    const data = r?.funnel || [];
    funnelSteps.value = data;
    renderFunnel(data);
  } catch(e) {}
}

function renderFunnel(data) {
  if (!funnel.value) return;
  charts.forEach(c => c.dispose());
  charts.length = 0;
  const c = echarts.init(funnel.value); charts.push(c);
  c.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
    series: [{
      type: 'funnel', left: '12%', right: '12%', top: 30, bottom: 30, width: '76%',
      sort: 'descending', gap: 3,
      label: { show: true, position: 'inside', formatter: '{b}\n{c} 人', fontSize: 13, color: '#fff', fontWeight: 600 },
      labelLine: { show: false },
      data: data.map(d => ({ name: d.step, value: d.count })),
      itemStyle: { borderColor: '#fff', borderWidth: 3, borderRadius: 4 },
    }],
  });
}

async function loadProduct() {
  prodLoading.value = true;
  try {
    const r = await apiClient.get(`/geo/product-conversion/${pid.value}`);
    const data = r?.conversion || [];
    convData.value = data;
    if (conv.value) {
      const c = echarts.init(conv.value);
      charts.push(c);
      c.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 40, right: 20, top: 20, bottom: 60 },
        xAxis: { type: 'category', data: data.map(d => d.step), axisLabel: { rotate: 15 } },
        yAxis: { type: 'value', splitLine: { lineStyle: { color: '#F1F5F9' } } },
        series: [{
          type: 'bar', data: data.map(d => d.count),
          itemStyle: { borderRadius: [6,6,0,0], color: new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#6366F1'},{offset:1,color:'#A5B4FC'}]) },
          barWidth: '40%',
        }],
      });
    }
  } catch(e) {} finally { prodLoading.value = false; }
}

onMounted(loadAll);
</script>

<style scoped>
.card-header-row { display: flex; justify-content: space-between; align-items: center; }
.funnel-stats { display: flex; flex-direction: column; gap: 16px; }
.funnel-step { }
.step-header { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.step-dot { width: 10px; height: 10px; border-radius: 50%; }
.step-name { font-size: 14px; font-weight: 500; color: #334155; }
.step-count { margin-left: auto; font-weight: 700; color: #1E293B; font-size: 14px; }
.step-rate { font-size: 12px; color: #94A3B8; margin-top: 2px; display: block; }
.product-input-row { display: flex; gap: 12px; align-items: center; }
</style>
