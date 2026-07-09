
USE ecommerce;

/* =========================================================================
   1. 用户特征推荐表 (users) - 包含重新分配的全面生活偏好 (user_004 ~ user_023)
   ========================================================================= */
INSERT INTO users (
  user_id, age, gender, city, segments, preferred_categories, price_min, price_max, recent_views, recent_purchases, rfm_score, real_time_tags
) VALUES
  ('user_004', 24, 'male', '深圳', JSON_ARRAY('tech_fan', 'new_user'), JSON_ARRAY('游戏机', '运动', '服饰'), 200.00, 15000.00, JSON_ARRAY('P021', 'P091'), JSON_ARRAY('P041'), JSON_OBJECT('recency', 0.95, 'frequency', 0.80, 'monetary', 0.75), JSON_OBJECT('active_hours', JSON_ARRAY(22, 23, 0), 'style', '极客党')),
  ('user_005', 31, 'female', '广州', JSON_ARRAY('high_value', 'loyal'), JSON_ARRAY('美妆', '服饰', '箱包'), 500.00, 8000.00, JSON_ARRAY('P051', 'P052'), JSON_ARRAY('P101'), JSON_OBJECT('recency', 0.88, 'frequency', 0.92, 'monetary', 0.85), JSON_OBJECT('active_hours', JSON_ARRAY(12, 13, 20), 'style', '品质生活')),
  ('user_006', 45, 'male', '成都', JSON_ARRAY('price_sensitive'), JSON_ARRAY('生鲜', '食品', '百货'), 50.00, 3000.00, JSON_ARRAY('P061', 'P065'), JSON_ARRAY(), JSON_OBJECT('recency', 0.40, 'frequency', 0.30, 'monetary', 0.20), JSON_OBJECT('active_hours', JSON_ARRAY(18, 19), 'style', '实用主义')),
  ('user_007', 27, 'female', '南京', JSON_ARRAY('active'), JSON_ARRAY('运动', '健康', '穿戴'), 100.00, 4000.00, JSON_ARRAY('P031', 'P032'), JSON_ARRAY('P035'), JSON_OBJECT('recency', 0.75, 'frequency', 0.65, 'monetary', 0.50), JSON_OBJECT('active_hours', JSON_ARRAY(9, 10, 17), 'style', '运动达人')),
  ('user_008', 29, 'unknown', '武汉', JSON_ARRAY('student'), JSON_ARRAY('图书', '文具', '食品'), 50.00, 2000.00, JSON_ARRAY('P006', 'P042'), JSON_ARRAY('P081'), JSON_OBJECT('recency', 0.90, 'frequency', 0.55, 'monetary', 0.30), JSON_OBJECT('active_hours', JSON_ARRAY(21, 22, 23), 'style', '高性价比')),
  ('user_009', 38, 'male', '重庆', JSON_ARRAY('high_value', 'car_owner'), JSON_ARRAY('摄影', '户外', '配饰'), 1000.00, 20000.00, JSON_ARRAY('P085', 'P086'), JSON_ARRAY('P087'), JSON_OBJECT('recency', 0.60, 'frequency', 0.40, 'monetary', 0.95), JSON_OBJECT('active_hours', JSON_ARRAY(14, 15, 21), 'style', '发烧友')),
  ('user_010', 21, 'female', '西安', JSON_ARRAY('new_user'), JSON_ARRAY('玩具', '文娱', '食品'), 100.00, 1500.00, JSON_ARRAY('P093', 'P094'), JSON_ARRAY(), JSON_OBJECT('recency', 0.15, 'frequency', 0.10, 'monetary', 0.05), JSON_OBJECT('active_hours', JSON_ARRAY(11, 12, 18), 'style', '尝鲜者')),
  ('user_011', 33, 'male', '苏州', JSON_ARRAY('active', 'office_worker'), JSON_ARRAY('文具', '家居', '外设'), 300.00, 12000.00, JSON_ARRAY('P025', 'P045'), JSON_ARRAY('P046'), JSON_OBJECT('recency', 0.82, 'frequency', 0.70, 'monetary', 0.60), JSON_OBJECT('active_hours', JSON_ARRAY(10, 14, 16), 'style', '效率优先')),
  ('user_012', 26, 'female', '厦门', JSON_ARRAY('pet_owner'), JSON_ARRAY('宠物', '百货', '生鲜'), 100.00, 5000.00, JSON_ARRAY('P071', 'P072'), JSON_ARRAY('P075'), JSON_OBJECT('recency', 0.70, 'frequency', 0.60, 'monetary', 0.45), JSON_OBJECT('active_hours', JSON_ARRAY(20, 21), 'style', '懒人经济')),
  ('user_013', 50, 'male', '长沙', JSON_ARRAY('price_sensitive'), JSON_ARRAY('健康', '家居', '生鲜'), 200.00, 2500.00, JSON_ARRAY('P015', 'P103'), JSON_ARRAY('P104'), JSON_OBJECT('recency', 0.50, 'frequency', 0.20, 'monetary', 0.15), JSON_OBJECT('active_hours', JSON_ARRAY(7, 8, 19), 'style', '长辈关怀')),
  ('user_014', 30, 'female', '郑州', JSON_ARRAY('active'), JSON_ARRAY('厨电', '百货', '母婴'), 150.00, 3500.00, JSON_ARRAY('P066', 'P105'), JSON_ARRAY('P106'), JSON_OBJECT('recency', 0.85, 'frequency', 0.75, 'monetary', 0.40), JSON_OBJECT('active_hours', JSON_ARRAY(13, 21, 22), 'style', '精致居家')),
  ('user_015', 34, 'male', '青岛', JSON_ARRAY('high_value'), JSON_ARRAY('游戏机', '玩具', '外设'), 1000.00, 18000.00, JSON_ARRAY('P091', 'P092'), JSON_ARRAY('P022'), JSON_OBJECT('recency', 0.90, 'frequency', 0.85, 'monetary', 0.90), JSON_OBJECT('active_hours', JSON_ARRAY(23, 0, 1), 'style', '硬核玩家')),
  ('user_016', 23, 'unknown', '哈尔滨', JSON_ARRAY('student', 'price_sensitive'), JSON_ARRAY('文具', '图书', '运动'), 20.00, 800.00, JSON_ARRAY('P048', 'P049'), JSON_ARRAY('P082'), JSON_OBJECT('recency', 0.65, 'frequency', 0.45, 'monetary', 0.10), JSON_OBJECT('active_hours', JSON_ARRAY(16, 17, 20), 'style', '学生党')),
  ('user_017', 28, 'female', '宁波', JSON_ARRAY('loyal'), JSON_ARRAY('穿戴', '箱包', '美妆'), 500.00, 6000.00, JSON_ARRAY('P005', 'P034'), JSON_ARRAY('P031'), JSON_OBJECT('recency', 0.92, 'frequency', 0.88, 'monetary', 0.70), JSON_OBJECT('active_hours', JSON_ARRAY(9, 12, 18), 'style', '果粉')),
  ('user_018', 41, 'male', '天津', JSON_ARRAY('active', 'car_owner'), JSON_ARRAY('户外', '运动', '鞋靴'), 200.00, 4500.00, JSON_ARRAY('P096', 'P097'), JSON_ARRAY('P098'), JSON_OBJECT('recency', 0.78, 'frequency', 0.62, 'monetary', 0.55), JSON_OBJECT('active_hours', JSON_ARRAY(10, 11, 21), 'style', '户外探险')),
  ('user_019', 25, 'female', '沈阳', JSON_ARRAY('new_user'), JSON_ARRAY('美妆', '配饰', '服饰'), 100.00, 1200.00, JSON_ARRAY('P107', 'P108'), JSON_ARRAY(), JSON_OBJECT('recency', 0.20, 'frequency', 0.15, 'monetary', 0.08), JSON_OBJECT('active_hours', JSON_ARRAY(20, 22), 'style', '颜控')),
  ('user_020', 36, 'male', '福州', JSON_ARRAY('high_value'), JSON_ARRAY('摄影', '图书', '电脑'), 2000.00, 25000.00, JSON_ARRAY('P088', 'P026'), JSON_ARRAY('P085'), JSON_OBJECT('recency', 0.88, 'frequency', 0.72, 'monetary', 0.98), JSON_OBJECT('active_hours', JSON_ARRAY(14, 15, 23), 'style', '专业创作')),
  ('user_021', 32, 'female', '大连', JSON_ARRAY('active'), JSON_ARRAY('智能家居', '家居', '百货'), 300.00, 8000.00, JSON_ARRAY('P055', 'P076'), JSON_ARRAY('P053'), JSON_OBJECT('recency', 0.85, 'frequency', 0.68, 'monetary', 0.65), JSON_OBJECT('active_hours', JSON_ARRAY(11, 16, 20), 'style', '全屋智能')),
  ('user_022', 29, 'male', '东莞', JSON_ARRAY('price_sensitive', 'tech_fan'), JSON_ARRAY('厨电', '配件', '百货'), 30.00, 1000.00, JSON_ARRAY('P050', 'P047'), JSON_ARRAY('P043'), JSON_OBJECT('recency', 0.95, 'frequency', 0.85, 'monetary', 0.25), JSON_OBJECT('active_hours', JSON_ARRAY(1, 2, 3), 'style', 'DIY折腾')),
  ('user_023', 48, 'female', '济南', JSON_ARRAY('loyal'), JSON_ARRAY('生鲜', '食品', '百货', '家居'), 150.00, 3000.00, JSON_ARRAY('P068', 'P109'), JSON_ARRAY('P062'), JSON_OBJECT('recency', 0.72, 'frequency', 0.60, 'monetary', 0.40), JSON_OBJECT('active_hours', JSON_ARRAY(8, 9, 14), 'style', '家庭主购'))
