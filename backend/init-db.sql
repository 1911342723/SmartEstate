-- ===== 1. 小区 =====
INSERT INTO communities (id, name, address, contact_phone, contact_person, total_buildings, total_units, total_area, description, is_active, created_at, updated_at) VALUES
  ('comm-001', '阳光花园', '北京市朝阳区阳光大道100号', '010-12345678', '张经理', 12, 960, 85000.0, '高端住宅小区，配套完善', true, NOW(), NOW()),
  ('comm-002', '翠湖湾', '北京市海淀区翠湖路200号', '010-87654321', '李主管', 8, 640, 52000.0, '花园式社区，绿化率40%', true, NOW(), NOW()),
  ('comm-003', '金地名邸', '上海市浦东新区金地路300号', '021-55558888', '王总监', 15, 1200, 120000.0, '大型综合社区', true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 2. 收费项目 =====
INSERT INTO charge_items (id, community_id, name, code, category, description, is_active, created_at, updated_at) VALUES
  ('ci-001', 'comm-001', '物业管理费', 'PROP_FEE_001', 'property_fee', '按建筑面积收取的物业管理服务费', true, NOW(), NOW()),
  ('ci-002', 'comm-001', '公摊水费', 'WATER_SHARE_001', 'utility', '公共区域用水费用分摊', true, NOW(), NOW()),
  ('ci-003', 'comm-001', '公摊电费', 'ELEC_SHARE_001', 'utility', '公共区域用电费用分摊(含电梯、楼道照明等)', true, NOW(), NOW()),
  ('ci-004', 'comm-001', '地下车位月租费', 'PARKING_MONTHLY', 'parking', '地下停车场月租车位费用', true, NOW(), NOW()),
  ('ci-005', 'comm-001', '装修押金', 'RENOVATION_DEP', 'deposit', '装修期间缴纳的押金', true, NOW(), NOW()),
  ('ci-006', 'comm-002', '物业管理费', 'PROP_FEE_002', 'property_fee', '翠湖湾物业管理费', true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 3. 计费规则 =====
INSERT INTO charging_rules (id, charge_item_id, billing_method, unit_price, billing_cycle, effective_from, is_active, created_at) VALUES
  ('cr-001', 'ci-001', 'by_area',  2.80,  'monthly',  '2024-01-01', true, NOW()),
  ('cr-002', 'ci-002', 'by_unit',  15.00, 'monthly',  '2024-01-01', true, NOW()),
  ('cr-003', 'ci-003', 'by_area',  0.50,  'monthly',  '2024-01-01', true, NOW()),
  ('cr-004', 'ci-004', 'fixed',    300.00,'monthly',  '2024-01-01', true, NOW()),
  ('cr-005', 'ci-005', 'fixed',    3000.00,'one_time','2024-01-01', true, NOW()),
  ('cr-006', 'ci-006', 'by_area',  3.50,  'monthly',  '2024-01-01', true, NOW())
ON CONFLICT DO NOTHING;

-- ===== 4. 滞纳金规则 =====
INSERT INTO late_fee_rules (id, community_id, name, calculation_method, rate, max_rate, grace_days, exemption_rules, is_active, created_at) VALUES
  ('lf-001', 'comm-001', '标准滞纳金', 'daily', 0.001, 0.10, 15, '{"elderly_discount": 0.5, "low_income_exempt": true}', true, NOW()),
  ('lf-002', 'comm-002', '翠湖湾滞纳金', 'daily', 0.0005, 0.05, 30, null, true, NOW())
ON CONFLICT DO NOTHING;

-- ===== 5. 车位 =====
INSERT INTO parking_spaces (id, community_id, space_number, area, floor, space_type, plate_number, status, monthly_fee, created_at, updated_at) VALUES
  ('ps-001', 'comm-001', 'A-B1-001', 'A区', 'B1', 'fixed',     '京A12345', 'occupied',  300.00, NOW(), NOW()),
  ('ps-002', 'comm-001', 'A-B1-002', 'A区', 'B1', 'fixed',     '京B67890', 'occupied',  300.00, NOW(), NOW()),
  ('ps-003', 'comm-001', 'A-B1-003', 'A区', 'B1', 'monthly',   null,       'available', 350.00, NOW(), NOW()),
  ('ps-004', 'comm-001', 'A-B2-001', 'A区', 'B2', 'temporary', null,       'available', null,   NOW(), NOW()),
  ('ps-005', 'comm-001', 'B-B1-001', 'B区', 'B1', 'shared',    null,       'available', 200.00, NOW(), NOW()),
  ('ps-006', 'comm-002', 'T-G-001',  '地面', 'G',  'fixed',     '京C11111', 'occupied',  250.00, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 6. 门禁点位 =====
INSERT INTO access_points (id, community_id, name, location_description, device_id, device_type, is_online, last_heartbeat, created_at) VALUES
  ('ap-001', 'comm-001', '1号楼大门',    '阳光花园1号楼正门入口',  'DEV-001', 'face',  true,  NOW(), NOW()),
  ('ap-002', 'comm-001', '小区南门',      '阳光花园南侧行人通道',  'DEV-002', 'card',  true,  NOW(), NOW()),
  ('ap-003', 'comm-001', '地下车库入口',  'A区地下车库车行入口',    'DEV-003', 'mixed', true,  NOW(), NOW()),
  ('ap-004', 'comm-002', '翠湖湾正门',    '翠湖湾小区正门',        'DEV-004', 'qr',    false, null,  NOW())
ON CONFLICT DO NOTHING;

-- ===== 7. 租客 =====
INSERT INTO tenants (id, name, phone, id_card, emergency_contact, emergency_phone, created_at) VALUES
  ('tn-001', '王小明', '13800138001', '110101199001011234', '王父', '13900139001', NOW()),
  ('tn-002', '李小红', '13800138002', null,                 '李母', '13900139002', NOW()),
  ('tn-003', '赵大壮', '13800138003', null,                 null,   null,          NOW())
ON CONFLICT DO NOTHING;

-- ===== 8. 用户 =====
INSERT INTO users (id, username, phone, hashed_password, full_name, role, is_active, is_approved, created_at, updated_at) VALUES
  ('usr-001', 'admin_demo', '13811111111', '$2b$12$Tjr8qwqr8SyJ4XWFLPmwdebGIkZUXYYUWxS2aG5kQdKn5SKPCunj4K', '系统管理员', 'admin', true, true, NOW(), NOW()),
  ('usr-002', 'staff_demo', '13822222222', '$2b$12$Tjr8qwqr8SyJ4XWFLPmwdebGIkZUXYYUWxS2aG5kQdKn5SKPCunj4K', '王师傅', 'maintenance', true, true, NOW(), NOW()),
  ('usr-003', 'owner_demo', '13833333333', '$2b$12$Tjr8qwqr8SyJ4XWFLPmwdebGIkZUXYYUWxS2aG5kQdKn5SKPCunj4K', '张业主', 'owner', true, true, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 9. 房产 =====
INSERT INTO properties (id, building, unit, room_number, property_type, area, floor, location, created_at, updated_at) VALUES
  ('prop-001', 'A栋', '1单元', '1502房间', 'residential', 120.5, 15, null, NOW(), NOW()),
  ('prop-002', 'B栋', '2单元', '801房间', 'residential', 89.0, 8, null, NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 10. 业主 =====
INSERT INTO owners (id, user_id, name, phone, id_card, created_at) VALUES
  ('owner-001', 'usr-003', '张业主', '13833333333', '110105199001011234', NOW())
ON CONFLICT DO NOTHING;

-- ===== 11. 业主-房产关联 =====
INSERT INTO owner_properties (id, owner_id, property_id, is_primary) VALUES
  ('op-001', 'owner-001', 'prop-001', true)
ON CONFLICT DO NOTHING;

-- ===== 12. 账单 =====
INSERT INTO bills (id, bill_number, community_id, property_id, owner_id, billing_period_start, billing_period_end, total_amount, paid_amount, late_fee, discount_amount, status, due_date, idempotency_key, created_at, updated_at) VALUES
  ('bill-001', 'BL2026030001', 'comm-001', 'prop-001', 'owner-001', '2026-03-01', '2026-03-31', 1280.00, 0.00, 0.00, 0.00, 'pending', '2026-03-31', 'idem-bill-0001', NOW(), NOW()),
  ('bill-002', 'BL2026020001', 'comm-001', 'prop-001', 'owner-001', '2026-02-01', '2026-02-28', 356.50, 0.00, 0.00, 0.00, 'pending', '2026-03-15', 'idem-bill-0002', NOW(), NOW()),
  ('bill-003', 'BL2026010001', 'comm-001', 'prop-001', 'owner-001', '2026-01-01', '2026-01-31', 1280.00, 1280.00, 0.00, 0.00, 'paid', '2026-02-15', 'idem-bill-0003', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 13. 工单 =====
INSERT INTO work_orders (id, order_number, title, description, fault_category, severity, priority, reporter_id, assignee_id, property_id, location, status, created_at, updated_at) VALUES
  ('wo-001', 'WO2026030001', 'A栋1502室水管漏水', '厨房洗菜盆下水管破裂，持续漏水', '水管', 'critical', 'high', 'usr-003', 'usr-002', 'prop-001', ST_SetSRID(ST_MakePoint(116.4074, 39.9042), 4326), 'assigned', NOW(), NOW()),
  ('wo-002', 'WO2026030002', 'B栋电梯异响', '2单元客梯运行过程有轻微摩擦声', '电梯', 'moderate', 'medium', 'usr-003', null, 'prop-002', ST_SetSRID(ST_MakePoint(116.4080, 39.9050), 4326), 'pending', NOW(), NOW()),
  ('wo-003', 'WO2026030003', '小区大门门禁损坏', '南门行人通道刷卡无反应', '门禁', 'moderate', 'medium', 'usr-003', 'usr-002', 'prop-001', null, 'in_progress', NOW(), NOW())
ON CONFLICT DO NOTHING;

-- ===== 14. 巡检任务 =====
INSERT INTO inspection_tasks (id, task_type, title, description, target_location, location_name, allowed_radius, worker_id, scheduled_date, status, created_at) VALUES
  ('insp-001', 'daily_patrol', 'A栋消防器材巡检', '检查A栋各楼层灭火器是否过期', ST_SetSRID(ST_MakePoint(116.4074, 39.9042), 4326), 'A栋', 50.0, 'usr-002', NOW(), 'pending', NOW()),
  ('insp-002', 'equipment', '地下车库积水巡检', '雨季检查车库集水坑水位', ST_SetSRID(ST_MakePoint(116.4085, 39.9045), 4326), '地下车库', 50.0, 'usr-002', NOW(), 'completed', NOW()),
  ('insp-003', 'security', '夜间园区安全巡检', '排查园区围墙、照明盲区安全隐患', ST_SetSRID(ST_MakePoint(116.4090, 39.9030), 4326), '园区全覆盖', 100.0, 'usr-002', NOW(), 'in_progress', NOW())
ON CONFLICT DO NOTHING;
