<template>
  <div class="home-page">
    <!-- Hero Banner -->
    <el-carousel :interval="5000" arrow="always" height="420px" indicator-position="outside">
      <el-carousel-item v-for="(b, i) in banners" :key="i">
        <div class="hero-banner" :style="{ background: b.gradient }">
          <div class="hero-content">
            <div class="hero-badge">{{ b.badge }}</div>
            <h1 class="hero-title">{{ b.title }}</h1>
            <p class="hero-sub">{{ b.subtitle }}</p>
            <el-button class="hero-btn" size="large" round @click="$router.push(b.link)">{{ b.action }}</el-button>
          </div>
          <div class="hero-visual">
            <div class="hero-shape"></div>
            <span class="hero-emoji">{{ b.emoji }}</span>
          </div>
        </div>
      </el-carousel-item>
      <!-- 为你推荐 Slide -->
      <el-carousel-item v-if="displayRecs.length > 0">
        <div class="hero-banner rec-slide">
          <div class="rec-header">
            <span class="rec-badge">🎯 为你推荐</span>
            <div class="rec-header-right">
              <el-button size="small" round text @click="refreshRecs" :loading="recLoading" class="refresh-btn">🔄 换一换</el-button>
              <router-link to="/products" class="rec-more">查看更多 →</router-link>
            </div>
          </div>
          <div class="rec-grid">
            <div v-for="p in displayRecs" :key="p.id" class="rec-card" @click="$router.push(`/products/${p.id}`)">
              <div class="rec-img"><img :src="getProductImage(p, 300)" :alt="p.name" /></div>
              <div class="rec-info"><div class="rec-name">{{ p.name }}</div><div class="rec-price">¥{{ Number(p.price).toFixed(2) }}</div></div>
            </div>
          </div>
        </div>
      </el-carousel-item>
    </el-carousel>

    <!-- Category Navigation -->
    <div class="section">
      <div class="section-header">
        <h3 class="section-title">品类导航</h3>
        <span class="section-sub">探索你感兴趣的商品分类</span>
      </div>
      <div class="cate-masonry">
        <div v-for="cat in categories" :key="cat.id" class="cate-brick"
          :style="{'--cat-color': cat.color, '--cat-bg': cat.bg}"
          @click="$router.push(`/products?category_id=${cat.id}`)">
          <div class="cate-bg-pattern"></div>
          <div class="cate-brick-inner">
            <span class="cate-brick-emoji">{{ cat.emoji }}</span>
            <div class="cate-brick-text">
              <span class="cate-brick-name">{{ cat.name }}</span>
              <span class="cate-brick-hint">点击探索 →</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Coupons -->
    <div class="coupon-section" v-if="couponBanners.length > 0">
      <div class="section-header">
        <h3 class="section-title">限时优惠券</h3>
        <router-link to="/profile" class="section-more">领券中心 →</router-link>
      </div>
      <div class="coupon-banner-list">
        <div v-for="c in couponBanners" :key="c.id" class="coupon-banner" @click="quickCollect(c)">
          <div class="cb-left">
            <template v-if="c.discount > 1">
              <span class="cb-currency">¥</span><span class="cb-amount">{{ c.discount }}</span>
            </template>
            <template v-else>
              <span class="cb-amount">{{ Math.round(c.discount * 100) }}</span><span class="cb-currency">%</span>
            </template>
            <div class="cb-label">{{ c.name }}</div>
          </div>
          <div class="cb-divider"></div>
          <div class="cb-right">
            <div class="cb-cond">{{ c.min_amount > 0 ? '满¥' + c.min_amount + '可用' : '无门槛使用' }}</div>
            <div class="cb-stock">剩余 {{ c.stock - c.used }} 张</div>
            <el-button v-if="!collectedIds.has(c.id)" round size="small" class="collect-btn">立即领取</el-button>
            <el-tag v-else type="success" round size="small">✓ 已领取</el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- Hot Products -->
    <div class="section section-alt">
      <div class="section-header">
        <h3 class="section-title">🔥 热门推荐</h3>
        <router-link to="/products?sort=sales" class="section-more">查看更多 →</router-link>
      </div>
      <ProductCardGrid :products="hotProducts" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '@/utils/api';
