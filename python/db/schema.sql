CREATE DATABASE IF NOT EXISTS ecommerce
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ecommerce;

CREATE TABLE IF NOT EXISTS users (
  user_id VARCHAR(64) PRIMARY KEY,
  age INT NULL,
  gender VARCHAR(32) NULL,
  city VARCHAR(128) NULL,
  segments JSON NULL,
  preferred_categories JSON NULL,
  price_min DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  price_max DECIMAL(12,2) NOT NULL DEFAULT 10000.00,
  recent_views JSON NULL,
  recent_purchases JSON NULL,
  rfm_score JSON NULL,
  real_time_tags JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_city (city),
  INDEX idx_users_updated_at (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS user_accounts (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  user_id VARCHAR(64) NOT NULL,
  username VARCHAR(64) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  display_name VARCHAR(128) NOT NULL,
  avatar_url VARCHAR(1024) NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  last_login_at TIMESTAMP NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_user_accounts_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  UNIQUE KEY uq_user_accounts_username (username),
  INDEX idx_user_accounts_user_id (user_id),
  INDEX idx_user_accounts_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS products (
  product_id VARCHAR(64) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  category VARCHAR(128) NOT NULL,
  price DECIMAL(12,2) NOT NULL,
  description TEXT NULL,
  brand VARCHAR(128) NULL,
  seller_id VARCHAR(64) NULL,
  stock INT NOT NULL DEFAULT 0,
  tags JSON NULL,
  score DECIMAL(8,4) NOT NULL DEFAULT 0.0000,
  image_url VARCHAR(1024) NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_products_category (category),
  INDEX idx_products_brand (brand),
  INDEX idx_products_seller_id (seller_id),
  INDEX idx_products_price (price),
  INDEX idx_products_stock (stock),
  INDEX idx_products_active_category (is_active, category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS inventory (
  product_id VARCHAR(64) PRIMARY KEY,
  available_stock INT NOT NULL DEFAULT 0,
  reserved_stock INT NOT NULL DEFAULT 0,
  safety_stock INT NOT NULL DEFAULT 50,
  low_stock_threshold INT NOT NULL DEFAULT 100,
  purchase_limit INT NULL,
  last_checked_at TIMESTAMP NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_inventory_product
    FOREIGN KEY (product_id) REFERENCES products(product_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  INDEX idx_inventory_available_stock (available_stock),
  INDEX idx_inventory_updated_at (updated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS user_behaviors (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  user_id VARCHAR(64) NOT NULL,
  behavior_type ENUM('view', 'click', 'purchase', 'favorite', 'cart') NOT NULL,
  item_id VARCHAR(64) NOT NULL,
  amount DECIMAL(12,2) NULL,
  metadata JSON NULL,
  occurred_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_user_behaviors_user_type_time (user_id, behavior_type, occurred_at),
  INDEX idx_user_behaviors_item_time (item_id, occurred_at),
  INDEX idx_user_behaviors_occurred_at (occurred_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS recommendation_requests (
  request_id VARCHAR(64) PRIMARY KEY,
  user_id VARCHAR(64) NOT NULL,
  scene VARCHAR(64) NOT NULL DEFAULT 'homepage',
  num_items INT NOT NULL DEFAULT 10,
  context JSON NULL,
  experiment_group VARCHAR(64) NULL,
  total_latency_ms DECIMAL(12,3) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_recommendation_requests_user_time (user_id, created_at),
  INDEX idx_recommendation_requests_scene_time (scene, created_at),
  INDEX idx_recommendation_requests_experiment_group (experiment_group)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS recommendation_items (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  request_id VARCHAR(64) NOT NULL,
  product_id VARCHAR(64) NOT NULL,
  rank_position INT NOT NULL,
  score DECIMAL(8,4) NULL,
  metadata JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_recommendation_items_request
    FOREIGN KEY (request_id) REFERENCES recommendation_requests(request_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  INDEX idx_recommendation_items_request_rank (request_id, rank_position),
  INDEX idx_recommendation_items_product (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS marketing_copies (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  request_id VARCHAR(64) NOT NULL,
  product_id VARCHAR(64) NOT NULL,
  copy TEXT NOT NULL,
  prompt_template_used VARCHAR(64) NULL,
  metadata JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_marketing_copies_request
    FOREIGN KEY (request_id) REFERENCES recommendation_requests(request_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  INDEX idx_marketing_copies_request (request_id),
  INDEX idx_marketing_copies_product (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS user_profile_cache (
  user_id VARCHAR(64) PRIMARY KEY,
  profile_json JSON NOT NULL,
  context_hash VARCHAR(64) NOT NULL DEFAULT '',
  generated_at TIMESTAMP NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_user_profile_cache_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS homepage_recommendation_cache (
  cache_key VARCHAR(255) PRIMARY KEY,
  user_id VARCHAR(64) NOT NULL,
  scene VARCHAR(64) NOT NULL,
  num_items INT NOT NULL,
  experiment_group VARCHAR(64) NOT NULL,
  product_ids_json JSON NOT NULL,
  marketing_copies_json JSON NOT NULL,
  profile_version VARCHAR(64) NOT NULL DEFAULT '',
  generated_at TIMESTAMP NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_homepage_rec_cache_user_scene (user_id, scene),
  INDEX idx_homepage_rec_cache_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS marketing_copy_cache (
  cache_key VARCHAR(255) PRIMARY KEY,
  product_id VARCHAR(64) NOT NULL,
  template_key VARCHAR(64) NOT NULL,
  copy_text TEXT NOT NULL,
  generated_at TIMESTAMP NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_marketing_copy_cache_product (product_id),
  INDEX idx_marketing_copy_cache_template (template_key),
  INDEX idx_marketing_copy_cache_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS agent_call_logs (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  request_id VARCHAR(64) NULL,
  agent_name VARCHAR(64) NOT NULL,
  success BOOLEAN NOT NULL,
  latency_ms DECIMAL(12,3) NOT NULL DEFAULT 0.000,
  error TEXT NULL,
  confidence DECIMAL(5,4) NULL,
  data JSON NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_agent_call_logs_request (request_id),
  INDEX idx_agent_call_logs_agent_time (agent_name, created_at),
  INDEX idx_agent_call_logs_success (success)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS experiments (
  experiment_id VARCHAR(64) PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  enabled BOOLEAN NOT NULL DEFAULT TRUE,
  start_time TIMESTAMP NULL,
  end_time TIMESTAMP NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_experiments_enabled (enabled)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS experiment_groups (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  experiment_id VARCHAR(64) NOT NULL,
  name VARCHAR(64) NOT NULL,
  weight INT NOT NULL DEFAULT 50,
  config JSON NULL,
  successes INT NOT NULL DEFAULT 1,
  failures INT NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_experiment_groups_experiment
    FOREIGN KEY (experiment_id) REFERENCES experiments(experiment_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  UNIQUE KEY uq_experiment_groups_name (experiment_id, name),
  INDEX idx_experiment_groups_experiment (experiment_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS experiment_metrics (
  id BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  experiment_id VARCHAR(64) NOT NULL,
  group_name VARCHAR(64) NOT NULL,
  metric_name VARCHAR(64) NOT NULL,
  metric_value DECIMAL(18,6) NOT NULL,
  user_id VARCHAR(64) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_experiment_metrics_exp_group_metric (experiment_id, group_name, metric_name),
  INDEX idx_experiment_metrics_user (user_id),
  INDEX idx_experiment_metrics_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
