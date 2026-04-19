-- Enable PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Enable uuid-ossp for UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 这里插入演示数据表的数据（需在通过 ORM 自动创建表结构后生效。
-- 注意：如果是在 docker-entrypoint-initdb.d 中运行，执行此文件时
-- 可能表还没有创建（因为 backend 后于 DB 启动）。如果是这种情况，
-- 表没有被创建，就会报错。如果是这种情况请忽略这部分的错误，因为
-- backend 的 app.main 启动时会自动通过 SQLAlchemy 创建表结构和 seed 数据。
-- 这里的 SQL 也可以用于手动通过 SQL Client 执行初始化数据。

DO $$
BEGIN
  -- Check if users table exists before trying to insert
  IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'users') THEN
    
    -- 1. 初始化账号 (密码为 '123456', 采用 bcrypt hash)
    IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'admin') THEN
      INSERT INTO users (id, username, phone, hashed_password, full_name, role, is_active, is_approved, created_at, updated_at) VALUES
      ('usr-admin-01', 'admin', '13800000000', '$2b$12$8L6Qvm.DCadMU88gm1Mrr1.aTdABUB5ifSeFLEum6c8mgwuZQZMwoa', '超级管理员', 'admin', true, true, NOW(), NOW());
    END IF;

    IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'manager') THEN
      INSERT INTO users (id, username, phone, hashed_password, full_name, role, is_active, is_approved, created_at, updated_at) VALUES
      ('usr-manager-01', 'manager', '13800000001', '$2b$12$8L6Qvm.DCadMU88gm1Mrr1.aTdABUB5ifSeFLEum6c8mgwuZQZMwoa', '物业经理', 'manager', true, true, NOW(), NOW());
    END IF;

    IF NOT EXISTS (SELECT 1 FROM users WHERE username = 'staff') THEN
      INSERT INTO users (id, username, phone, hashed_password, full_name, role, is_active, is_approved, created_at, updated_at) VALUES
      ('usr-staff-01', 'staff', '13800000002', '$2b$12$8L6Qvm.DCadMU88gm1Mrr1.aTdABUB5ifSeFLEum6c8mgwuZQZMwoa', '普通员工', 'staff', true, true, NOW(), NOW());
    END IF;

  END IF;

  -- 初始化示例数据 (检查表是否存在)
  IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'communities') THEN
    IF (SELECT count(*) FROM communities) = 0 THEN
      -- ===== 1. 小区 =====
      INSERT INTO communities (id, name, address, contact_phone, contact_person, total_buildings, total_units, total_area, description, is_active, created_at, updated_at) VALUES
        ('comm-001', '阳光花园', '北京市朝阳区阳光大道100号', '010-12345678', '张经理', 12, 960, 85000.0, '高端住宅小区，配套完善', true, NOW(), NOW()),
        ('comm-002', '翠湖湾', '北京市海淀区翠湖路200号', '010-87654321', '李主管', 8, 640, 52000.0, '花园式社区，绿化率40%', true, NOW(), NOW()),
        ('comm-003', '金地名邸', '上海市浦东新区金地路300号', '021-55558888', '王总监', 15, 1200, 120000.0, '大型综合社区', true, NOW(), NOW());

      -- ===== 2. 收费项目 =====
      INSERT INTO charge_items (id, community_id, name, code, category, description, is_active, created_at, updated_at) VALUES
        ('ci-001', 'comm-001', '物业管理费', 'PROP_FEE_001', 'property_fee', '按建筑面积收取的物业管理服务费', true, NOW(), NOW()),
        ('ci-002', 'comm-001', '公摊水费', 'WATER_SHARE_001', 'utility', '公共区域用水费用分摊', true, NOW(), NOW()),
        ('ci-003', 'comm-001', '公摊电费', 'ELEC_SHARE_001', 'utility', '公共区域用电费用分摊(含电梯、楼道照明等)', true, NOW(), NOW()),
        ('ci-004', 'comm-001', '地下车位月租费', 'PARKING_MONTHLY', 'parking', '地下停车场月租车位费用', true, NOW(), NOW()),
        ('ci-005', 'comm-001', '装修押金', 'RENOVATION_DEP', 'deposit', '装修期间缴纳的押金', true, NOW(), NOW()),
        ('ci-006', 'comm-002', '物业管理费', 'PROP_FEE_002', 'property_fee', '翠湖湾物业管理费', true, NOW(), NOW());

      -- ===== 3. 计费规则 =====
      INSERT INTO charging_rules (id, charge_item_id, billing_method, unit_price, billing_cycle, effective_from, is_active, created_at) VALUES
        ('cr-001', 'ci-001', 'by_area',  2.80,  'monthly',  '2024-01-01', true, NOW()),
        ('cr-002', 'ci-002', 'by_unit',  15.00, 'monthly',  '2024-01-01', true, NOW()),
        ('cr-003', 'ci-003', 'by_area',  0.50,  'monthly',  '2024-01-01', true, NOW()),
        ('cr-004', 'ci-004', 'fixed',    300.00,'monthly',  '2024-01-01', true, NOW()),
        ('cr-005', 'ci-005', 'fixed',    3000.00,'one_time','2024-01-01', true, NOW()),
        ('cr-006', 'ci-006', 'by_area',  3.50,  'monthly',  '2024-01-01', true, NOW());

      -- ===== 4. 滞纳金规则 =====
      INSERT INTO late_fee_rules (id, community_id, name, calculation_method, rate, max_rate, grace_days, exemption_rules, is_active, created_at) VALUES
        ('lf-001', 'comm-001', '标准滞纳金', 'daily', 0.001, 0.10, 15, '{"elderly_discount": 0.5, "low_income_exempt": true}', true, NOW()),
        ('lf-002', 'comm-002', '翠湖湾滞纳金', 'daily', 0.0005, 0.05, 30, null, true, NOW());

      -- ===== 5. 车位 =====
      INSERT INTO parking_spaces (id, community_id, space_number, area, floor, space_type, plate_number, status, monthly_fee, created_at, updated_at) VALUES
        ('ps-001', 'comm-001', 'A-B1-001', 'A区', 'B1', 'fixed',     '京A12345', 'occupied',  300.00, NOW(), NOW()),
        ('ps-002', 'comm-001', 'A-B1-002', 'A区', 'B1', 'fixed',     '京B67890', 'occupied',  300.00, NOW(), NOW()),
        ('ps-003', 'comm-001', 'A-B1-003', 'A区', 'B1', 'monthly',   null,       'available', 350.00, NOW(), NOW()),
        ('ps-004', 'comm-001', 'A-B2-001', 'A区', 'B2', 'temporary', null,       'available', null,   NOW(), NOW()),
        ('ps-005', 'comm-001', 'B-B1-001', 'B区', 'B1', 'shared',    null,       'available', 200.00, NOW(), NOW()),
        ('ps-006', 'comm-002', 'T-G-001',  '地面', 'G',  'fixed',     '京C11111', 'occupied',  250.00, NOW(), NOW());

      -- ===== 6. 门禁点位 =====
      INSERT INTO access_points (id, community_id, name, location_description, device_id, device_type, is_online, last_heartbeat, created_at) VALUES
        ('ap-001', 'comm-001', '1号楼大门',    '阳光花园1号楼正门入口',  'DEV-001', 'face',  true,  NOW(), NOW()),
        ('ap-002', 'comm-001', '小区南门',      '阳光花园南侧行人通道',  'DEV-002', 'card',  true,  NOW(), NOW()),
        ('ap-003', 'comm-001', '地下车库入口',  'A区地下车库车行入口',    'DEV-003', 'mixed', true,  NOW(), NOW()),
        ('ap-004', 'comm-002', '翠湖湾正门',    '翠湖湾小区正门',        'DEV-004', 'qr',    false, null,  NOW());

      -- ===== 7. 租客 =====
      INSERT INTO tenants (id, name, phone, id_card, emergency_contact, emergency_phone, created_at) VALUES
        ('tn-001', '王小明', '13800138001', '110101199001011234', '王父', '13900139001', NOW()),
        ('tn-002', '李小红', '13800138002', null,                 '李母', '13900139002', NOW()),
        ('tn-003', '赵大壮', '13800138003', null,                 null,   null,          NOW());

      RAISE NOTICE 'SQL示例数据插入完成';
    END IF;
  END IF;
END $$;