import { track } from '@/utils/behavior-tracker';
import { ElMessage } from 'element-plus';
import { getProductImage } from '@/utils/productImage';
import ProductCardGrid from '@/components/ProductCardGrid.vue';

// Category emoji + color mapping
const CAT_META = {
  1: { emoji: '📱', color: '#6366F1', bg: 'linear-gradient(135deg, #EEF2FF, #E0E7FF)' },
  2: { emoji: '💻', color: '#8B5CF6', bg: 'linear-gradient(135deg, #F3F0FF, #EDE9FE)' },
  3: { emoji: '🏠', color: '#06B6D4', bg: 'linear-gradient(135deg, #ECFEFF, #CFFAFE)' },
  4: { emoji: '👗', color: '#F43F5E', bg: 'linear-gradient(135deg, #FFF1F2, #FFE4E6)' },
  5: { emoji: '💄', color: '#EC4899', bg: 'linear-gradient(135deg, #FDF2F8, #FCE7F3)' },
  6: { emoji: '🍎', color: '#F59E0B', bg: 'linear-gradient(135deg, #FFFBEB, #FEF3C7)' },
  7: { emoji: '🛋️', color: '#10B981', bg: 'linear-gradient(135deg, #ECFDF5, #D1FAE5)' },
  8: { emoji: '⚽', color: '#3B82F6', bg: 'linear-gradient(135deg, #EFF6FF, #DBEAFE)' },
  9: { emoji: '📚', color: '#A855F7', bg: 'linear-gradient(135deg, #FAF5FF, #F3E8FF)' },
  10: { emoji: '🧸', color: '#14B8A6', bg: 'linear-gradient(135deg, #F0FDFA, #CCFBF1)' },
};

const categories = ref([]);
const recommendations = ref([]);
const displayRecs = ref([]);
const recLoading = ref(false);
const recStart = ref(0);
const hotProducts = ref([]);
const couponBanners = ref([]);
const collectedIds = ref(new Set());

const banners = [
  { badge: 'AI 智能', title: '智能零售新体验', subtitle: 'AI 驱动的个性化推荐引擎，懂你所需', gradient: 'linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #A855F7 100%)', emoji: '🛍️', action: '立即探索', link: '/products' },
  { badge: '限时特惠', title: '新品限时优惠', subtitle: '精选品质好物 · 超值折扣等你来抢', gradient: 'linear-gradient(135deg, #EC4899 0%, #F43F5E 100%)', emoji: '🎁', action: '抢购好物', link: '/products?sort=created_at' },
  { badge: '会员专享', title: '会员专属福利', subtitle: '注册即享会员价 · 积分兑换更多惊喜', gradient: 'linear-gradient(135deg, #06B6D4 0%, #3B82F6 100%)', emoji: '👑', action: '了解更多', link: '/register' },
];

onMounted(async () => {
  try {
    const [catRes, recRes, hotRes] = await Promise.all([
      apiClient.get('/products/categories/all'),
      apiClient.get('/recommendations/for-me'),
      apiClient.get('/recommendations/popular?limit=8'),
    ]);
    categories.value = (catRes || []).map(c => ({
      ...c,
      emoji: CAT_META[c.id]?.emoji || '📦',
      color: CAT_META[c.id]?.color || '#94A3B8',
      bg: CAT_META[c.id]?.bg || 'linear-gradient(135deg,#F8FAFC,#F1F5F9)',
    }));
    recommendations.value = recRes?.products || [];
    displayRecs.value = (recRes?.products || []).slice(0, 6);
    hotProducts.value = hotRes?.products || [];
  } catch (e) {}
  try {
    const availRes = await apiClient.get('/coupons/available');
    couponBanners.value = (availRes?.coupons || []).slice(0, 4);
  } catch (e) {}
  track('view', { source_page: 'home' });
});

