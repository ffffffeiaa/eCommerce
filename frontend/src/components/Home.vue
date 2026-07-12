<template>
  <section class="home-view">
    <header class="topbar">
      <div>
        <h1>为你推荐</h1>
        <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.25rem;">
          基于你的偏好：{{ user?.preferred_categories?.join(' / ') || '通用偏好' }}
        </div>
      </div>
      <div class="user-info">
        <span>{{ user?.display_name || user?.username }}</span>
        <button @click="emit('logout')" class="btn btn-outline" style="padding: 0.5rem 1rem;">退出</button>
      </div>
    </header>

    <div class="search-filter-bar">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input v-model="searchQuery" @keyup.enter="handleSearch" placeholder="搜索商品名称或描述..." />
      </div>
      <button @click="handleSearch" class="btn btn-primary" :disabled="loading">搜索</button>
      <button @click="resetFilters" class="btn btn-outline">重置</button>
    </div>

    <div class="category-tabs">
      <button 
        v-for="cat in categories" 
        :key="cat.id" 
        class="category-tab" 
        :class="{ active: currentCategory === cat.id }"
        @click="setCategory(cat.id)"
      >
        {{ cat.name }}
      </button>
    </div>

    <div v-if="error" class="error-msg" style="margin-bottom: 2rem;">
      {{ error }}
    </div>

    <transition-group name="list" tag="div" class="product-grid">
      <ProductCard 
        v-for="product in products" 
        :key="product.product_id" 
        :product="product" 
        :marketingCopy="marketingCopies.get(product.product_id)"
      />
    </transition-group>

    <div v-if="products.length === 0 && !loading" class="empty-state glass">
      <p>没有找到相关商品</p>
      <button @click="resetFilters" class="btn btn-primary" style="margin-top: 1rem;">查看全部推荐</button>
    </div>

    <div class="loading-more">
      <button 
        v-if="products.length > 0" 
        class="btn btn-outline" 
        @click="loadMore"
        :disabled="loading"
        style="min-width: 200px;"
      >
        <span v-if="loading" class="loading-spinner" style="margin: 0 auto;"></span>
        <span v-else>加载更多商品</span>
      </button>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { apiFetch } from '../utils/api.js'
import ProductCard from './ProductCard.vue'

const props = defineProps({
  user: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['logout'])

const PAGE_SIZE = 15;
const products = ref([])
const marketingCopies = ref(new Map())
const currentPage = ref(1)
const searchQuery = ref('')
const currentCategory = ref('all')
const loading = ref(false)
const error = ref('')

const categories = [
  { id: 'all', name: '全部推荐' },
  { id: 'electronics', name: '数码家电' },
  { id: 'clothing', name: '服饰箱包' },
  { id: 'food', name: '食品生鲜' },
  { id: 'home', name: '家居日用' },
  { id: 'beauty', name: '美妆个护' }
];

const fetchProducts = async (isNewSearch = false) => {
  if (isNewSearch) {
    currentPage.value = 1;
    products.value = [];
    marketingCopies.value.clear();
  }
  
  loading.value = true;
  error.value = '';
  
  try {
    let url = `/api/v1/me/recommendations?num_items=${PAGE_SIZE}&page=${currentPage.value}`;
    if (currentCategory.value !== 'all') {
      url += `&category=${encodeURIComponent(currentCategory.value)}`;
    }
    if (searchQuery.value.trim()) {
      url += `&query=${encodeURIComponent(searchQuery.value.trim())}`;
    }
    
    const data = await apiFetch(url);
    
    // Append products
    const newProducts = data.products || [];
    products.value = [...products.value, ...newProducts];
    
    // Save marketing copies
    (data.marketing_copies || []).forEach(item => {
      marketingCopies.value.set(item.product_id, item.copy);
    });
    
  } catch (err) {
    error.value = err.message || "加载商品失败";
  } finally {
    loading.value = false;
  }
};

const handleSearch = () => {
  fetchProducts(true);
};

const setCategory = (catId) => {
  currentCategory.value = catId;
  fetchProducts(true);
};

const resetFilters = () => {
  searchQuery.value = '';
  currentCategory.value = 'all';
  fetchProducts(true);
};

const loadMore = () => {
  currentPage.value++;
  fetchProducts();
};

onMounted(() => {
  fetchProducts(true);
});
</script>