ON DUPLICATE KEY UPDATE
  age = VALUES(age),
  gender = VALUES(gender),
  city = VALUES(city),
  segments = VALUES(segments),
  preferred_categories = VALUES(preferred_categories),
  price_min = VALUES(price_min),
  price_max = VALUES(price_max),
  recent_views = VALUES(recent_views),
  recent_purchases = VALUES(recent_purchases),
  rfm_score = VALUES(rfm_score),
  real_time_tags = VALUES(real_time_tags);

/* =========================================================================
   2. 用户账户登录表 (user_accounts) - 对应 user_004 ~ user_023
   ========================================================================= */
INSERT INTO user_accounts (user_id, username, password_hash, display_name, avatar_url, is_active) VALUES
  ('user_004', 'david99', 'pbkdf2_sha256$260000$dummyhash004', 'David Zhang', '', TRUE),
  ('user_005', 'emma_g', 'pbkdf2_sha256$260000$dummyhash005', 'Emma G.', '', TRUE),
  ('user_006', 'frank_c', 'pbkdf2_sha256$260000$dummyhash006', '老陈', '', TRUE),
  ('user_007', 'grace_lin', 'pbkdf2_sha256$260000$dummyhash007', 'Grace Lin', '', TRUE),
  ('user_008', 'henry_wu', 'pbkdf2_sha256$260000$dummyhash008', 'Henry Wu', '', TRUE),
  ('user_009', 'ian_moto', 'pbkdf2_sha256$260000$dummyhash009', 'Ian Moto', '', TRUE),
  ('user_010', 'judy21', 'pbkdf2_sha256$260000$dummyhash010', 'Judy', '', TRUE),
  ('user_011', 'kevin_s', 'pbkdf2_sha256$260000$dummyhash011', 'Kevin Su', '', TRUE),
  ('user_012', 'lucy_pet', 'pbkdf2_sha256$260000$dummyhash012', 'Lucy & Cat', '', TRUE),
  ('user_013', 'mike_old', 'pbkdf2_sha256$260000$dummyhash013', 'Mike O.', '', TRUE),
  ('user_014', 'nancy_home', 'pbkdf2_sha256$260000$dummyhash014', 'Nancy', '', TRUE),
  ('user_015', 'oscar_pro', 'pbkdf2_sha256$260000$dummyhash015', 'Oscar Pro', '', TRUE),
  ('user_016', 'peter_stu', 'pbkdf2_sha256$260000$dummyhash016', 'Peter P.', '', TRUE),
  ('user_017', 'queen_a', 'pbkdf2_sha256$260000$dummyhash017', 'Queen A', '', TRUE),
  ('user_018', 'ray_out', 'pbkdf2_sha256$260000$dummyhash018', 'Ray Outdoor', '', TRUE),
  ('user_019', 'sara_b', 'pbkdf2_sha256$260000$dummyhash019', 'Sara B.', '', TRUE),
  ('user_020', 'tom_cam', 'pbkdf2_sha256$260000$dummyhash020', 'Tom C.', '', TRUE),
  ('user_021', 'una_smart', 'pbkdf2_sha256$260000$dummyhash021', 'Una Smart', '', TRUE),
  ('user_022', 'vic_diy', 'pbkdf2_sha256$260000$dummyhash022', 'Vic DIY', '', TRUE),
  ('user_023', 'wendy_m', 'pbkdf2_sha256$260000$dummyhash023', 'Wendy M.', '', TRUE)
