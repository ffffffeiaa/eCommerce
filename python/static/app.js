const { createApp, ref, reactive, onMounted, computed } = Vue;

const TOKEN_KEY = "ecom_access_token";
const PAGE_SIZE = 15;

const app = createApp({
  setup() {
    const isLoggedIn = ref(false);
    const user = ref(null);
    const loginForm = reactive({ username: 'alice', password: '123456' });
    const loading = reactive({ login: false, products: false });
    const error = reactive({ login: '', products: '' });
    
    // Pagination & Filter state
    const products = ref([]);
    const marketingCopies = ref(new Map());
    const currentPage = ref(1);
    const searchQuery = ref('');
    const currentCategory = ref('all');
    
    const categories = [
      { id: 'all', name: '全部推荐' },
      { id: 'electronics', name: '数码家电' },
      { id: 'clothing', name: '服饰箱包' },
      { id: 'food', name: '食品生鲜' },
      { id: 'home', name: '家居日用' },
      { id: 'beauty', name: '美妆个护' }
    ];

    const apiFetch = async (url, options = {}) => {
      const headers = {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      };
      const token = localStorage.getItem(TOKEN_KEY);
      if (token) headers.Authorization = `Bearer ${token}`;
      
      const response = await fetch(url, { ...options, headers });
      const text = await response.text();
      const data = text ? JSON.parse(text) : {};
      if (!response.ok) {
        throw new Error(data.detail || `请求失败：${response.status}`);
      }
      return data;
    };

    const setDemoUser = (username) => {
      loginForm.username = username;
      loginForm.password = '123456';
    };

    const handleLogin = async () => {
      loading.login = true;
      error.login = '';
      try {
        const payload = {
          username: loginForm.username.trim(),
          password: loginForm.password,
        };
        const data = await apiFetch("/api/v1/auth/login", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        localStorage.setItem(TOKEN_KEY, data.access_token);
        user.value = data.user;
        isLoggedIn.value = true;
        await fetchProducts(true);
      } catch (err) {
        error.login = err.message || "登录失败";
      } finally {
        loading.login = false;
      }
    };

    const handleLogout = () => {
      localStorage.removeItem(TOKEN_KEY);
      isLoggedIn.value = false;
      user.value = null;
      products.value = [];
      currentPage.value = 1;
    };

    const fetchProducts = async (isNewSearch = false) => {
      if (isNewSearch) {
        currentPage.value = 1;
        products.value = [];
        marketingCopies.value.clear();
      }
      
      loading.products = true;
      error.products = '';
      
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
        error.products = err.message || "加载商品失败";
      } finally {
        loading.products = false;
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

    const getMarketingCopy = (productId) => {
      return marketingCopies.value.get(productId);
    };

    // Initialization
    onMounted(async () => {
      const token = localStorage.getItem(TOKEN_KEY);
      if (token) {
        try {
          user.value = await apiFetch("/api/v1/auth/me");
          isLoggedIn.value = true;
          await fetchProducts(true);
        } catch {
          localStorage.removeItem(TOKEN_KEY);
        }
      }
    });

    return {
      isLoggedIn, user, loginForm, loading, error,
      products, categories, currentCategory, searchQuery,
      handleLogin, handleLogout, setDemoUser,
      handleSearch, setCategory, resetFilters, loadMore,
      getMarketingCopy
    };
  }
});

app.mount('#app');
