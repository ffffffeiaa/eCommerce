<template>
  <article class="product-card glass">
    <div class="product-header">
      <div>
        <div class="product-brand">{{ product.brand || '精选品牌' }} · {{ product.category }}</div>
        <h3 class="product-title" :title="product.name">{{ product.name }}</h3>
      </div>
    </div>
    
    <div class="product-price">
      <span class="currency">¥</span>
      <span class="amount">{{ product.price.toFixed(2) }}</span>
    </div>
    
    <div class="product-meta">
      <span class="tag">月销 {{ product.score || 100 }}+</span>
      <span class="tag">库存 {{ product.stock }}件</span>
    </div>
    
    <div class="product-copy">
      {{ marketingCopy || product.description || '根据你的近期偏好推荐。' }}
    </div>
    
    <div class="product-footer">
      <button class="btn btn-primary" style="width: 100%;">
        立即购买
      </button>
    </div>
  </article>
</template>

<script setup>
defineProps({
  product: {
    type: Object,
    required: true
  },
  marketingCopy: {
    type: String,
    default: ''
  }
})
</script>