ON DUPLICATE KEY UPDATE
  user_id = VALUES(user_id), password_hash = VALUES(password_hash), display_name = VALUES(display_name), avatar_url = VALUES(avatar_url), is_active = VALUES(is_active);


/* =========================================================================
   3. 商品主表 (products) - 新增 100个真实感较强的商品 (P011 ~ P110)
   按品类划分：手机/平板/电脑、穿戴/影音、外设/配件、家电/厨电、智能/健康/摄影等
   ========================================================================= */
INSERT INTO products (
  product_id, name, category, price, description, brand, seller_id, stock, tags, score, image_url, is_active
) VALUES
  -- 手机通讯 & 平板 (P011-P020)
  ('P011', '小米 14 Ultra', '手机', 6499.00, '徕卡光学全焦段四摄，旗舰性能', '小米', 'S04', 150, JSON_ARRAY('旗舰', '影像', '新品'), 0.9700, '', TRUE),
  ('P012', 'vivo X100 Pro', '手机', 4999.00, '蔡司APO超级长焦，天玑9300', 'vivo', 'S08', 200, JSON_ARRAY('影像', '长焦'), 0.9500, '', TRUE),
  ('P013', 'OPPO Find X7 Ultra', '手机', 5999.00, '双潜望四主摄，哈苏影像', 'OPPO', 'S09', 120, JSON_ARRAY('旗舰', '哈苏'), 0.9600, '', TRUE),
  ('P014', '荣耀 Magic6 Pro', '手机', 5699.00, '单反级鹰眼相机，巨犀玻璃', '荣耀', 'S10', 180, JSON_ARRAY('耐摔', '护眼'), 0.9400, '', TRUE),
  ('P015', 'Redmi Note 13 Pro', '手机', 1499.00, '2亿像素，高性价比千元机', '小米', 'S04', 500, JSON_ARRAY('性价比', '长续航'), 0.8800, '', TRUE),
  ('P016', '一加 12', '手机', 4299.00, '哈苏全焦段，旗舰性能全能王', '一加', 'S09', 150, JSON_ARRAY('游戏', '快充'), 0.9300, '', TRUE),
  ('P017', '三星 Galaxy S24 Ultra', '手机', 9699.00, 'AI智能体验，钛金属机身', 'Samsung', 'S11', 80, JSON_ARRAY('机皇', 'AI'), 0.9700, '', TRUE),
  ('P018', '华为 MatePad Pro 13.2', '平板', 5199.00, '柔性OLED大屏，星闪手写笔', '华为', 'S02', 100, JSON_ARRAY('办公', '大屏'), 0.9500, '', TRUE),
  ('P019', '联想 拯救者 Y700', '平板', 2399.00, '8.8英寸电竞平板，骁龙8+', '联想', 'S13', 200, JSON_ARRAY('游戏', '便携'), 0.9100, '', TRUE),
  ('P020', 'iPad Pro M4', '平板', 8999.00, '双层OLED屏，极速M4芯片', 'Apple', 'S01', 90, JSON_ARRAY('生产力', '轻薄'), 0.9800, '', TRUE),

  -- 电脑及显示器 (P021-P030)
  ('P021', 'MacBook Pro 14 M3', '电脑', 12999.00, 'M3 Pro芯片，超长续航生产力', 'Apple', 'S01', 60, JSON_ARRAY('生产力', '开发'), 0.9900, '', TRUE),
  ('P022', '联想 拯救者 Y9000P', '电脑', 9999.00, 'i9-14900HX RTX4060 电竞本', '联想', 'S13', 80, JSON_ARRAY('游戏', '电竞'), 0.9600, '', TRUE),
  ('P023', '华硕 ROG 魔霸新锐', '电脑', 8999.00, '13代酷睿 i7 RTX4060 游戏本', '华硕', 'S14', 70, JSON_ARRAY('游戏', 'ROG'), 0.9500, '', TRUE),
  ('P024', '华为 MateBook X Pro', '电脑', 10999.00, '超轻薄旗舰微边框，AI大模型', '华为', 'S02', 50, JSON_ARRAY('轻薄', '商务'), 0.9400, '', TRUE),
  ('P025', 'ThinkPad X1 Carbon', '电脑', 11999.00, '航空级碳纤维，高端商务旗舰', 'ThinkPad', 'S13', 40, JSON_ARRAY('商务', '轻薄'), 0.9300, '', TRUE),
  ('P026', 'Mac Studio M2 Max', '电脑', 16499.00, '专业工作室级台式主机', 'Apple', 'S01', 30, JSON_ARRAY('工作站', '剪辑'), 0.9700, '', TRUE),
  ('P027', 'LG 27UP850N', '显示器', 2199.00, '27英寸 4K Type-C 设计师显示器', 'LG', 'S15', 120, JSON_ARRAY('4K', '设计'), 0.9000, '', TRUE),
  ('P028', 'AOC 27G2', '显示器', 999.00, '27英寸 144Hz IPS 游戏小金刚', 'AOC', 'S16', 300, JSON_ARRAY('高刷', '电竞'), 0.8500, '', TRUE),
  ('P029', 'ROG 绝杀27', '显示器', 3999.00, '2K 240Hz OLED 纯血电竞屏', '华硕', 'S14', 45, JSON_ARRAY('OLED', '极客'), 0.9400, '', TRUE),
  ('P030', '明基 ScreenBar Halo', '外设', 1099.00, '非对称光型，护眼屏幕挂灯', '明基', 'S17', 200, JSON_ARRAY('护眼', '配件'), 0.9200, '', TRUE),

  -- 影音与智能穿戴 (P031-P040)
  ('P031', 'Apple Watch Series 9', '穿戴', 2999.00, 'S9芯片，全天候视网膜屏', 'Apple', 'S01', 150, JSON_ARRAY('智能', '健康'), 0.9500, '', TRUE),
  ('P032', '华为 Watch GT 4', '穿戴', 1488.00, '两周长续航，科学运动减脂', '华为', 'S02', 250, JSON_ARRAY('续航', '运动'), 0.9400, '', TRUE),
  ('P033', '佳明 Fenix 7 Pro', '穿戴', 6480.00, '专业户外太阳能GPS智能腕表', 'Garmin', 'S18', 40, JSON_ARRAY('户外', '专业'), 0.9300, '', TRUE),
  ('P034', '小米手环 8 Pro', '穿戴', 399.00, '大屏智能手环，独立GNSS定位', '小米', 'S04', 600, JSON_ARRAY('平价', '便携'), 0.8800, '', TRUE),
  ('P035', 'Bose QuietComfort Ultra', '影音', 2999.00, '沉浸空间音频，顶级消噪耳机', 'Bose', 'S19', 80, JSON_ARRAY('降噪', '头戴'), 0.9600, '', TRUE),
  ('P036', '森海塞尔 MTW4', '影音', 2199.00, '真无线降噪蓝牙耳机，发烧音质', 'Sennheiser', 'S20', 100, JSON_ARRAY('HiFi', '真无线'), 0.9500, '', TRUE),
  ('P037', '索尼 WF-1000XM5', '影音', 1899.00, '降噪豆5代，轻量化高解析', 'Sony', 'S03', 150, JSON_ARRAY('降噪', '便携'), 0.9400, '', TRUE),
  ('P038', '哈曼卡顿 琉璃4代', '影音', 2199.00, '360度环绕音效，桌面蓝牙音箱', 'Harman Kardon', 'S21', 90, JSON_ARRAY('音箱', '高颜值'), 0.9200, '', TRUE),
  ('P039', '马歇尔 Emberton II', '影音', 1399.00, '复古便携防水蓝牙音箱，长续航', 'Marshall', 'S22', 120, JSON_ARRAY('复古', '便携'), 0.9100, '', TRUE),
  ('P040', '小度智能屏 X8', '影音', 599.00, '8英寸家庭娱乐与控制中枢', '百度', 'S23', 300, JSON_ARRAY('智能', '家用'), 0.8500, '', TRUE),

  -- 电脑外设与数码配件 (P041-P050)
  ('P041', '罗技 MX Master 3S', '外设', 799.00, '轻音按键，高效办公无线鼠标', 'Logitech', 'S24', 250, JSON_ARRAY('办公', '人体工学'), 0.9600, '', TRUE),
  ('P042', '罗技 G502 X', '外设', 499.00, '经典升级，轻量化游戏鼠标', 'Logitech', 'S24', 300, JSON_ARRAY('游戏', '电竞'), 0.9300, '', TRUE),
  ('P043', '雷蛇 毒蝰 V3 Pro', '外设', 1099.00, '超轻量化双模无线电竞鼠标', 'Razer', 'S25', 100, JSON_ARRAY('电竞', '轻量'), 0.9400, '', TRUE),
  ('P044', 'Keychron Q1 Pro', '外设', 1298.00, '全铝客制化无线机械键盘', 'Keychron', 'S26', 80, JSON_ARRAY('客制化', '机械键盘'), 0.9200, '', TRUE),
  ('P045', '阿米洛 樱花 机械键盘', '外设', 899.00, '静电容V2轴，高颜值办公游戏键盘', 'Varmilo', 'S27', 60, JSON_ARRAY('高颜值', '静电容'), 0.9000, '', TRUE),
  ('P046', '绿联 100W 氮化镓充电器', '配件', 199.00, '3C1A四口快充，折叠插脚', 'UGREEN', 'S28', 800, JSON_ARRAY('快充', '便携'), 0.8900, '', TRUE),
  ('P047', '倍思 65W 移动电源 20000mAh', '配件', 259.00, '可充笔记本的大容量充电宝', 'Baseus', 'S29', 500, JSON_ARRAY('大容量', '出差'), 0.8800, '', TRUE),
  ('P048', '闪迪 2TB 移动固态硬盘 E61', '外设', 1099.00, 'NVMe高速传输，三防设计', 'SanDisk', 'S30', 200, JSON_ARRAY('存储', '高速'), 0.9300, '', TRUE),
  ('P049', '西部数据 4TB 移动硬盘', '外设', 799.00, '大容量加密机械移动硬盘', 'WD', 'S31', 300, JSON_ARRAY('大容量', '办公'), 0.8700, '', TRUE),
  ('P050', '贝尔金 MagSafe 三合一无线充', '配件', 1099.00, '苹果官方认证桌面充电支架', 'Belkin', 'S32', 150, JSON_ARRAY('MagSafe', '桌面美学'), 0.9400, '', TRUE),

  -- 生活家电 (P051-P060)
  ('P051', '戴森 V12 Detect Slim', '家电', 4499.00, '激光探测轻量无绳吸尘器', 'Dyson', 'S33', 100, JSON_ARRAY('清洁', '除螨'), 0.9700, '', TRUE),
  ('P052', '追觅 X40 Pro', '家电', 5999.00, '仿生机械臂，扫拖洗烘一体机器人', 'Dreame', 'S34', 80, JSON_ARRAY('扫地机', '智能'), 0.9500, '', TRUE),
  ('P053', '石头 G20S', '家电', 5399.00, '全自动上下水，旗舰扫拖机器人', 'Roborock', 'S35', 90, JSON_ARRAY('智能清洁', '旗舰'), 0.9600, '', TRUE),
  ('P054', '飞利浦 智能空气净化器', '家电', 2499.00, '除甲醛去异味，母婴适用', 'Philips', 'S36', 150, JSON_ARRAY('健康', '净化'), 0.9100, '', TRUE),
  ('P055', '格力 1.5匹 云锦Ⅱ', '家电', 2999.00, '新一级能效，变频冷暖壁挂式空调', 'Gree', 'S37', 200, JSON_ARRAY('节能', '空调'), 0.9200, '', TRUE),
  ('P056', '美的 16升 燃气热水器', '家电', 1599.00, '零冷水，水伺服恒温', 'Midea', 'S38', 180, JSON_ARRAY('恒温', '沐浴'), 0.8900, '', TRUE),
  ('P057', '海尔 500升 十字对开门冰箱', '家电', 3499.00, '一级能效，全空间保鲜除菌', 'Haier', 'S39', 120, JSON_ARRAY('保鲜', '大容量'), 0.9300, '', TRUE),
  ('P058', '小天鹅 10公斤 滚筒洗衣机', '家电', 2299.00, '水魔方冷水洗，银离子除菌', 'LittleSwan', 'S40', 160, JSON_ARRAY('洗护', '除菌'), 0.9000, '', TRUE),
  ('P059', '松下 智能马桶盖', '家电', 1299.00, '即热式恒温，暖风烘干', 'Panasonic', 'S41', 250, JSON_ARRAY('卫浴', '舒适'), 0.9400, '', TRUE),
  ('P060', '极米 RS 10 Pro', '家电', 8999.00, '护眼三色激光，4K智能投影仪', 'XGIMI', 'S42', 60, JSON_ARRAY('家庭影院', '4K'), 0.9500, '', TRUE),

  -- 厨房电器 (P061-P070)
  ('P061', '美的 4升 电饭煲', '厨电', 299.00, '微压IH加热，柴火饭口感', 'Midea', 'S38', 400, JSON_ARRAY('实用', '高性价比'), 0.8800, '', TRUE),
  ('P062', '苏泊尔 破壁机', '厨电', 399.00, '静音舱降噪，冷热双打免滤', 'Supor', 'S43', 350, JSON_ARRAY('养生', '静音'), 0.8900, '', TRUE),
  ('P063', '九阳 空气炸锅 5.5L', '厨电', 259.00, '不用翻面，可视窗设计', 'Joyoung', 'S44', 500, JSON_ARRAY('低脂', '便携'), 0.8700, '', TRUE),
  ('P064', '松下 微波炉 20L', '厨电', 499.00, '平板加热，多功能解冻', 'Panasonic', 'S41', 300, JSON_ARRAY('速热', '易清洁'), 0.9000, '', TRUE),
  ('P065', '雀巢 Nespresso 胶囊咖啡机', '厨电', 999.00, '意式浓缩，一键萃取', 'Nespresso', 'S45', 200, JSON_ARRAY('咖啡', '高颜值'), 0.9300, '', TRUE),
  ('P066', '德龙 半自动咖啡机', '厨电', 3999.00, '拉花泵压，意式家用旗舰', 'DeLonghi', 'S46', 80, JSON_ARRAY('咖啡', '专业'), 0.9600, '', TRUE),
  ('P067', '方太 抽油烟机灶具套装', '厨电', 4599.00, '挥手智控，大吸力静音', 'Fotile', 'S47', 100, JSON_ARRAY('大吸力', '易洗'), 0.9400, '', TRUE),
  ('P068', '老板 嵌入式洗碗机 15套', '厨电', 5299.00, '光氧洗消一体，热风烘干', 'Robam', 'S48', 90, JSON_ARRAY('解放双手', '洗消一体'), 0.9500, '', TRUE),
  ('P069', '美的 净水器 白泽1000G', '厨电', 1599.00, '大通量厨下反渗透，零陈水', 'Midea', 'S38', 150, JSON_ARRAY('直饮', '健康'), 0.9100, '', TRUE),
  ('P070', '摩飞 多功能锅', '厨电', 899.00, '煎烤蒸煮一体，网红料理锅', 'Morphy Richards', 'S49', 200, JSON_ARRAY('聚餐', '高颜值'), 0.9200, '', TRUE),

  -- 智能家居与安防 (P071-P080)
  ('P071', '小米 智能门锁 2', '智能家居', 1299.00, '全自动指纹锁，C级锁芯', '小米', 'S04', 300, JSON_ARRAY('安防', '智能'), 0.9400, '', TRUE),
  ('P072', 'Aqara 智能窗帘电机', '智能家居', 599.00, '静音轨道，支持HomeKit', 'Aqara', 'S50', 250, JSON_ARRAY('联动', '舒适'), 0.9100, '', TRUE),
  ('P073', '萤石 智能摄像机 C8W', '智能家居', 349.00, '室外全彩夜视，云台监控', 'EZVIZ', 'S51', 400, JSON_ARRAY('监控', '夜视'), 0.9000, '', TRUE),
  ('P074', '小米 智能温湿度计 3', '智能家居', 49.00, '电子墨水屏，蓝牙Mesh', '小米', 'S04', 1000, JSON_ARRAY('平价', '传感'), 0.8500, '', TRUE),
  ('P075', '天猫精灵 X5', '智能家居', 299.00, '带电池版智能音箱，全屋控制', '天猫', 'S52', 500, JSON_ARRAY('语音中枢', '便携'), 0.8800, '', TRUE),
  ('P076', '公牛 智能插座', '智能家居', 69.00, '手机APP远程控制，电量统计', '公牛', 'S53', 800, JSON_ARRAY('安全', '远程'), 0.8700, '', TRUE),
  ('P077', '绿米 墙壁开关 D1', '智能家居', 129.00, '零火线双键，智能灯控', 'Aqara', 'S50', 600, JSON_ARRAY('改造', '灯控'), 0.8900, '', TRUE),
  ('P078', '小燕 智能网关', '智能家居', 299.00, '多协议边缘网关，极速响应', 'Terncy', 'S54', 150, JSON_ARRAY('中枢', '稳定'), 0.9200, '', TRUE),
  ('P079', '飞利浦 秀 智能彩灯', '智能家居', 399.00, '1600万色调光，电竞律动', 'Philips', 'S36', 200, JSON_ARRAY('氛围', 'RGB'), 0.9300, '', TRUE),
  ('P080', '华为 智能门铃 Pro', '智能家居', 599.00, '超广角猫眼，AI人脸识别变声', '华为', 'S02', 250, JSON_ARRAY('安防', '超广角'), 0.9100, '', TRUE),

  -- 摄影摄像与飞行器 (P081-P090)
  ('P081', '大疆 Mini 4 Pro', '摄影', 4788.00, '249g便携无人机，全向避障', 'DJI', 'S55', 120, JSON_ARRAY('航拍', '便携'), 0.9800, '', TRUE),
  ('P082', '大疆 Osmo Pocket 3', '摄影', 3499.00, '1英寸底口袋云台相机，Vlog神器', 'DJI', 'S55', 200, JSON_ARRAY('Vlog', '防抖'), 0.9700, '', TRUE),
  ('P083', '索尼 A7M4', '摄影', 16599.00, '全画幅微单，双影像画质旗舰', 'Sony', 'S03', 50, JSON_ARRAY('微单', '全画幅'), 0.9900, '', TRUE),
  ('P084', '佳能 EOS R6 Mark II', '摄影', 16499.00, '全画幅专微，极速连拍与防抖', 'Canon', 'S56', 45, JSON_ARRAY('全能', '连拍'), 0.9800, '', TRUE),
  ('P085', '尼康 Z f', '摄影', 13799.00, '复古全画幅微单，颜值与实力并存', 'Nikon', 'S57', 60, JSON_ARRAY('复古', '情怀'), 0.9600, '', TRUE),
  ('P086', '富士 X100VI', '摄影', 11399.00, 'APS-C便携人文街拍神机', 'Fujifilm', 'S58', 20, JSON_ARRAY('街拍', '理财产品'), 0.9700, '', TRUE),
  ('P087', 'GoPro HERO 12 Black', '摄影', 3199.00, '5.3K运动相机，超强防抖', 'GoPro', 'S59', 150, JSON_ARRAY('运动', '防水'), 0.9300, '', TRUE),
  ('P088', 'Insta360 X4', '摄影', 3499.00, '8K全景运动相机，隐形自拍杆', 'Insta360', 'S60', 100, JSON_ARRAY('全景', '运动'), 0.9400, '', TRUE),
  ('P089', '智云 稳定器 Weebill 3S', '摄影', 1899.00, '微单提壶稳定器，内置补光灯', 'Zhiyun', 'S61', 80, JSON_ARRAY('防抖', '视频制作'), 0.9000, '', TRUE),
  ('P090', '闪光灯 神牛 V860III', '摄影', 1099.00, '锂电TTL机顶闪光灯，带造型灯', 'Godox', 'S62', 120, JSON_ARRAY('打光', '人像'), 0.9100, '', TRUE),

  -- 游戏娱乐与户外 (P091-P100)
  ('P091', 'PlayStation 5 (光驱版)', '游戏机', 3599.00, '次世代主机，极致触觉反馈手柄', 'Sony', 'S03', 150, JSON_ARRAY('3A大作', '主机'), 0.9700, '', TRUE),
  ('P092', 'Xbox Series X', '游戏机', 3899.00, '最强性能主机，XGP游戏库', 'Microsoft', 'S63', 80, JSON_ARRAY('性能', '车枪球'), 0.9500, '', TRUE),
  ('P093', 'Steam Deck OLED', '游戏机', 4599.00, 'PC掌机，顶级OLED屏与长续航', 'Valve', 'S64', 60, JSON_ARRAY('掌机', 'PC游戏'), 0.9600, '', TRUE),
  ('P094', 'PICO 4 Ultra', '游戏机', 4299.00, 'VR一体机，彩色透视MR体验', 'PICO', 'S65', 100, JSON_ARRAY('VR', '虚拟现实'), 0.9200, '', TRUE),
  ('P095', 'Nintendo Switch Pro 手柄', '外设', 459.00, '任天堂官方无线手柄，极致手感', 'Nintendo', 'S12', 300, JSON_ARRAY('手感', '原装'), 0.9400, '', TRUE),
  ('P096', '牧高笛 户外自动帐篷', '户外', 599.00, '三秒速开，黑胶防晒防暴雨', 'MobiGarden', 'S66', 200, JSON_ARRAY('露营', '防晒'), 0.9100, '', TRUE),
  ('P097', '挪客 户外折叠蛋卷桌', '户外', 299.00, '铝合金轻量化，露营便携餐桌', 'Naturehike', 'S67', 250, JSON_ARRAY('露营', '便携'), 0.8900, '', TRUE),
  ('P098', '原始人 户外烧烤炉', '户外', 159.00, '加厚碳烤架，多人聚餐无烟', 'YuanShiRen', 'S68', 400, JSON_ARRAY('烧烤', '聚会'), 0.8600, '', TRUE),
  ('P099', '迪卡侬 山地自行车', '户外', 1299.00, '铝合金避震变速，成人越野', 'Decathlon', 'S69', 120, JSON_ARRAY('骑行', '运动'), 0.9300, '', TRUE),
  ('P100', '探路者 冲锋衣', '户外', 499.00, '三合一可拆卸，防风防水透气', 'Toread', 'S70', 300, JSON_ARRAY('防风', '徒步'), 0.9000, '', TRUE),

  -- 健康个护与美妆 (P101-P110)
  ('P101', '飞利浦 钻石亮白电动牙刷', '个护', 1099.00, '声波震动，智能五模护龈', 'Philips', 'S36', 200, JSON_ARRAY('洁齿', '美白'), 0.9400, '', TRUE),
  ('P102', '欧乐B iO9 磁悬浮电动牙刷', '个护', 1799.00, '微震科技，3D追踪AI识别', 'Oral-B', 'S71', 120, JSON_ARRAY('高端个护', '智能'), 0.9500, '', TRUE),
  ('P103', '博朗 9系 Pro 剃须刀', '个护', 2499.00, '往复式五刀头，声波贴面顺滑', 'Braun', 'S72', 80, JSON_ARRAY('送礼', '德国制造'), 0.9600, '', TRUE),
  ('P104', '松下 纳诺怡 护发吹风机', '个护', 899.00, '水离子护发，大风量速干', 'Panasonic', 'S41', 250, JSON_ARRAY('护发', '速干'), 0.9300, '', TRUE),
  ('P105', '戴森 HD15 吹风机', '个护', 3199.00, '防飞翘顺发，温控不伤发', 'Dyson', 'S33', 150, JSON_ARRAY('高颜值', '送礼'), 0.9700, '', TRUE),
  ('P106', 'SK-II 神仙水 230ml', '美妆', 1590.00, '精华液，提亮紧致修护', 'SK-II', 'S73', 300, JSON_ARRAY('护肤', '经典'), 0.9800, '', TRUE),
  ('P107', '雅诗兰黛 小棕瓶眼霜', '美妆', 540.00, '淡化细纹黑眼圈，抗老修护', 'Estee Lauder', 'S74', 400, JSON_ARRAY('眼部护理', '抗老'), 0.9600, '', TRUE),
  ('P108', '海蓝之谜 面霜 30ml', '美妆', 1700.00, '奇迹肉汤修护，敏感肌救星', 'La Mer', 'S75', 100, JSON_ARRAY('奢华', '修护'), 0.9700, '', TRUE),
  ('P109', '欧姆龙 电子血压计', '健康', 359.00, '上臂式全自动，语音播报测压', 'Omron', 'S76', 500, JSON_ARRAY('医疗', '长辈关怀'), 0.9500, '', TRUE),
  ('P110', '鱼跃 制氧机 3升', '健康', 1299.00, '医用级制氧，轻音运行', 'Yuwell', 'S77', 80, JSON_ARRAY('医疗', '家用'), 0.9300, '', TRUE)
