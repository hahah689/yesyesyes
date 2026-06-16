<template>
  <div>
    <!-- === Category View === -->
    <template v-if="view === 'categories'">
      <div class="cate-admin-grid">
        <div v-for="g in categoryGroups" :key="g.name" class="cate-admin-card" :style="{'--accent': g.accent}">
          <div class="cate-admin-header">
            <span class="cate-admin-icon">{{ g.icon }}</span>
            <div>
              <div class="cate-admin-title">{{ g.name }}</div>
              <div class="cate-admin-count">{{ g.children.length }} 个分类</div>
            </div>
          </div>
          <div class="cate-admin-children">
            <div v-for="sub in g.children" :key="sub.id" class="cate-admin-sub" @click="enterCategory(sub)">
              <div class="sub-left">
                <span class="sub-name">{{ sub.name }}</span>
              </div>
              <div class="sub-right">
                <el-icon><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- === Product View === -->
    <template v-else>
      <!-- Breadcrumb -->
      <div class="breadcrumb-bar">
        <el-button text @click="backToCategories">
          <el-icon><ArrowLeft /></el-icon> 返回分类
        </el-button>
        <span class="breadcrumb-sep">/</span>
        <el-tag type="primary" size="large">{{ getGroupName(activeCate.id) }}</el-tag>
        <span class="breadcrumb-sep">/</span>
        <el-tag size="large">{{ activeCate.name }}</el-tag>
        <span class="breadcrumb-count">共 {{ total }} 件商品</span>
      </div>

      <!-- Filter Bar -->
      <el-card>
        <el-row :gutter="16" align="middle">
          <el-col :span="4">
            <el-select v-model="filterStatus" placeholder="全部状态" clearable @change="reload" style="width:100%">
              <el-option label="上架中" :value="1" />
              <el-option label="预售" :value="2" />
              <el-option label="已下架" :value="0" />
            </el-select>
          </el-col>
          <el-col :span="14">
            <el-input v-model="filterKeyword" placeholder="搜索商品名称..." clearable @keyup.enter="reload" @clear="reload">
              <template #append><el-button @click="reload">搜索</el-button></template>
            </el-input>
          </el-col>
          <el-col :span="6" style="text-align:right">
            <el-radio-group v-model="sortBy" @change="reload" size="small">
              <el-radio-button value="sales">销量</el-radio-button>
              <el-radio-button value="price">价格</el-radio-button>
              <el-radio-button value="created_at">新品</el-radio-button>
            </el-radio-group>
          </el-col>
        </el-row>
      </el-card>

      <!-- Product Table -->
      <el-table :data="products" border style="margin-top:16px">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="图片" width="80">
          <template #default="{row}">
            <img :src="getProductImage(row, 100)" style="width:50px;height:50px;object-fit:cover;border-radius:6px" />
          </template>
        </el-table-column>
        <el-table-column prop="name" label="名称" min-width="160" />
        <el-table-column label="分类" width="100">
          <template #default="{row}">
            <el-tag size="small">{{ getCatName(row.category_id) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="价格" width="100"><template #default="{row}">¥{{ Number(row.price).toFixed(2) }}</template></el-table-column>
        <el-table-column label="销量" width="70" prop="sales" />
        <el-table-column label="库存" width="70" prop="stock" />
        <el-table-column label="状态" width="80">
          <template #default="{row}">
            <el-tag :type="row.status===1?'success':row.status===2?'warning':'info'" size="small">
              {{ row.status===1?'上架':row.status===2?'预售':'下架' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{row}">
            <el-button size="small" :type="row.status===1?'warning':'success'" @click="toggle(row)">
              {{ row.status===1?'下架':'上架' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="products.length === 0" description="暂无商品" />

      <el-pagination v-if="total > 20" v-model:current-page="page" :total="total" :page-size="20" layout="total, prev, pager, next" @current-change="loadProducts" style="margin-top:16px;justify-content:center" />
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '@/utils/api';
import { ElMessage } from 'element-plus';
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue';
import { getProductImage } from '@/utils/productImage';

const view = ref('categories');
const activeCate = ref(null);
const products = ref([]);
const categories = ref([]);
const page = ref(1);
const total = ref(0);
const filterStatus = ref(null);
const filterKeyword = ref('');
const sortBy = ref('sales');

const catMap = ref({});
const categoryGroups = ref([]);
const GROUP_CONFIG = [
  { name: '数码电器', icon: '📱', ids: [1,2,3], accent: '#6366F1' },
  { name: '服饰美妆', icon: '👗', ids: [4,5], accent: '#EC4899' },
  { name: '居家生活', icon: '🏡', ids: [6,7,8], accent: '#10B981' },
  { name: '文娱母婴', icon: '🎯', ids: [9,10], accent: '#F59E0B' },
];

function getCatName(cid) { return catMap.value[cid] || '未分类'; }
function getGroupName(cid) {
  for (const g of categoryGroups.value) {
    if (g.children.some(c => c.id === cid)) return g.name;
  }
  return '';
}

function buildCategoryGroups(cats) {
  categoryGroups.value = GROUP_CONFIG.map(g => ({
    ...g, children: cats.filter(c => g.ids.includes(c.id)),
  })).filter(g => g.children.length > 0);
}

async function loadCategories() {
  try {
    const res = await apiClient.get('/products/categories/all');
    categories.value = res || [];
    catMap.value = {};
    for (const c of categories.value) catMap.value[c.id] = c.name;
    buildCategoryGroups(res || []);
  } catch (e) {}
}

function enterCategory(cat) {
  activeCate.value = cat;
  page.value = 1;
  filterStatus.value = null;
  filterKeyword.value = '';
  view.value = 'products';
  loadProducts();
}

function backToCategories() {
  view.value = 'categories';
  activeCate.value = null;
  products.value = [];
}

function reload() { page.value = 1; loadProducts(); }

async function loadProducts() {
  if (!activeCate.value) return;
  const params = { page: page.value, page_size: 20, category_id: activeCate.value.id, sort_by: sortBy.value };
  if (filterStatus.value !== null) params.status = filterStatus.value;
  if (filterKeyword.value) params.keyword = filterKeyword.value;
  try {
    const r = await apiClient.get('/products', { params });
    products.value = r.products || [];
    total.value = r.total || 0;
  } catch (e) {}
}

async function toggle(p) {
  await apiClient.put(`/admin/products/${p.id}/toggle`);
  ElMessage.success('操作成功');
  loadProducts();
}

onMounted(loadCategories);
</script>

<style scoped>
/* Category Grid */
.cate-admin-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; }
.cate-admin-card { background: #fff; border: 1px solid #E2E8F0; border-radius: 16px; overflow: hidden; transition: all 0.25s; }
.cate-admin-card:hover { transform: translateY(-3px); box-shadow: 0 12px 32px rgba(0,0,0,0.06); border-color: var(--accent); }
.cate-admin-header { padding: 20px 20px 14px; border-bottom: 2px solid var(--accent, #6366F1); display: flex; align-items: center; gap: 12px; }
.cate-admin-icon { font-size: 36px; line-height: 1; }
.cate-admin-title { font-size: 17px; font-weight: 700; color: #1E293B; }
.cate-admin-count { font-size: 12px; color: #94A3B8; margin-top: 2px; }
.cate-admin-children { padding: 10px 12px; }
.cate-admin-sub { display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; border-radius: 10px; cursor: pointer; transition: all 0.15s; margin: 2px 0; }
.cate-admin-sub:hover { background: #EEF2FF; }
.cate-admin-sub .sub-name { font-size: 14px; color: #475569; }
.cate-admin-sub:hover .sub-name { color: #4F46E5; font-weight: 600; }
.sub-right { color: #94A3B8; transition: all 0.15s; }
.cate-admin-sub:hover .sub-right { color: #4F46E5; transform: translateX(2px); }

/* Breadcrumb */
.breadcrumb-bar { display: flex; align-items: center; gap: 8px; padding: 8px 0 16px; }
.breadcrumb-sep { color: #94A3B8; }
.breadcrumb-count { color: #94A3B8; font-size: 13px; margin-left: auto; }

@media (max-width: 768px) { .cate-admin-grid { grid-template-columns: repeat(2, 1fr); } }
</style>