async function quickCollect(coupon) {
  try {
    const res = await apiClient.post(`/coupons/collect/${coupon.id}`);
    if (res.success) { collectedIds.value.add(coupon.id); ElMessage.success('领取成功'); }
    else { ElMessage.warning(res.msg || '领取失败'); }
  } catch (e) {}
}

async function refreshRecs() {
  recLoading.value = true;
  try {
    const res = await apiClient.get('/recommendations/for-me');
    const all = res?.products || [];
    recommendations.value = all;
    // Rotate display window for variety
    recStart.value = (recStart.value + 6) % Math.max(all.length, 6);
    const rotated = [...all.slice(recStart.value), ...all.slice(0, recStart.value)];
    displayRecs.value = rotated.slice(0, 6);
  } catch (e) {
    // Fallback: shuffle existing
    const arr = [...recommendations.value];
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    displayRecs.value = arr.slice(0, 6);
  } finally { recLoading.value = false; }
}
</script>

<style scoped>
/* Hero Banner */
.hero-banner { height: 100%; display: flex; align-items: center; justify-content: space-between; padding: 0 80px; position: relative; overflow: hidden; }
.hero-content { color: #fff; z-index: 2; max-width: 420px; }
.hero-badge { display: inline-block; background: rgba(255,255,255,0.2); backdrop-filter: blur(10px); padding: 4px 16px; border-radius: 20px; font-size: 13px; margin-bottom: 16px; }
.hero-title { font-size: 42px; font-weight: 800; margin: 0 0 12px; letter-spacing: 2px; text-shadow: 0 2px 8px rgba(0,0,0,0.15); }
.hero-sub { font-size: 18px; opacity: 0.9; margin-bottom: 24px; }
.hero-btn { background: #fff !important; color: #6366F1 !important; font-weight: 600; border: none !important; box-shadow: 0 4px 16px rgba(0,0,0,0.15); }
.hero-btn:hover { transform: translateY(-2px); box-shadow: 0 6px 24px rgba(0,0,0,0.2); }
.hero-visual { position: relative; z-index: 1; }
.hero-shape { width: 280px; height: 280px; background: rgba(255,255,255,0.1); border-radius: 50%; position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); }
.hero-emoji { font-size: 120px; position: relative; z-index: 2; filter: drop-shadow(0 8px 24px rgba(0,0,0,0.15)); }

/* Rec Slide */
.rec-slide { flex-direction: column; align-items: stretch; padding: 16px 40px; background: linear-gradient(135deg, #F8FAFC 0%, #EEF2FF 100%) !important; }
.rec-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-shrink: 0; }
.rec-header-right { display: flex; align-items: center; gap: 12px; }
.rec-badge { background: linear-gradient(135deg, #6366F1, #8B5CF6); color: #fff; padding: 5px 16px; border-radius: 20px; font-size: 15px; font-weight: 700; }
.refresh-btn { color: #6366F1 !important; font-weight: 500; font-size: 13px; }
.refresh-btn:hover { background: #EEF2FF !important; }
.rec-more { color: #6366F1; font-size: 13px; text-decoration: none; font-weight: 500; }
.rec-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; flex: 1; align-content: start; }
.rec-card { background: #fff; border-radius: 12px; overflow: hidden; cursor: pointer; border: 1px solid #E2E8F0; transition: all 0.25s; display: flex; flex-direction: column; }
.rec-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.08); border-color: #C7D2FE; }
.rec-img { width: 100%; height: 105px; flex-shrink: 0; overflow: hidden; background: #F8FAFC; }
.rec-img img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.3s; }
.rec-card:hover .rec-img img { transform: scale(1.05); }
.rec-info { padding: 8px 12px 10px; flex-shrink: 0; display: flex; flex-direction: column; gap: 2px; }
.rec-name { font-size: 13px; font-weight: 600; color: #1E293B; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.rec-price { font-size: 15px; font-weight: 800; color: #F43F5E; }

/* Sections */
.section { padding: 40px 0; }
.section-alt { margin: 0 -20px; padding: 40px 20px; background: linear-gradient(180deg, #F8FAFC 0%, #EEF2FF 50%, #F8FAFC 100%); }
.section-header { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 22px; }
.section-title { font-size: 24px; font-weight: 700; color: #1E293B; margin: 0; }
.section-sub { color: #94A3B8; font-size: 14px; margin-left: 12px; }
.section-more { color: #6366F1; font-size: 14px; text-decoration: none; font-weight: 500; }
.section-more:hover { color: #4F46E5; }

/* Category Masonry */
.cate-masonry { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; }
.cate-brick { position: relative; border-radius: 16px; overflow: hidden; cursor: pointer; transition: all 0.35s cubic-bezier(0.4,0,0.2,1); min-height: 110px; }
.cate-bg-pattern { position: absolute; inset: 0; background: var(--cat-bg); opacity: 0.6; transition: opacity 0.3s; }
.cate-brick-inner { position: relative; z-index: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; padding: 20px; gap: 10px; }
.cate-brick-emoji { font-size: 42px; line-height: 1; transition: transform 0.35s cubic-bezier(0.4,0,0.2,1); filter: drop-shadow(0 2px 4px rgba(0,0,0,0.08)); }
.cate-brick-text { text-align: center; }
.cate-brick-name { font-size: 14px; font-weight: 700; color: #1E293B; }
.cate-brick-hint { font-size: 12px; color: #94A3B8; margin-top: 4px; opacity: 0; transform: translateY(6px); transition: all 0.35s; display: block; }
.cate-brick:hover { transform: translateY(-5px); box-shadow: 0 14px 36px rgba(0,0,0,0.08); }
.cate-brick:hover .cate-bg-pattern { opacity: 1; }
.cate-brick:hover .cate-brick-emoji { transform: scale(1.15) rotate(-3deg); }
.cate-brick:hover .cate-brick-hint { opacity: 1; transform: translateY(0); }

/* Coupon Section */
.coupon-section { padding: 40px 0; background: linear-gradient(135deg, #FFF1F2 0%, #FEF2F2 50%, #FFF5F5 100%); margin: 0 -20px; padding: 40px 20px; }
.coupon-banner-list { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.coupon-banner { background: #fff; border: 1px solid #FECACA; border-radius: 14px; display: flex; align-items: stretch; overflow: hidden; cursor: pointer; transition: all 0.25s; }
.coupon-banner:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(244,63,94,0.12); }
.cb-left { flex: 0 0 110px; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 18px; background: linear-gradient(135deg, #FEF2F2, #FFF1F2); }
.cb-amount { font-size: 36px; font-weight: 800; line-height: 1; color: #F43F5E; }
.cb-currency { font-size: 16px; font-weight: 600; color: #F43F5E; }
.cb-label { font-size: 12px; color: #64748B; margin-top: 4px; text-align: center; }
.cb-divider { width: 1px; background: #FECACA; }
.cb-right { flex: 1; display: flex; flex-direction: column; align-items: flex-end; justify-content: center; padding: 12px 16px; gap: 6px; }
.cb-cond { font-size: 13px; color: #475569; font-weight: 500; }
.cb-stock { font-size: 11px; color: #94A3B8; }
.collect-btn { background: #F43F5E !important; border-color: #F43F5E !important; color: #fff !important; }

@media (max-width: 1024px) { .cate-masonry { grid-template-columns: repeat(3, 1fr); } .coupon-banner-list { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 768px) {
  .hero-banner { padding: 0 32px; }
  .hero-title { font-size: 28px; }
  .hero-visual { display: none; }
  .cate-masonry { grid-template-columns: repeat(2, 1fr); }
  .coupon-banner-list { grid-template-columns: 1fr; }
  .coupon-section, .section-alt { margin: 0 -12px; padding: 32px 12px; }
}
</style>