ON DUPLICATE KEY UPDATE
  name = VALUES(name), category = VALUES(category), price = VALUES(price), description = VALUES(description), brand = VALUES(brand), seller_id = VALUES(seller_id), stock = VALUES(stock), tags = VALUES(tags), score = VALUES(score), image_url = VALUES(image_url), is_active = VALUES(is_active);


/* =========================================================================
   4. 库存精准控制表 (inventory) - 对应 P011 ~ P110 的详细库存水位线
   ========================================================================= */
INSERT INTO inventory (product_id, available_stock, reserved_stock, safety_stock, low_stock_threshold, purchase_limit, last_checked_at) VALUES
  ('P011', 150, 10, 30, 50, 1, NOW()), ('P012', 200, 5, 30, 50, 2, NOW()),
  ('P013', 120, 15, 30, 50, 1, NOW()), ('P014', 180, 8, 30, 50, 2, NOW()),
  ('P015', 500, 45, 50, 100, NULL, NOW()), ('P016', 150, 12, 30, 50, 2, NOW()),
  ('P017', 80, 5, 20, 30, 1, NOW()), ('P018', 100, 6, 20, 40, 2, NOW()),
  ('P019', 200, 20, 40, 60, 2, NOW()), ('P020', 90, 8, 20, 30, 1, NOW()),
  ('P021', 60, 4, 15, 25, 1, NOW()), ('P022', 80, 10, 20, 30, 1, NOW()),
  ('P023', 70, 7, 20, 30, 1, NOW()), ('P024', 50, 5, 15, 25, 1, NOW()),
  ('P025', 40, 2, 10, 20, 1, NOW()), ('P026', 30, 1, 10, 15, 1, NOW()),
  ('P027', 120, 12, 30, 50, 2, NOW()), ('P028', 300, 25, 50, 80, NULL, NOW()),
  ('P029', 45, 3, 10, 20, 1, NOW()), ('P030', 200, 15, 40, 60, 2, NOW()),
  ('P031', 150, 10, 30, 50, 2, NOW()), ('P032', 250, 15, 50, 80, 2, NOW()),
  ('P033', 40, 2, 10, 20, 1, NOW()), ('P034', 600, 40, 100, 150, NULL, NOW()),
  ('P035', 80, 6, 20, 30, 2, NOW()), ('P036', 100, 8, 20, 30, 2, NOW()),
  ('P037', 150, 12, 30, 50, 2, NOW()), ('P038', 90, 5, 20, 30, 2, NOW()),
  ('P039', 120, 10, 30, 40, 2, NOW()), ('P040', 300, 20, 50, 80, NULL, NOW()),
  ('P041', 250, 18, 50, 80, NULL, NOW()), ('P042', 300, 22, 50, 80, NULL, NOW()),
  ('P043', 100, 5, 20, 30, 2, NOW()), ('P044', 80, 4, 20, 30, 1, NOW()),
  ('P045', 60, 3, 15, 25, 1, NOW()), ('P046', 800, 50, 100, 200, NULL, NOW()),
  ('P047', 500, 30, 80, 120, NULL, NOW()), ('P048', 200, 15, 40, 60, 2, NOW()),
  ('P049', 300, 20, 50, 80, 2, NOW()), ('P050', 150, 10, 30, 50, 2, NOW()),
  ('P051', 100, 8, 20, 30, 1, NOW()), ('P052', 80, 5, 20, 30, 1, NOW()),
  ('P053', 90, 7, 20, 30, 1, NOW()), ('P054', 150, 12, 30, 50, 2, NOW()),
  ('P055', 200, 15, 40, 60, 1, NOW()), ('P056', 180, 10, 30, 50, 1, NOW()),
  ('P057', 120, 8, 20, 30, 1, NOW()), ('P058', 160, 12, 30, 50, 1, NOW()),
  ('P059', 250, 20, 50, 80, 1, NOW()), ('P060', 60, 4, 15, 25, 1, NOW()),
  ('P061', 400, 25, 60, 100, NULL, NOW()), ('P062', 350, 20, 50, 80, NULL, NOW()),
  ('P063', 500, 35, 80, 120, NULL, NOW()), ('P064', 300, 15, 50, 80, NULL, NOW()),
  ('P065', 200, 12, 40, 60, 2, NOW()), ('P066', 80, 5, 15, 25, 1, NOW()),
  ('P067', 100, 8, 20, 30, 1, NOW()), ('P068', 90, 6, 20, 30, 1, NOW()),
  ('P069', 150, 10, 30, 50, 2, NOW()), ('P070', 200, 18, 40, 60, 2, NOW()),
  ('P071', 300, 20, 50, 80, 2, NOW()), ('P072', 250, 15, 40, 60, NULL, NOW()),
  ('P073', 400, 30, 60, 100, NULL, NOW()), ('P074', 1000, 80, 150, 300, NULL, NOW()),
  ('P075', 500, 40, 80, 120, NULL, NOW()), ('P076', 800, 60, 100, 200, NULL, NOW()),
  ('P077', 600, 45, 80, 150, NULL, NOW()), ('P078', 150, 10, 30, 50, 2, NOW()),
  ('P079', 200, 15, 40, 60, NULL, NOW()), ('P080', 250, 20, 50, 80, 2, NOW()),
  ('P081', 120, 10, 25, 40, 1, NOW()), ('P082', 200, 18, 40, 60, 1, NOW()),
  ('P083', 50, 4, 10, 20, 1, NOW()), ('P084', 45, 3, 10, 20, 1, NOW()),
  ('P085', 60, 5, 15, 25, 1, NOW()), ('P086', 20, 2, 5, 10, 1, NOW()),
  ('P087', 150, 12, 30, 50, 2, NOW()), ('P088', 100, 8, 20, 30, 2, NOW()),
  ('P089', 80, 6, 15, 25, 2, NOW()), ('P090', 120, 10, 25, 40, 2, NOW()),
  ('P091', 150, 15, 30, 50, 1, NOW()), ('P092', 80, 5, 20, 30, 1, NOW()),
  ('P093', 60, 4, 15, 25, 1, NOW()), ('P094', 100, 8, 20, 30, 1, NOW()),
  ('P095', 300, 20, 50, 80, 2, NOW()), ('P096', 200, 12, 40, 60, NULL, NOW()),
  ('P097', 250, 15, 50, 80, NULL, NOW()), ('P098', 400, 25, 60, 100, NULL, NOW()),
  ('P099', 120, 8, 20, 30, 1, NOW()), ('P100', 300, 18, 50, 80, NULL, NOW()),
  ('P101', 200, 15, 40, 60, 2, NOW()), ('P102', 120, 8, 20, 30, 1, NOW()),
  ('P103', 80, 6, 15, 25, 1, NOW()), ('P104', 250, 20, 50, 80, 2, NOW()),
  ('P105', 150, 12, 30, 50, 1, NOW()), ('P106', 300, 25, 50, 80, 2, NOW()),
  ('P107', 400, 30, 60, 100, 2, NOW()), ('P108', 100, 8, 20, 30, 1, NOW()),
  ('P109', 500, 35, 80, 120, NULL, NOW()), ('P110', 80, 5, 15, 25, 1, NOW())
ON DUPLICATE KEY UPDATE
  available_stock = VALUES(available_stock), reserved_stock = VALUES(reserved_stock), safety_stock = VALUES(safety_stock), low_stock_threshold = VALUES(low_stock_threshold), purchase_limit = VALUES(purchase_limit), last_checked_at = VALUES(last_checked_at);